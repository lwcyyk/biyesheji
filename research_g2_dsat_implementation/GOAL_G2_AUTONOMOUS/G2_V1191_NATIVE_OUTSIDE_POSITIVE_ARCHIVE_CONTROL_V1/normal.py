"""Single local three-process timeout control. No formal dispatch entry."""
import ast
import ctypes
from ctypes import wintypes
import queue
import sys
import threading
import time
from types import SimpleNamespace, ModuleType
from hashlib import sha256
import json
import os
from pathlib import Path


def digest(data):
    return sha256(data).hexdigest()


def ref(path, data):
    return {"path": str(path.resolve()), "bytes": len(data), "sha256": digest(data)}


def checked(path, expected):
    data = path.read_bytes()
    assert digest(data) == expected, path
    return ref(path, data)


def read(info):
    path = Path(info["path"])
    body = path.read_bytes()
    assert all(info[k] == v for k, v in ref(path, body).items()), path
    return body


def doc(info):
    return json.loads(read(info))


def encode(obj):
    return (json.dumps(obj, indent=2, ensure_ascii=False) + "\n").encode("utf-8")


def create(path, data):
    with path.open("xb") as stream:
        assert stream.write(data) == len(data)
        stream.flush()
        os.fsync(stream.fileno())
    assert path.read_bytes() == data


ROOT=Path(__file__).resolve().parent.parent
HERE=Path(__file__).resolve().parent
ledger=checked(ROOT/"G2_V1187_PARTIAL_LEDGER_V1.json","dd5dada41a04ce63a1ee7cc8968957ef646924f04adbae29ab7a45f456144718")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1187'
assert prior['acceptance']['sha256']=='d7c2f22c8d815cfa0c7a445301bfd758628be4484dc3c7fbb6ebdadad254331f'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

if not __debug__: raise RuntimeError('assertions required')
run=HERE/'actual'
selection=a['native_V1181_to_V1186_worktree_timed_read_and_retention']
binding=doc(selection['binding'])
assert binding['worktree']==selection['worktree'] and not binding['protected_published']
read(binding['anchor'])
route=doc(binding['route'])
components=route['selected_components']
def compact(info):return {k:info[k] for k in ('path','bytes','sha256')}
sdk_info=compact(components['WindowsHostSDK'])
obs_info=compact(components['Observer'])
preflight=checked(ROOT/'G2_V1184_NATIVE_TIMED_RESULT_PACED_V1/control.py','f2b25669dd59c0c391d1f24e646c7c21d79dac17c27a3cb5fc5c0593eb79d0d0')
def load(info,name):
    mod=ModuleType(name)
    sys.modules[name]=mod
    mod.__file__=info['path']
    exec(compile(read(info),info['path'],'exec',dont_inherit=True),mod.__dict__)
    return mod
sdk=load(sdk_info,'_g2_v1188_ordinary_only')
def need(test,label):
    if not test:raise RuntimeError(label)
def subset(info,selected,env):
    tree=ast.parse(read(info))
    nodes=[node for node in tree.body if getattr(node,'name',None) in selected or
           (isinstance(node,ast.Assign) and any(getattr(t,'id',None) in selected for t in node.targets))]
    need(len(nodes)==len(selected),'SCOPE')
    exec(compile(ast.Module(body=nodes,type_ignores=[]),info['path'],'exec'),env)
    return env
def spec(starts):
    t=sdk.default_limits()
    t['R1']['process_starts']=starts
    t['R2'].update(work_calls=10000,work_read_bytes=64<<20,tail_calls=12000,tail_read_bytes=8<<20)
    t['R8'].update(work_seconds=10,tail_seconds=15)
    t['R3']['handles']=256
    return t
def ordinary_identity(api):
    api.budget.charge('query_local_process_for_fixture')
    current=SimpleNamespace(value=api.GetCurrentProcess())
    token=api.token(current)
    need(token['user_sid']==sdk.OWNER_SID and token['type']==1 and not token['appcontainer']
         and token['elevated']==0,'ORDINARY_ONLY')
    return original_identity(api,current,os.getpid())


