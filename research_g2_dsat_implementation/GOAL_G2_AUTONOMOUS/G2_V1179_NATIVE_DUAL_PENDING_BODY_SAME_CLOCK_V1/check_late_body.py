"""Measure current ordinary source and pipe custody in one pinned SDK instance."""

import _winapi as win
import ast
from contextlib import ExitStack
import ctypes
from ctypes import wintypes
from hashlib import sha256
import json
import os
from pathlib import Path
import queue
import sys
import threading
import time
from types import SimpleNamespace
import runpy


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
V1083 = ROOT / "G2_V1083_NATIVE_V1058_CURRENT_SOURCE_WINDOW_V1" / "check_current_source_window.py"
ROUTE = ROOT / "G2_V1105_NATIVE_V1101_PUBLISHED_SOURCE_ROUTE_V1" / "native_current_V1101_source_route.unapproved.json"
PUBLISHER = ROOT / "G2_V542_NATIVE_FOUR_OBJECT_PUBLICATION_V1" / "prepare_protected.py"
CHILD = r"""
import msvcrt, os
for fd in (0,1,2): msvcrt.setmode(fd,os.O_BINARY)
for fd,part in [(1,b'out-before\n'),(2,b'err-before\n')]:
    if os.write(fd,part)!=len(part): raise SystemExit(10+fd)
if os.read(0,1)!=b'Z':raise SystemExit(20)
for fd,part in [(1,bytes(range(251))*3),(2,bytes(range(255,-1,-1))*4+b'end')]:
    if os.write(fd,part)!=len(part):raise SystemExit(30+fd)
"""

def need(ok, issue):
    if not ok:
        raise ValueError(issue)


def pinned(path, expected):
    raw = path.read_bytes()
    need(sha256(raw).hexdigest() == expected, "V1179_FROZEN_INPUT")
    return raw


def pin(path, raw=None):
    if raw is None:
        raw = path.read_bytes()
    return {"path": str(path), "bytes": len(raw), "sha256": sha256(raw).hexdigest()}


def record(path, value):
    raw = (json.dumps(value, ensure_ascii=True, indent=2) + "\n").encode("ascii")
    save(path, raw)
    return pin(path, raw)


def save(path, raw):
    with path.open("xb") as stream:
        need(stream.write(raw) == len(raw), "V1179_RAW_RECORD_SHORT")
        stream.flush()
        os.fsync(stream.fileno())


def subset(raw, path, names, env):
    tree = ast.parse(raw, filename=str(path))
    selected = [node for node in tree.body if getattr(node, "name", None) in names
                or isinstance(node, ast.Assign) and any(getattr(t, "id", None) in names for t in node.targets)]
    selected_names = {node.name if hasattr(node, "name") else node.targets[0].id for node in selected}
    need(selected_names == names, "V1179_EXTRACT_SCOPE")
    exec(compile(ast.Module(body=selected, type_ignores=[]), str(path), "exec"), env)
    return env


class Holder(ExitStack):
    def __init__(self):
        super().__init__()
        self.objects = []

    def enter_context(self, item):
        result = super().enter_context(item)
        self.objects.append(item)
        return result



class WorkReader:
    """First reads consume the bounded work window and leave the original tail intact."""
    def __init__(self,reader):
        self.reader=reader
        self.issued=0
    def read(self,pipe,maximum,*,tail):
        self.issued+=1
        return self.reader.read(pipe,maximum,tail=False)


def pending_details(adapter):
    packet,buffer=adapter.pending
    need(buffer is not None and len(buffer)==512,'ORIGINAL_READ_PACKET_ONLY')
    return dict(packet_address=ctypes.addressof(packet),buffer_address=ctypes.addressof(buffer),
                original_pipe=adapter.pipe.value,original_event=adapter.event.value,
                requested=len(buffer),thread=threading.get_native_id())


def sec_left(sdk,deadline):
    remainder=deadline-sdk.moment_ns()
    need(remainder>0,'ABSOLUTE_TAIL_EXPIRED')
    return remainder/1_000_000_000


