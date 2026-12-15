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
import msvcrt
import os
import sys
for fd in (0, 1, 2):
    msvcrt.setmode(fd, os.O_BINARY)
if sys.argv[1] == 'cutoff':
    raise SystemExit(0 if os.read(0, 1) == b'Z' else 11)
os.write(1, b'ordinary-current-source-window\n')
for i in range(8192):
    if os.read(0, 1) != b'Q':
        raise SystemExit(12)
    os.write(2, b'q')
raise SystemExit(0)
"""


def need(ok, issue):
    if not ok:
        raise ValueError(issue)


def pinned(path, expected):
    raw = path.read_bytes()
    need(sha256(raw).hexdigest() == expected, "V1107_FROZEN_INPUT")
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
        need(stream.write(raw) == len(raw), "V1107_RAW_RECORD_SHORT")
        stream.flush()
        os.fsync(stream.fileno())


def subset(raw, path, names, env):
    tree = ast.parse(raw, filename=str(path))
    selected = [node for node in tree.body if getattr(node, "name", None) in names
                or isinstance(node, ast.Assign) and any(getattr(t, "id", None) in names for t in node.targets)]
    selected_names = {node.name if hasattr(node, "name") else node.targets[0].id for node in selected}
    need(selected_names == names, "V1107_EXTRACT_SCOPE")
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


class CompletionNotice:
    def __init__(self, adapter, progress=None):
        self.adapter = adapter
        self.progress = progress

    def read(self, handle, maximum, *, tail):
        body = self.adapter.read(handle, maximum, tail=tail)
        if body and self.progress is not None:
            self.progress.put_nowait(len(body))
        return body


def transfer_originals(held, source, replacement):
    for handle in held.objects:
        if handle.closed:
            continue
        need(handle.api is source, "V1107_CUSTODY_SOURCE")
        replacement.budget.hold()
        source.budget.released()
        handle.api = replacement


def main(mode, expected_source):
    own = pinned(Path(__file__), expected_source)
    directory = HERE / mode
    need(not directory.exists(), "V1107_FIXTURE_ATTEMPT_ALREADY_PRESENT")
    pinned(V1083, "a7ba125d0df3b79e233b61c806911d1985057f0e1b9ba4944a897d162cc7bbe7")
    prep = runpy.run_path(str(V1083))
    route_raw = pinned(ROUTE, "379adb44cf3688b642c511764d68be78c501f2e1097be97e033f7adb50caffa3")
    route = json.loads(route_raw)
    draft = json.loads(prep["exact"](route["unchanged_unapproved_plan"]))
    need(draft["dispatch_enabled"] is False and route["formal_dispatch_allowed"] is False, "V1107_FORMAL_SCOPE")
    _, helper_info = prep["accepted"]("V867")
    _, window_info = prep["accepted"]("V869")
    helper = prep["support_module"](helper_info["test_source"], "_v1107_ordinary")
    window = prep["support_module"](window_info["test_source"], "_v1107_source_window")
    publisher = prep["support_module"](pin(PUBLISHER, pinned(PUBLISHER,
        "bb1d944a4eef297f3c5b3410d5457cd712da7ebc5cbc04a7ba4154d8d75166df")), "_v1107_publisher_source_only")
    sdk, _ = publisher.sdk_api()
    transport_limits = sdk.default_limits()
    transport_limits["R8"].update(work_seconds=35, tail_seconds=5)
    transport_limits["R1"]["process_starts"] = 0
    transport = sdk.Win32(sdk.new_budget(transport_limits))
    work = sdk.default_limits()
    work["R1"]["process_starts"] = 1
    work["R2"].update(work_calls=10000, work_read_bytes=64*1024*1024,
                      tail_calls=35000, tail_read_bytes=8*1024*1024)
    work["R2"]["owners"] = {"manager": {"work_calls": 10000, "work_read_bytes": 64*1024*1024,
                                       "tail_calls": 35000, "tail_read_bytes": 8*1024*1024,
                                       "write_bytes": 1024*1024, "starts": 1}}
    work["R3"]["handles"] = 256
    work["R8"].update(work_seconds=4 if mode=="cutoff" else 35, tail_seconds=2 if mode=="cutoff" else 5)
    shared = None if mode=="cutoff" else dict(zip(("--work-until","--tail-until"),
                                                 sdk.deadline_arguments(transport.budget)[1::2], strict=True))
    mgr = sdk.Win32(sdk.new_budget(work, role="manager", shared=shared))
    directory.mkdir()
    record(directory/"fixture.intent.json",{"source":pin(Path(__file__),own),"mode":mode,
        "ordinary_created_children_max":1,"formal_native_starts":0,"automatic_retries":0})
    disposition="UNKNOWN_NO_RETRY"
    first=None
    ack_writes=0
    with publisher.ordinary_actor(sdk,transport) as (actor,ordinary), Holder() as held:
        original, facts, body = helper.current_manager(mgr,held,ordinary,route["current_eight_role_records"]["PositiveManager"])
        namespace=window.source_namespace(body,Path(route["current_eight_role_records"]["PositiveManager"]["path"]),helper,mgr)
        files, parents, guards, observer_body=namespace["pin_runtime_sources"](
            held,ordinary,draft,route["current_eight_role_records"]["Observer"])
        need(len(files)==167 and len(guards)==8,"V1107_RUNTIME_SCOPE")
        protected_binder=route["current_eight_role_records"]["LateManagerPlan"]
        binder_handle,binder_facts=prep["verify_actual_ref"](mgr,held,ordinary,protected_binder)
        source_snapshot=mgr.budget.snapshot()

        late_gate=threading.Event()
        names={"require","OverlappedPacket","OverlappedByteReader","bind_manager_capture_kernel",
               "open_manager_capture_pair","close_manager_pipes","drain_manager_capture_in_custody",
               "ERROR_BROKEN_PIPE","ERROR_IO_PENDING"}
        native=subset(body,Path(route["current_eight_role_records"]["PositiveManager"]["path"]),names,
                      {"ctypes":ctypes,"wintypes":wintypes,"os":os,
                       "threading":SimpleNamespace(Event=lambda: late_gate)})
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
            ("-I","-S","-B","-u","-X","utf8","-c",CHILD,mode),
            [stdin_read,*writers],stdin_read,*writers,appcontainer=False)
        held.enter_context(process)
        held.enter_context(thread)
        birth=mgr.fingerprint(process,expected_pid=pid)
        need(not birth["exited"] and Path(birth["image"])==Path(sdk.INTERPRETER),"V1107_ORDINARY_CHILD_BIRTH")
        for copy in (stdin_read,*writers):
            copy.close()
        pacing=queue.Queue(maxsize=2)
        captures=[capture_type(CompletionNotice(adapters[0]),adapters[0].pipe,32768),
                  capture_type(CompletionNotice(adapters[1],pacing if mode=="normal" else None),adapters[1].pipe,8192)]
        for capture, adapter in zip(captures,adapters,strict=True):
            capture.thread=threading.Thread(target=native["drain_manager_capture_in_custody"],args=(capture,adapter))
            capture.start()
        mgr.budget.charge("resume_one_owned_ordinary_child")
        mgr.win(mgr.ResumeThread(thread.value)==1,"ordinary fixture ResumeThread")
        thread.close()

        if mode=="normal":
            try:
                for i in range(8192):
                    need(win.WriteFile(stdin_write.value,b"Q")== (1,0),"V1107_FIXTURE_ACK_WRITE")
                    ack_writes+=1
                    need(pacing.get(timeout=3)==1,"V1107_CONTROLLED_FRAGMENTATION")
                stdin_write.close(tail=True)
                need(mgr.wait(process,3000,tail=True),"V1107_TERMINAL_PENDING")
                for cap in captures:
                    need(cap.done.wait(3) and cap.eof and cap.issue is None,"V1107_DUAL_EOF")
                    cap.thread.join(timeout=1)
                    need(not cap.thread.is_alive(),"V1107_READER_THREAD_PENDING")
                disposition="PASS_ORDINARY_CURRENT_SOURCE_WINDOW_AND_DUAL_EOF"
            except BaseException as error:
                record(directory/"fixture.custody.actual.json",{"state":"UNKNOWN_NO_RETRY","issue":str(error),
                    "original_process":birth,"owner_meter":mgr.budget.snapshot(),"source_originals_still_held":True})
                threading.Event().wait()
            finishing=mgr
        else:
            need(all(cap.done.wait(9) and not cap.eof and cap.issue is not None for cap in captures),"V1107_FIRST_CUTOFF_EXPECTED")
            need(all(adapter.pending is not None for adapter in adapters),"V1107_ORIGINAL_PENDING_REQUESTS")
            need(win.WaitForSingleObject(process.value,0)==258,"V1107_CHILD_MUST_STAY_LIVE_AT_CUTOFF")
            pending=[id(adapter.pending[0]) for adapter in adapters]
            first=record(directory/"first_cutoff.actual.json",{"state":"UNKNOWN_NO_RETRY","original_process":birth,
                "pending_same_lane_packet_ids":pending,"capture_issues":[cap.issue for cap in captures],
                "all_source_originals_still_open":all(not handle.closed for handle,_ in files),
                "owner_meter":mgr.budget.snapshot()})
            controls=sdk.default_limits()
            controls["R8"].update(work_seconds=10,tail_seconds=2)
            controls["R1"]["process_starts"]=0
            finishing=sdk.Win32(sdk.new_budget(controls))
            transfer_originals(held,mgr,finishing)
            try:
                need(win.WriteFile(stdin_write.value,b"Z")== (1,0),"V1107_LATE_FIXTURE_RELEASE")
                ack_writes+=1
                stdin_write.close(tail=True)
                need(finishing.wait(process,3000,tail=True),"V1107_LATE_TERMINAL_UNCONFIRMED")
                for index,adapter in enumerate(adapters):
                    packet, buffer=adapter.pending
                    need(id(packet)==pending[index],"V1107_PENDING_PACKET_ID_CHANGED")
                    width=wintypes.DWORD()
                    finishing.budget.charge("independent_GetOverlappedResult_original_packet",read=4,tail=True)
                    ok=kernel.GetOverlappedResult(adapter.pipe.value,ctypes.byref(packet),ctypes.byref(width),False)
                    need(not ok and ctypes.get_last_error()==109 and width.value==0,"V1107_LATE_ORIGINAL_EOF_UNKNOWN")
                    adapter.pending=None
                    mgr.budget.retained.remove(adapter)
                late_gate.set()
                for cap in captures:
                    cap.thread.join(timeout=2)
                    need(not cap.thread.is_alive(),"V1107_LATE_THREAD_UNCONFIRMED")
                disposition="UNKNOWN_NO_RETRY_LATE_EOF_AND_ORIGINAL_TERMINAL_OBSERVED"
            except BaseException as error:
                record(directory/"fixture.custody.actual.json",{"state":"UNKNOWN_NO_RETRY","issue":str(error),
                    "first_cutoff":first,"source_originals_still_held":True})
                threading.Event().wait()

        terminal=finishing.terminal_fingerprint(process,birth)
        exit_code=finishing.exit_code(process)
        need(exit_code==0,"V1107_ORDINARY_EXIT")
        finishing.budget.cleanup=True
        namespace["api"]=finishing
        namespace["recheck_runtime_sources"](files,parents,guards,ordinary)
        finishing.source_end_identity(original,facts)
        finishing.source_end_identity(binder_handle,binder_facts)
        both={name:bytes(capture.raw) for name,capture in zip(("stdout","stderr"),captures,strict=True)}
        if mode=="normal":
            need(both=={"stdout":b"ordinary-current-source-window\n","stderr":b"q"*8192},"V1107_RAW_FIXTURE_BODY")
        else:
            need(not any(both.values()),"V1107_CUTOFF_EMPTY_PREFIX")
    need(mgr.budget.live_handles==finishing.budget.live_handles==0 and not mgr.budget.retained and not finishing.budget.retained,
         "V1107_ORIGINALS_NOT_CLOSED")
    streams={}
    for lane,body in both.items():
        path=directory/(lane+".raw")
        save(path,body)
        streams[lane]=pin(path,body)|{"EOF":True}
    memory=mgr.budget.snapshot()
    final=finishing.budget.snapshot()
    wire={"state":disposition,"ordinary_actor":actor,"current_source_roster":pin(ROUTE,route_raw),
          "runtime_before_create":source_snapshot,"all_167_sources_rechecked_after_original_terminal":True,
          "actual_role_source_count":167,"child_birth":birth,"child_terminal":terminal,"exit":exit_code,"streams":streams,
          "originals_closed":True,"manager_budget":memory,"transport_budget":transport.budget.snapshot(),
          "independent_finishing_budget":final if mode=="cutoff" else None,
          "fixture_pacing_write_bytes_separately":ack_writes,"one_sdk_process_clock":memory["clock_reads"],
          "first_cutoff":first,"formal_native_starts":0,"formal_native_remaining":1,"formal_dispatch_allowed":False,
          "role_fixture_starts":1,"formal_role_starts":0,"protected_writes":0,"automatic_retries":0}
    result=record(directory/"fixture.actual.json",wire)
    print(json.dumps({"state":disposition,"receipt":result,"manager_budget":memory,
                      "runtime_before_create":source_snapshot},ensure_ascii=True))
    return 0


if __name__=="__main__":
    need(len(sys.argv)==3 and sys.argv[1] in ("normal","cutoff"),"V1107_FIXTURE_MODE")
    raise SystemExit(main(sys.argv[1],sys.argv[2]))