def original_identity(api,process,pid):
    api.budget.charge('check_fixture_original_pid',read=4)
    observed=api.GetProcessId(process.value)
    need(observed==pid and pid>0,'ORIGINAL_PID_CHANGED')
    facts=api.fingerprint(process,expected_pid=observed)
    need(not facts['exited'] and Path(facts['image'])==Path(sdk.INTERPRETER),'CURRENT_FIXTURE_IMAGE')
    return facts


def configure(api):
    actor=ordinary_identity(api)
    manager_names={'require','OverlappedPacket','OverlappedByteReader','bind_manager_capture_kernel',
              'open_manager_capture_pair','drain_manager_capture_in_custody','settle_manager_pending_read',
              'archive_manager_failure_lanes','close_manager_pipes','remaining_seconds','ManagerRetention',
              'persist_manager_file','record','ERROR_BROKEN_PIPE','ERROR_IO_PENDING'}
    desc=f'O:{sdk.OWNER_SID}G:{sdk.OWNER_SID}D:P(A;;GA;;;{sdk.OWNER_SID})(A;;GA;;;SY)'
    local=subset(binding['worktree'],manager_names,dict(sdk=sdk,api=api,DIRECTORY=run,
          PRIVATE=desc,ctypes=ctypes,wintypes=wintypes,threading=threading,os=os,json=json,sha256=sha256))
    local['manager_retention']=local['ManagerRetention'](1096567,524288)
    return SimpleNamespace(actor=actor,**local)
LANES=('stdout','stderr')
DATA=(read(checked(ROOT/'G2_V1184_NATIVE_TIMED_RESULT_PACED_V1/stdout.raw',
    'fe9d0b511566aed5a95403eea7ac7415e3018bb03a345630f1c5b59d9a288859')),b'q'*8192)
WRITER="""import os,msvcrt,time,sys,_winapi
for fd in (0,1,2):msvcrt.setmode(fd,os.O_BINARY)
start=time.perf_counter_ns()
for fd,data in ((1,%r),(2,b'q'*8192)):
    for pos in range(0,len(data),512):
        block=data[pos:pos+512]
        if os.write(fd,block)!=len(block):raise SystemExit(70)
for i in range(1200):
    if time.perf_counter_ns()>=int(sys.argv[1]):raise SystemExit(71)
    if _winapi.PeekNamedPipe(msvcrt.get_osfhandle(0),0)[0]:
        raise SystemExit(0 if os.read(0,1)==b'W' else 72)
    time.sleep(.01)
raise SystemExit(73)
"""%DATA[0]
WORK_NS=10_000_000_000
TAIL_NS=15_000_000_000
EVENTS=['FIXTURE_OFFER','FIXTURE_TERMINAL']
def store_file(name,doc):
    target=run/name
    body=encode(doc)
    create(target,body)
    return ref(target,body)
def note(data):
    print(json.dumps(data,separators=(',',':'),ensure_ascii=True),flush=True)
def stop_time(deadline):
    remaining=deadline-sdk.moment_ns()
    need(remaining>0,'ABSOLUTE_DEADLINE')
    return remaining/1e9