def complete_original(adapter, original, trace):
    # Called by the same thread, after the immutable paired cutoff has been sealed.
    sdk,api=adapter.sdk,adapter.api
    need(pending_details(adapter)==original,'ORIGINAL_PACKET_CHANGED')
    need(sum(h is adapter for h in api.budget.retained)==1,'UNIQUE_HELD_PACKET')
    packet,buffer=adapter.pending
    adapter.wait(tail=True)
    actual=wintypes.DWORD()
    api.budget.charge('late_GetOverlappedResult_same_read',read=4,tail=True)
    ok=adapter.kernel.GetOverlappedResult(adapter.pipe.value,ctypes.byref(packet),ctypes.byref(actual),False)
    error=0 if ok else ctypes.get_last_error()
    need((ok and 0<actual.value<=len(buffer)) or
         (not ok and error==109 and actual.value==0),'UNCONFIRMED_LATE_READ')
    body=bytes(buffer.raw[:actual.value])
    trace.update(original_at_result=pending_details(adapter),original_returned=actual.value,
                 original_error=error,original_body_sha256=sha256(body).hexdigest(),
                 result_ns=sdk.moment_ns())
    need(trace['original_at_result']==original,'ORIGINAL_RESULT_CHANGED')
    adapter.pending=None
    api.budget.retained.remove(adapter)
    return body


def read_lane(capture,adapter,state,ready,proceed):
    sdk=adapter.sdk
    try:
        capture.drain()
        need(capture.issue and capture.issue['message'] in ('CAPTURE_OVERLAPPED_DEADLINE','CC02_DEADLINE')
             and not capture.eof and adapter.pending is not None,'EXPECTED_PENDING_AT_WORK_CUTOFF')
        original=pending_details(adapter)
        state['first']=dict(packet=original,observed_ns=sdk.moment_ns(),issue=dict(capture.issue),
                            prefix_bytes=len(capture.raw),prefix_sha256=sha256(capture.raw).hexdigest(),
                            issued=capture.api.issued,eof=capture.eof)
        ready.set()
        need(proceed.wait(sec_left(sdk,adapter.api.budget.tail_until_ns)),'LATE_HANDOFF_NOT_RECEIVED')
        result=state['result']
        body=complete_original(adapter,original,result)
        total=bytearray(capture.raw)
        result['later_reads']=[]
        while body:
            need(len(total)+len(body)<=capture.cap,'RAW_LIMIT')
            total.extend(body)
            need(adapter.pending is None,'NO_OVERLAPPING_REISSUE')
            body=adapter.read(adapter.pipe,512,tail=True)
            result['later_reads'].append(dict(returned=len(body),at_ns=sdk.moment_ns()))
        state['raw']=bytes(total)
        result.update(eof=True,terminal_ns=sdk.moment_ns(),thread=threading.get_native_id(),
                      initial_issue_preserved=capture.issue==state['first']['issue'] and not capture.eof)
        need(result['terminal_ns']<adapter.api.budget.tail_until_ns,'LATE_EOF_BEYOND_TAIL')
    except BaseException as error:
        state['issue']=str(error)[:180]
        ready.set()
        if adapter.pending is not None:
            # Preserve original packet and issuing thread only on unresolved custody.
            threading.Event().wait()