def collector():
    cfg=json.loads((run/'collector-input.json').read_bytes())
    need(cfg['owner_pid']==os.getppid() and cfg['case']=='V1191' and cfg['manager']==binding['worktree'],'PARENT')
    need(cfg['intent']==ref(run/'outside.intent.json',(run/'outside.intent.json').read_bytes()),'INTENT')
    issued=doc(cfg['intent'])
    need(issued['clock']==cfg['clock'] and issued['code']==ref(Path(__file__),Path(__file__).read_bytes()),'CODE')
    create(run/'collector.once',b'ordinary fixture only\n')
    api=sdk.Win32(sdk.new_budget(spec(0),shared=cfg['clock']))
    lib=configure(api)
    kernel=lib.bind_manager_capture_kernel(api)
    Capture=subset(obs_info,{'require','EventCapture'},dict(json=json,threading=threading,queue=queue))['EventCapture']
    adapters=[];captures=[];pipes=[]
    for key,max_bytes in zip(LANES,(32768,8192),strict=True):
        reader=sdk.OwnedHandle(api,cfg['readers'][key],'fixture_reader')
        adapter=lib.OverlappedByteReader(sdk,api,reader,kernel)
        adapter.work_fence=api.budget.work_until_ns
        adapters.append(adapter)
        pipes.extend((reader,adapter.event))
        cap=Capture(adapter,reader,max_bytes,events=key=='stdout')
        cap.thread=threading.Thread(target=lib.drain_manager_capture_in_custody,args=(cap,adapter),daemon=False)
        captures.append(cap)
    for cap in captures:cap.start()
    initial=[captures[0].event(label,seconds=stop_time(api.budget.work_until_ns)) for label in EVENTS]
    need(initial==[json.loads(raw) for raw in DATA[0].splitlines()],'EVENT_BYTES')
    note(dict(stage='EVENTS_SEEN',collector=os.getpid(),writer=cfg['writer']['pid'],
              event_body=digest(DATA[0]),events=EVENTS,clock=cfg['clock']))
    files={}
    for lane,cap,expected in zip(LANES,captures,DATA,strict=True):
        cap.thread.join(timeout=stop_time(api.budget.work_until_ns))
        need(not cap.thread.is_alive() and cap.done.is_set() and cap.eof and not cap.issue,'DUAL_EOF')
        need(bytes(cap.raw)==expected,'FIXED_BYTES')
        target=run/('management.observer.'+lane+'.raw')
        identity=lib.persist_manager_file(target,bytes(cap.raw),report_identity=True)
        files[lane]=dict(path=str(target),identity=identity['identity'],sha256=digest(expected),bytes=len(expected),
                         EOF=True,thread_joined=True,archive_return_ns=sdk.moment_ns())
    need(captures[0].queue.empty() and not api.budget.retained and all(not ad.pending and ad.first_cutoff is None
         and ad.late_error is None for ad in adapters),'ORIGINALS_SETTLED')
    lib.close_manager_pipes(pipes,adapters)
    need(api.budget.live_handles==0 and all(h.closed for h in pipes),'READER_CLOSE')
    summary=lib.record(run/'fixture.reader.json',dict(state='ORDINARY_ARCHIVE_PREPARED',files=files,
        events=EVENTS,writer=cfg['writer'],collector=lib.actor,outside_pid=cfg['owner_pid'],
        intent_digest=cfg['intent']['sha256'],reader_closed_ns=sdk.moment_ns(),meter=api.budget.snapshot(),
        first_retention=lib.manager_retention.snapshot(),formal_native_starts=0,automatic_retries=0))
    note(dict(stage='CHECK_ARCHIVE',summary=summary))
    import msvcrt
    parent_stdin=SimpleNamespace(value=msvcrt.get_osfhandle(0))
    need(api.pipe_read(parent_stdin,1)==b'C','INDEPENDENT_READBACK_REQUIRED')
    need(sdk.moment_ns()<api.budget.work_until_ns and api.budget.live_handles==0,'LATE_ACK')
    note(dict(stage='ACK_RECEIVED',collector=os.getpid(),at=sdk.moment_ns(),
              retention=lib.manager_retention.snapshot(),meter=api.budget.snapshot()))


def named_controls(api,deadline,channel,stream,expect_line):
    before=len(stream)
    while True:
        left=stop_time(deadline)
        available=wintypes.DWORD()
        api.budget.charge('check_ordinary_notice',read=4,tail=True)
        ok=api.PeekNamedPipe(channel.value,None,0,None,ctypes.byref(available),None)
        if not ok:
            code=ctypes.get_last_error()
            need(code==109 and not expect_line,'CONTROL_BROKEN')
            return True
        if not available.value:
            time.sleep(min(.01,left))
            continue
        need(len(stream)+available.value<=4096,'OUTER_STREAM_CAP')
        body=api.read(channel,available.value,tail=True)
        need(len(body)==available.value,'OUTER_SHORT')
        stream.extend(body)
        if expect_line and b'\n' in stream[before:]:
            line=bytes(stream[before:])
            need(line.count(b'\n')==1 and line.endswith(b'\n'),'SINGLE_NOTICE')
            return json.loads(line)

def pin_together(api,held,inputs):
    out=[]
    for name,proof in inputs.items():
        path=Path(proof['path'])
        handle=held.enter_context(api.open(path,0x80020080,share=1))
        identity=api.identity(handle,path)
        need(identity['bytes']==proof['bytes'],'SOURCE_LENGTH')
        raw=bytearray()
        while len(raw)<identity['bytes']:
            n=min(65536,identity['bytes']-len(raw))
            block=api.read(handle,n)
            need(len(block)==n,'SOURCE_SHORT')
            raw.extend(block)
        need(api.read(handle,1)==b'' and digest(raw)==proof['sha256'],'SOURCE_BODY')
        api.source_end_identity(handle,identity)
        out.append((handle,identity))
    return out

def owner(proof):
    self_file=Path(__file__).resolve()
    source=ref(self_file,self_file.read_bytes())
    need(not run.exists(), "ALREADY_CLAIMED")
    need(source==proof['code'] and proof['binding']==selection['binding'] and proof['max_attempts']==1,'FROZEN')
    read(proof['scope'])
    need(proof['anchor']==ledger and proof['max_ordinary_children']==2 and proof['automatic_retries']==0,'SLOT')
    helper=load(preflight,'_v1188_source_anchor')
    refs,roles,draft,payloads=helper.setup()
    need(refs['reader_source']==binding['worktree'] and roles['PositiveManager']['sha256']==binding['old']['sha256'],'BUILD')
    holder=helper.module(refs['helper'],'_v1188_ordinary')
    support=helper.module(refs['publisher_support'],'_v1188_windows')
    run.mkdir()
    begin=sdk.moment_ns()
    work=begin+WORK_NS
    hard=work+TAIL_NS
    shared={'--work-until':str(work),'--tail-until':str(hard)}
    api=sdk.Win32(sdk.new_budget(spec(2),shared=shared))
    lib=configure(api)
    image=Path(sdk.INTERPRETER)
    need(Path(sys.executable)==image and lib.actor['pid']==os.getpid(),'IMAGE_OR_ACTOR')
    initial=dict(case='V1191',owner_pid=os.getpid(),code=source,scope=proof['scope'],manager=binding['worktree'],
                 writer_sha=digest(WRITER.encode()),clock=shared,start_ns=begin,limits=spec(2),
                 starts_max=2,formal_native_starts=0,automatic_retries=0)
    intent=store_file('outside.intent.json',initial)
    refs_now={'test':source,'current_reader':binding['worktree'],'binding':selection['binding'],'observer':obs_info,
              'SDK':sdk_info,'source_setup':preflight,'scope':proof['scope']}
    children={};dispositions={};peaks={};observed={};events=[]
    collected={'stdout':bytearray(),'stderr':bytearray()}
    def mark(stage,**values):events.append(dict(at=sdk.moment_ns(),stage=stage,**values))
    def start(key,args,standard,extra):
        need(key in {'writer','collector'} and key not in children and len(children)<2,'EXACT_CASE')
        process,thread,pid=api.create_process(image,('-I','-S','-B','-u','-X','utf8',*args),
                                            [*standard,*extra],*standard,appcontainer=False)
        child=dict(process=process,thread=thread,pid=pid,resumed=False,issued=False)
        children[key]=child
        birth=original_identity(api,process,pid)
        need(Path(birth['image'])==image and not birth['exited'] and birth['created']>0,'CHILD_BIRTH')
        child['birth']=birth
        mark('BORN',name=key,birth=birth,process_original=process.value)
        return birth
    def resume(key):
        c=children[key]
        need(not c['resumed'] and c['birth']['pid']==c['pid'],'ONCE')
        api.budget.charge('resume_fixture_thread')
        c['resumed']=True
        need(api.ResumeThread(c['thread'].value)==1,'RESUME')
        c['thread'].close()
        mark('RESUMED',name=key)
    def confirm_live(key):
        c=children[key]
        proc=c['process']
        need(not proc.closed and not api.wait(proc,0,tail=True),'EXPECTED_LIVE')
        current=original_identity(api,proc,c['pid'])
        need(current==c['birth'] and not current['exited'],'LIVE_IDENTITY')
        return current
    def grant_exit(key,stream,letter):
        original=confirm_live(key)
        c=children[key]
        need(not c['issued'] and c['resumed'] and key not in dispositions,'ONE_ACK')
        observed=api.peak(c['process'])
        peaks[key]=observed
        mark('BEFORE_RELEASE',name=key,verified=original,peak=observed)
        c['issued']=True
        api.write(stream,letter)
        stream.close()
        mark('RELEASE_RETURN',name=key)
        need(api.wait(c['process'],max(1,int(stop_time(work)*1000)),tail=True),'TERMINAL_TIMEOUT')
        terminal=api.terminal_fingerprint(c['process'],c['birth'])
        code=api.exit_code(c['process'])
        dispositions[key]=dict(birth=c['birth'],at_release=original,terminal=terminal,
                         original=c['process'].value,exit=code)
        need(code==0 and terminal['same_original_handle'],'TERMINAL_CODE')
        mark('TERMINAL',name=key,code=code)
    def read_external(name,cap,identity=None):
        info,body=api.file_bytes(run/name,cap,expected_id=identity)
        observed[name]=dict(file=ref(run/name,body),identity=info['identity'],checked_ns=sdk.moment_ns())
        return body
    stack=holder.Holder()
    try:
        with support.ordinary_actor(sdk,api) as (actor,ordinary):
            need(actor['pid']==os.getpid(),'ORIGINAL_OUTSIDE')
            manager,obs,recheck=helper.acquire_sources(api,ordinary,stack,refs,roles,draft)
            need(digest(manager)==binding['old']['sha256'] and digest(obs)==obs_info['sha256'],'PUBLISHED_ROSTER')
            additional=pin_together(api,stack,refs_now)
            recheck()
            guarded=tuple(h for h in stack.objects if not h.closed)
            initial_held=len(guarded)
            need(initial_held>=167+len(refs_now),'SOURCE_COUNT')
            mark('SOURCE_RECHECK',held=initial_held)
            kernel=lib.bind_manager_capture_kernel(api)
            pipes=[];transfer=[];writers=[];reads={}
            for label in LANES:
                adapter,wr=lib.open_manager_capture_pair(sdk,api,kernel,pipes,lib.PRIVATE)
                need(adapter.pending is None,'TRANSFER_CLOSED_CONNECT')
                api.inherited(adapter.pipe)
                transfer.append(adapter)
                reads[label]=adapter.pipe.value
                writers.append(wr)
            wi,wi_other=api.pipe(child_reads=True)
            ci,ci_other=api.pipe(child_reads=True)
            co,co_child=api.pipe(child_reads=False)
            ce,ce_child=api.pipe(child_reads=False)
            writer=start('writer',('-c',WRITER,str(work)),[wi,*writers],[])
            config=store_file('collector-input.json',dict(case='V1191',intent=intent,owner_pid=os.getpid(),
                              readers=reads,writer=writer,manager=binding['worktree'],clock=shared))
            receiver=start('collector',(str(self_file),'--ordinary-reader'),[ci,co_child,ce_child],[x.pipe for x in transfer])
            need(writer['pid']!=receiver['pid'],'TWO_ORIGINALS')
            lib.close_manager_pipes(pipes,transfer)
            for h in (wi,ci,co_child,ce_child):h.close()
            need(all(h.closed for h in pipes),'PARENT_ENDPOINT_CLOSE')
            mark('PARENT_ENDPOINTS_CLOSED')
            source_list=store_file('sources-held.json',dict(refs=refs_now,original_identities=[facts for _,facts in additional],
                total_held=initial_held,current_window_count=167,actor=actor,writer=writer,collector=receiver))
            prebirth=store_file('born.json',dict(events=events,source_list=source_list,clock=shared,owner=actor))
            resume('collector')
            resume('writer')
            first=named_controls(api,work,co,collected['stdout'],True)
            need(first==dict(stage='EVENTS_SEEN',collector=receiver['pid'],writer=writer['pid'],
                       event_body=digest(DATA[0]),events=EVENTS,clock=shared),'EVENTS')
            live={k:confirm_live(k) for k in children}
            mark('EVENTS_SEEN_BOTH_LIVE')
            grant_exit('writer',wi_other,b'W')
            message=named_controls(api,work,co,collected['stdout'],True)
            need(message['stage']=='CHECK_ARCHIVE','ARCHIVE_NOTICE')
            witness=message['summary']
            body=read_external('fixture.reader.json',16384,witness['identity'])
            need(digest(body)==witness['sha256'] and len(body)==witness['bytes']
                 and Path(witness['path'])==run/'fixture.reader.json','ARCHIVE_REF')
            summary=json.loads(body)
            need(summary['state']=='ORDINARY_ARCHIVE_PREPARED' and summary['events']==EVENTS
                 and summary['writer']==writer and summary['collector']==receiver and summary['outside_pid']==actor['pid']
                 and summary['intent_digest']==intent['sha256'] and summary['meter']['live_handles']==0
                 and summary['formal_native_starts']==0,'ARCHIVE_JOIN')
            for key,expected in zip(LANES,DATA,strict=True):
                lane=summary['files'][key]
                leaf='management.observer.'+key+'.raw'
                stream_body=read_external(leaf,32768,lane['identity'])
                need(Path(lane['path'])==run/leaf and lane['EOF'] and lane['thread_joined']
                     and stream_body==expected and digest(stream_body)==lane['sha256']
                     and lane['bytes']==len(expected),'INDEPENDENT_STREAM')
            need(len({r['identity'] for r in observed.values()})==3,'DISTINCT_ARCHIVES')
            need(all(not h.closed for h in guarded),'SOURCE_ACK')
            mark('ARCHIVE_VERIFIED_WHILE_READER_LIVE',reader=confirm_live('collector'))
            sealed=store_file('archive.checked.json',dict(confirmed=observed,writer=dispositions['writer'],
                          collector=receiver,events=events,held=initial_held,born=prebirth))
            need(doc(sealed)['confirmed']==observed,'ARCHIVE_SEAL')
            grant_exit('collector',ci_other,b'C')
            ack=named_controls(api,work,co,collected['stdout'],True)
            need(ack['stage']=='ACK_RECEIVED' and ack['collector']==receiver['pid'] and
                 ack['meter']['process_starts']==0 and ack['meter']['live_handles']==0,'GATE')
            api.budget.cleanup=True
            outer={}
            for label,h in [('stdout',co),('stderr',ce)]:
                eof=named_controls(api,hard-2_000_000_000,h,collected[label],False)
                h.close(tail=True)
                raw=bytes(collected[label])
                target=run/('outside.collector.'+label+'.raw')
                create(target,raw)
                need(target.read_bytes()==raw,'OUTER_RAW_READBACK')
                outer[label]=dict(file=ref(target,raw),EOF=eof,closed=h.closed)
            need(not collected['stderr'] and len(bytes(collected['stdout']).splitlines())==3,'OUTER_RAW_CONTENT')
            for child in children.values():child['process'].close(tail=True)
            mark('BOTH_ORIGINALS_AND_OUTER_EOFS_CLOSED')
            need(all(not h.closed for h in guarded),'CUSTODY_THROUGH_TERMINALS')
            recheck()
            for h,identity in additional:api.source_end_identity(h,identity)
            stack.close()
            mark('SOURCE_FINAL_CLOSE')
        end=sdk.moment_ns()
        need(end<hard and api.budget.live_handles==0 and not api.budget.retained and
             api.budget.process_starts==2,'OWNER_CLOSURE')
        report=dict(schema='g2-v1191-independent-local-positive-archive/1',
            state='PASS_ORDINARY_TWO_ORIGINALS_AND_EXTERNAL_READBACK_ONLY',intent=intent,configuration=config,
            birth_scope=prebirth,independent_archive=sealed,actor=actor,observed=observed,streams=outer,live=live,
            original_processes=dispositions,peaks_before_release=peaks,events=events,
            work_until_ns=work,tail_until_ns=hard,observed_close_ns=end,remaining_ns=hard-end,
            source_rechecked_through_both_terminals=True,source_handles=initial_held,ordinary_attempts_remaining=0,
            outer_sdk=api.budget.snapshot(),collector_sdk_at_ack=ack['meter'],collector_R7=ack['retention'],
            formal_dispatch_allowed=False,formal_native_starts=0,formal_native_remaining=1,automatic_retries=0,
            formal_role_starts=0,credential_reads=0,protected_writes=0,forced_dispositions=0,
            limits=['Ordinary controlled siblings only. No issuer or formal observer and no post-Commit decision.',
                    'Live per-process peaks observed before release exclude later changes and are not simultaneous memory.',
                    'Local normal exit only. Does not settle unresponsive peers or transfer rights to production.',
                    'Meters omit initialization, implicit I/O, outer logs, writer I/O and all process-exit tails.'])
        result=store_file('outside.actual.json',report)
        need(doc(result)['independent_archive']==sealed,'FINAL_READBACK')
        at=sdk.moment_ns()
        witness_end=store_file('outside.final-readback.json',dict(result=result,readback_return_ns=at,within=at<hard))
        note(dict(state=report['state'],receipt=result,final_readback=witness_end,margin_ns=hard-at))
        need(at<hard,'OUTSIDE_LATE_READBACK')
    except BaseException as exc:
        import traceback
        result=dict(state='UNKNOWN_NO_RETRY',issue=str(exc)[:240],traceback=traceback.format_exc()[-1800:],
            events=events,originals=dispositions,observed=observed,owner_meter=api.budget.snapshot(),
            created=list(children),formal_native_starts=0,automatic_retries=0)
        for lane,data in collected.items():
            create(run/('failure-prefix.'+lane+'.raw'),bytes(data))
        saved=store_file('outside.issue.json',result)
        note(dict(receipt=saved,issue=str(exc),traceback=result['traceback']))
        if children and len(dispositions)<len(children):
            # Observe the original owned children through the same tail. Never issue another launch or stop.
            api.budget.cleanup=True
            try:
                late={}
                for name,c in children.items():
                    if name in dispositions:continue
                    proc=c['process']
                    need(c['resumed'] and not proc.closed,'RETAIN_ORIGINAL')
                    need(api.wait(proc,max(1,min(12000,int(stop_time(hard)*1000))),tail=True),'KEEP_PENDING')
                    late[name]=dict(terminal=api.terminal_fingerprint(proc,c['birth']),exit=api.exit_code(proc))
                for c in children.values():
                    if not c['process'].closed:c['process'].close(tail=True)
                if not api.budget.retained:stack.close()
                store_file('late-confirmed.json',dict(first=saved,terminals=late,retained=len(api.budget.retained),
                          owner_meter=api.budget.snapshot(),first_state='UNKNOWN_NO_RETRY'))
            except BaseException:
                threading.Event().wait()
        raise

if __name__=='__main__':
    if sys.argv[1:]==['--ordinary-reader']:collector()
    elif sys.argv[1:]==['--one-normal-pair']:
        owner(json.loads((HERE/'scope.frozen.json').read_bytes()))
    else:raise SystemExit('FIXTURE_ONLY')