def main(expected_source):
    own=pinned(Path(__file__),expected_source)
    frozen=json.loads((HERE/'bounded.fixture.json').read_bytes())
    need(frozen['source']==pin(Path(__file__),own) and frozen['ordinary_children']==1 and
         frozen['formal_native_starts']==0 and frozen['automatic_retries']==0,'SCOPE')
    need(frozen['scope']==pin(HERE/'SCOPE.md'),'SCOPE_DIGEST')
    directory=HERE/'actual'
    need(not directory.exists(),'ATTEMPT_ALREADY_PRESENT')
    pinned(V1083, "a7ba125d0df3b79e233b61c806911d1985057f0e1b9ba4944a897d162cc7bbe7")
    prep = runpy.run_path(str(V1083))
    route_raw = pinned(ROUTE, "379adb44cf3688b642c511764d68be78c501f2e1097be97e033f7adb50caffa3")
    route = json.loads(route_raw)
    draft = json.loads(prep["exact"](route["unchanged_unapproved_plan"]))
    need(draft["dispatch_enabled"] is False and route["formal_dispatch_allowed"] is False, "V1179_FORMAL_SCOPE")
    _, helper_info = prep["accepted"]("V867")
    _, window_info = prep["accepted"]("V869")
    helper = prep["support_module"](helper_info["test_source"], "_v1107_ordinary")
    window = prep["support_module"](window_info["test_source"], "_v1107_source_window")
    publisher = prep["support_module"](pin(PUBLISHER, pinned(PUBLISHER,
        "bb1d944a4eef297f3c5b3410d5457cd712da7ebc5cbc04a7ba4154d8d75166df")), "_v1107_publisher_source_only")
    sdk, _ = publisher.sdk_api()
    transport_limits = sdk.default_limits()
    transport_limits["R8"].update(work_seconds=8, tail_seconds=12)
    transport_limits["R1"]["process_starts"] = 0
    work = sdk.default_limits()
    work["R1"]["process_starts"] = 1
    work["R2"].update(work_calls=10000, work_read_bytes=64*1024*1024,
                      tail_calls=35000, tail_read_bytes=8*1024*1024)
    work["R2"]["owners"] = {"manager": {"work_calls": 10000, "work_read_bytes": 64*1024*1024,
                                       "tail_calls": 35000, "tail_read_bytes": 8*1024*1024,
                                       "write_bytes": 1024*1024, "starts": 1}}
    work["R3"]["handles"] = 256

    # Shared SDK counter and one precomputed absolute work/tail window.
    work['R8'].update(work_seconds=8,tail_seconds=12)
    start_ns=sdk.moment_ns()
    shared={'--work-until':str(start_ns+8_000_000_000),'--tail-until':str(start_ns+20_000_000_000)}
    transport=sdk.Win32(sdk.new_budget(transport_limits,shared=shared))
    mgr=sdk.Win32(sdk.new_budget(work,role='manager',shared=shared))
    first_deadline=mgr.budget.work_until_ns
    hard=mgr.budget.tail_until_ns
    directory.mkdir()
    intent=record(directory/'fixture.intent.json',dict(frozen=pin(HERE/'bounded.fixture.json'),source=pin(Path(__file__),own),
           manager=route['current_eight_role_records']['PositiveManager'],start_ns=start_ns,
           work_until_ns=first_deadline,tail_until_ns=hard,limits=work,ordinary_max=1,
           formal_native_starts=0,automatic_retries=0))
    with publisher.ordinary_actor(sdk,transport) as (actor,ordinary):
        held=Holder()
        try:
            result=exercise(actor,ordinary,held,helper,window,prep,route,draft,sdk,mgr,
                            first_deadline,hard,directory,intent,transport)
        except BaseException as error:
            import traceback
            unknown=dict(state='UNKNOWN_NO_RETRY',issue=str(error)[:250],traceback=traceback.format_exc()[-1800:],
                 owner_meter=mgr.budget.snapshot(),formal_native_starts=0,automatic_retries=0,
                 pending_held=len(mgr.budget.retained),live_handles=mgr.budget.live_handles)
            record(directory/'fixture.custody.actual.json',unknown)
            print(json.dumps(unknown),flush=True)
            if mgr.budget.retained or (mgr.budget.process_starts and mgr.budget.live_handles):
                threading.Event().wait()
            return 2
    end=sdk.moment_ns()
    done=record(directory/'actor.closed.json',dict(fixture=pin(directory/'fixture.actual.json'),after_context_ns=end,
        transport_after_context=transport.budget.snapshot(),outer_deadline_ns=hard,closure_in_window=end<hard))
    print(json.dumps(dict(actor_after_close=done,within_window=end<hard)),flush=True)
    return result if end<hard else 2


def exercise(actor,ordinary,held,helper,window,prep,route,draft,sdk,mgr,first_deadline,hard,directory,intent,transport):
        original, facts, body = helper.current_manager(mgr,held,ordinary,route["current_eight_role_records"]["PositiveManager"])
        namespace=window.source_namespace(body,Path(route["current_eight_role_records"]["PositiveManager"]["path"]),helper,mgr)
        files, parents, guards, observer_body=namespace["pin_runtime_sources"](
            held,ordinary,draft,route["current_eight_role_records"]["Observer"])
        need(len(files)==167 and len(guards)==8,"V1179_RUNTIME_SCOPE")
        protected_binder=route["current_eight_role_records"]["LateManagerPlan"]
        binder_handle,binder_facts=prep["verify_actual_ref"](mgr,held,ordinary,protected_binder)
        source_snapshot=mgr.budget.snapshot()

        names={"require","OverlappedPacket","OverlappedByteReader","bind_manager_capture_kernel",
               "open_manager_capture_pair","close_manager_pipes",
               "ERROR_BROKEN_PIPE","ERROR_IO_PENDING"}
        native=subset(body,Path(route["current_eight_role_records"]["PositiveManager"]["path"]),names,
                      {"ctypes":ctypes,"wintypes":wintypes,"os":os,
                       "threading":threading})
        capture_type=subset(observer_body,Path(route["current_eight_role_records"]["Observer"]["path"]),
            {"EventCapture","require"},{"threading":threading,"queue":queue,"json":json})["EventCapture"]
        kernel=native["bind_manager_capture_kernel"](mgr)
        pipes=[]
        adapters=[]
        writers=[]
        descriptor=f"O:{sdk.OWNER_SID}G:{sdk.OWNER_SID}D:P(A;;GA;;;{sdk.OWNER_SID})(A;;GA;;;SY)"
        try:
            for lane in ("stdout","stderr"):
                adapter, writer=native["open_manager_capture_pair"](sdk,mgr,kernel,pipes,descriptor)
                adapters.append(adapter)
                writers.append(writer)
        finally:
            for pipe in pipes:
                held.enter_context(pipe)
        stdin_read,stdin_write=mgr.pipe(child_reads=True)
        held.enter_context(stdin_read)
        held.enter_context(stdin_write)
        process,thread,pid=mgr.create_process(Path(sdk.INTERPRETER),
            ("-I","-S","-B","-u","-X","utf8","-c",CHILD,"late-body"),
            [stdin_read,*writers],stdin_read,*writers,appcontainer=False)
        held.enter_context(process)
        held.enter_context(thread)
        birth=mgr.fingerprint(process,expected_pid=pid)
        need(not birth["exited"] and Path(birth["image"])==Path(sdk.INTERPRETER),"V1179_ORDINARY_CHILD_BIRTH")
        for copy in (stdin_read,*writers):
            copy.close()

        labels=('stdout','stderr')
        expected={'stdout':(b'out-before\n',bytes(range(251))*3),
                  'stderr':(b'err-before\n',bytes(range(255,-1,-1))*4+b'end')}
        born_ref=record(directory/'child.birth.json',dict(birth=birth,initial_handle=process.value,at_ns=sdk.moment_ns()))
        source_handles=[f for f,_ in files]
        need(len(source_handles)==167 and all(not h.closed for h in source_handles),'SOURCES_BEFORE_START')
        states={k:{'result':{}} for k in labels}
        barriers={k:threading.Event() for k in labels}
        proceed=threading.Event()
        readers={}
        for k,adapter,cap in zip(labels,adapters,(32768,8192),strict=True):
            c=capture_type(WorkReader(adapter),adapter.pipe,cap)
            c.thread=threading.Thread(target=read_lane,args=(c,adapter,states[k],barriers[k],proceed),daemon=False)
            c.start()
            readers[k]=c
        mgr.budget.charge('resume_ordinary_once')
        mgr.win(mgr.ResumeThread(thread.value)==1,'RESUME_ORDINARY')
        thread.close()
        transport.budget.cleanup=True
        for k in labels:
            need(barriers[k].wait(sec_left(sdk,hard)) and not states[k].get('issue'),'FIRST_CUTOFF_'+k)
            need(bytes(readers[k].raw)==expected[k][0],'EXACT_PREFIX_'+k)
            need(first_deadline<=states[k]['first']['observed_ns']<hard,'CUTOFF_CLOCK_'+k)
        need(all(not h.closed for h in source_handles),'SOURCE_CUTOFF')
        need(not mgr.wait(process,0,tail=True),'CHILD_MUST_BE_LIVE')
        need(len(mgr.budget.retained)==2 and len({states[k]['first']['packet']['packet_address'] for k in labels})==2,'TWO_PENDING')
        first=record(directory/'first_cutoff.actual.json',dict(state='UNKNOWN_NO_RETRY',intent=intent,birth=born_ref,
             at_ns=sdk.moment_ns(),sources_still_held=len(source_handles),retained_packets=len(mgr.budget.retained),
             lanes={k:states[k]['first'] for k in labels},meter=mgr.budget.snapshot(),formal_native_starts=0,
             child_live=True,automatic_retries=0))
        need(pin(directory/'first_cutoff.actual.json')==first,'CUTOFF_READBACK')
        seal_returned=sdk.moment_ns()
        mgr.write(stdin_write,b'Z',tail=True)
        stdin_write.close(tail=True)
        proceed.set()
        need(mgr.wait(process,min(5000,int(sec_left(sdk,hard)*1000)),tail=True),'CHILD_TERMINAL_PENDING')
        terminal=mgr.terminal_fingerprint(process,birth)
        code=mgr.exit_code(process)
        need(code==0 and terminal['pid']==birth['pid'] and terminal['created']==birth['created'],'CHILD_IDENTITY')
        streams={}
        for k in labels:
            readers[k].thread.join(timeout=sec_left(sdk,hard))
            need(not readers[k].thread.is_alive() and not states[k].get('issue'),'READER_RETURN_'+k)
            r=states[k]['result']
            need(r['eof'] and r['initial_issue_preserved'] and r['thread']==states[k]['first']['packet']['thread'],'READER_CUSTODY')
            need(seal_returned<=r['result_ns']<=r['terminal_ns']<hard,'READER_TIME')
            need(0<r['original_returned']<=512 and r['later_reads'][-1]['returned']==0,'FIRST_BODY_AND_EOF')
            need(r['original_body_sha256']==sha256(expected[k][1][:r['original_returned']]).hexdigest(),'FIRST_BODY_DIGEST')
            raw=states[k]['raw']
            need(raw==b''.join(expected[k]),'FULL_BYTES_'+k)
            path=directory/(k+'.raw')
            save(path,raw)
            need(path.read_bytes()==raw,'STREAM_READBACK')
            streams[k]=dict(file=pin(path,raw),result=r,archive_readback_ns=sdk.moment_ns())
        need(all(r.pending is None for r in adapters) and not mgr.budget.retained,'OUTSTANDING_CAPTURE')
        need(all(not h.closed for h in source_handles),'SOURCE_TERMINAL')
        mgr.budget.cleanup=True
        namespace['recheck_runtime_sources'](files,parents,guards,ordinary)
        mgr.source_end_identity(original,facts)
        mgr.source_end_identity(binder_handle,binder_facts)
        process.close(tail=True)
        held.close()
        closed=sdk.moment_ns()
        need(closed<hard and mgr.budget.live_handles==0 and not mgr.budget.retained,'CLOSE_CUTOFF')
        need(pin(directory/'first_cutoff.actual.json')==first,'FIRST_SEAL_CHANGED')
        wire=dict(state='UNKNOWN_NO_RETRY_LATE_BODY_DUAL_EOF_ORIGINAL_RELEASED',intent=intent,
             first_cutoff=first,ordinary_actor=actor,birth=birth,terminal=terminal,exit=code,
             source_route=pin(ROUTE),runtime_sources_rechecked=len(files),runtime_before_capture=source_snapshot,
             first_record_readback_ns=seal_returned,work_until_ns=first_deadline,tail_until_ns=hard,
             streams=streams,manager_closure_ns=closed,manager_margin_ns=hard-closed,
             manager_budget=mgr.budget.snapshot(),actor_before_context_exit=transport.budget.snapshot(),
             actor_scope='Local ordinary holder, transport and actor outside Manager. Runner receipt I/O, setup imports and child writes separate.',
             same_manager_budget=True,renewed_deadline=False,independent_external_finisher=False,
             original_handles_closed=True,formal_native_starts=0,formal_native_remaining=1,formal_dispatch_allowed=False,
             automatic_retries=0,protected_writes=0,ordinary_children=1)
        result=record(directory/'fixture.actual.json',wire)
        print(json.dumps(dict(state=wire['state'],receipt=result,margin=hard-closed)),flush=True)
        return 0


if __name__=='__main__':
    need(len(sys.argv)==2 and sys.argv[1]=='--ordinary-dual-body-once','ORDINARY_ONLY')
    raise SystemExit(main(sha256(Path(__file__).read_bytes()).hexdigest()))
