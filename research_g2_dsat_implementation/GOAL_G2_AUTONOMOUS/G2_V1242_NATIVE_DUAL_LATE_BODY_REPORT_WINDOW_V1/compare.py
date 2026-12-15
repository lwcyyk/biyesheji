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
ledger=checked(ROOT/"G2_V1241_PARTIAL_LEDGER_V1.json","ae7406d2b0d5d85ca0adaab465cd0342f674fb9ed1e9e019896fadcc86e060a6")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1241'
assert prior['acceptance']['sha256']=='6a13655190b7466eb4b5e96b113d706cf9eb282f699a699eadaba1c90b7c6a87'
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
focus=a['native_V1237_to_V1239_return_notice']
actual_reader=focus['worktree']
assert not focus['worktree_published'] and actual_reader['sha256']=='916ffc1e22f4c4dd3114c47d822c9b9be403cc23fec512b22074bc469ad47862'
assert doc(focus['binding'])['worktree']==actual_reader and doc(focus['audit'])['worktree']==actual_reader
assert a['native_V1235_V1236_asymmetric_custody']['remaining']==0
assert a['native_V1188_to_V1190_external_precreate_identity']['attempts_remaining']==0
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
sdk=load(sdk_info,'_g2_v1242_ordinary_only')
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
              'persist_manager_file','record','retained_report','ERROR_BROKEN_PIPE','ERROR_IO_PENDING'}
    desc=f'O:{sdk.OWNER_SID}G:{sdk.OWNER_SID}D:P(A;;GA;;;{sdk.OWNER_SID})(A;;GA;;;SY)'
    local=subset(actual_reader,manager_names,dict(sdk=sdk,api=api,DIRECTORY=run,
          PRIVATE=desc,ctypes=ctypes,wintypes=wintypes,threading=threading,os=os,json=json,sha256=sha256))
    local['manager_retention']=local['ManagerRetention'](1096567,524288)
    return SimpleNamespace(actor=actor,**local)
LANES=('stdout','stderr')
PARTIAL=b'{"event":"ARCHIVE_ONLY","part":'
DATA=(b'{"event":"BEGIN_ONLY","fixture":1242}\n'+PARTIAL,b'\x00\xffstderr:\x00')
LATE=(b'2}\n',bytes(range(251))+b'\x00\xff')
WHOLE=tuple(x+y for x,y in zip(DATA,LATE,strict=True))
WRITER="""import os,msvcrt
for fd in (0,1,2):msvcrt.setmode(fd,os.O_BINARY)
for fd,body in enumerate(%r,1):
    if os.write(fd,body)!=len(body):raise SystemExit(70)
if os.read(0,1)!=b'Q':raise SystemExit(71)
for fd,body in enumerate(%r,1):
    if os.write(fd,body)!=len(body):raise SystemExit(72)
raise SystemExit(73)
"""%(DATA,LATE)
WORK_NS=10_000_000_000
TAIL_NS=15_000_000_000
REASON='MANAGEMENT_FIRST_FAILURE'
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
    need(cfg['owner_pid']==os.getppid() and cfg['case']=='V1242' and cfg['manager']==actual_reader,'PARENT')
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
    need(captures[0].event('BEGIN_ONLY',seconds=stop_time(api.budget.work_until_ns))==dict(event='BEGIN_ONLY',fixture=1242),'FIRST_ONLY')
    for cap in captures:
        need(cap.done.wait(stop_time(api.budget.tail_until_ns)) and cap.thread.is_alive(),'PENDING_OWNER')
    api.budget.cleanup=True
    lanes={}
    for key,expected,cap,ad in zip(LANES,DATA,captures,adapters,strict=True):
        need(cap.issue and cap.issue['message']=='CAPTURE_OVERLAPPED_DEADLINE' and not cap.eof,'CUTOFF_REQUIRED')
        need(ad.first_cutoff and ad.pending and ad.first_cutoff['completed'] is None,'INFLIGHT_ORIGINAL')
        packet,buf=ad.pending
        need(ad.first_cutoff['packet'] is packet and ad.first_cutoff['buffer'] is buf,'IDENTITY')
        need(bytes(cap.raw)==expected,'PREFIX')
        lanes[key]=dict(original_read_address=ctypes.addressof(packet),buffer_address=ctypes.addressof(buf),
                        thread=ad.first_cutoff['thread'],pipe=ad.pipe.value,event=ad.event.value,
                        requested=len(buf),observed=ad.first_cutoff['observed_ns'],initial=cap.issue,
                        prefix_bytes=len(cap.raw),prefix_sha256=digest(cap.raw))
    need(len(api.budget.retained)==2,'TWO_INFLIGHT')
    need(captures[0].queue.empty() and bytes(captures[0].pending)==PARTIAL,'PRE_CUTOFF_EVENTS')
    first=lib.record(run/'cutoff.json',dict(state='UNKNOWN_NO_RETRY',collector_pid=os.getpid(),
                     outside_pid=os.getppid(),work=api.budget.work_until_ns,hard=api.budget.tail_until_ns,
                     lanes=lanes,meter=api.budget.snapshot(),attempt=cfg['intent']['sha256']))
    note(dict(cutoff=first))
    failed=dict(state='UNKNOWN_NO_RETRY',formal_native_starts=0,first=first,collector=os.getpid(),
                writer=cfg['writer'],parent=os.getppid(),attempt=cfg['intent']['sha256'])
    lib.archive_manager_failure_lanes(failed,captures,adapters)
    for k,cap,ad,expected,delayed in zip(LANES,captures,adapters,WHOLE,LATE,strict=True):
        row=failed['failure_capture']['lanes'][k]
        need(row['EOF'] and row['late']['EOF'] and row['late']['original_returned']==len(delayed),'LATE_READ')
        need(row['late']['original_sha256']==digest(delayed) and row['late']['subsequent_reads']==1,'EXACT_TAIL')
        need(bytes(cap.raw)==expected and not cap.thread.is_alive() and not cap.eof and cap.issue and ad.pending is None,'READER_JOIN')
        need(row['late']['issuing_thread']==lanes[k]['thread'],'ISSUING_THREAD')
    need(bytes(captures[0].pending)==PARTIAL and captures[0].queue.empty(),'NO_LATE_DELIVERY')
    failed.update(delivered_events=['BEGIN_ONLY'],fragment_unconsumed=digest(captures[0].pending),inflight_at_cutoff=2)
    need(not api.budget.retained and captures[0].queue.empty(),'LATE_RETAINED')
    lib.close_manager_pipes(pipes,adapters)
    need(api.budget.live_handles==0 and all(h.closed for h in pipes),'READER_CLOSE')
    failed.update(reader_close_ns=sdk.moment_ns(),pending=0,joined=2,
                  pre_report_meter=api.budget.snapshot(),pre_report_retention=lib.manager_retention.snapshot())
    # V1237 last report: fsync and close the UNKNOWN record, emit a notice, then wait.
    lib.retained_report(REASON,failed)
    raise AssertionError('UNEXPECTED_RETURN')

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
    need(proof['reader']==actual_reader and proof['writer_sha']==digest(WRITER.encode()),'ACTUAL_SCOPE')
    need(proof['anchor']==ledger and proof['max_ordinary_children']==2 and proof['automatic_retries']==0,'SLOT')
    helper=load(preflight,'_v1242_source_anchor')
    refs,roles,draft,payloads=helper.setup()
    need(refs['reader_source']==binding['worktree'] and roles['PositiveManager']['sha256']==binding['old']['sha256'],'BUILD')
    holder=helper.module(refs['helper'],'_v1242_ordinary')
    support=helper.module(refs['publisher_support'],'_v1242_windows')
    run.mkdir()
    begin=sdk.moment_ns()
    work=begin+WORK_NS
    hard=work+TAIL_NS
    shared={'--work-until':str(work),'--tail-until':str(hard)}
    api=sdk.Win32(sdk.new_budget(spec(2),shared=shared))
    lib=configure(api)
    image=Path(sdk.INTERPRETER)
    need(Path(sys.executable)==image and lib.actor['pid']==os.getpid(),'IMAGE_OR_ACTOR')
    initial=dict(case='V1242',owner_pid=os.getpid(),code=source,scope=proof['scope'],manager=actual_reader,
                 writer_sha=digest(WRITER.encode()),clock=shared,start_ns=begin,limits=spec(2),
                 starts_max=2,formal_native_starts=0,automatic_retries=0)
    intent=store_file('outside.intent.json',initial)
    refs_now={'test':source,'current_reader':actual_reader,'prior_reader':binding['worktree'],'binding':selection['binding'],'observer':obs_info,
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
    def dispose(key,reason):
        # Only the process objects returned directly to this exact, single-use test owner.
        c=children[key]
        proc=c['process']
        need(not c['issued'] and key not in dispositions and c['resumed'],'DISPOSITION_ONCE')
        verified=confirm_live(key)
        peaks[key]=api.peak(proc)
        need(key=='collector','ONLY_OWN_RETAINED_COLLECTOR')
        code=185
        mark('DISPOSE_OWN_FIXTURE',name=key,verified=verified,reason=reason,requested_exit=code)
        c['issued']=True
        api.budget.charge('one_fixture_disposition',tail=True)
        api.win(api.TerminateProcess(proc.value,code),'owned inert fixture disposition')
        need(api.wait(proc,min(2000,int(stop_time(hard)*1000)),tail=True),'TERMINAL_UNCONFIRMED')
        terminal=api.terminal_fingerprint(proc,c['birth'])
        returned=api.exit_code(proc)
        dispositions[key]=dict(birth=c['birth'],before_disposition=verified,terminal=terminal,
                                original=proc.value,requested_exit=code,observed_exit=returned)
        need(returned==code and terminal['same_original_handle'],'TERMINAL_CODE')
        mark('TERMINAL',name=key,code=returned)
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
            writer=start('writer',('-c',WRITER),[wi,*writers],[])
            config=store_file('collector-input.json',dict(case='V1242',intent=intent,owner_pid=os.getpid(),
                              readers=reads,writer=writer,manager=actual_reader,clock=shared))
            receiver=start('collector',(str(self_file),'--ordinary-reader'),[ci,co_child,ce_child],[x.pipe for x in transfer])
            need(writer['pid']!=receiver['pid'],'TWO_ORIGINALS')
            lib.close_manager_pipes(pipes,transfer)
            for h in (wi,ci,ci_other,co_child,ce_child):h.close()
            need(all(h.closed for h in pipes),'PARENT_ENDPOINT_CLOSE')
            mark('PARENT_ENDPOINTS_CLOSED')
            source_list=store_file('sources-held.json',dict(refs=refs_now,original_identities=[facts for _,facts in additional],
                total_held=initial_held,current_window_count=167,actor=actor,writer=writer,collector=receiver))
            resume('collector')
            resume('writer')
            api.budget.cleanup=True
            received=named_controls(api,work+3_000_000_000,co,collected['stdout'],True)
            need(set(received)=={'cutoff'},'CUTOFF_NOTICE')
            witness=received['cutoff']
            initial_body=read_external('cutoff.json',8192,witness['identity'])
            need(digest(initial_body)==witness['sha256'] and Path(witness['path'])==run/'cutoff.json','FIRST_RECORD')
            cutoff=json.loads(initial_body)
            need(cutoff['collector_pid']==receiver['pid'] and cutoff['outside_pid']==actor['pid']
                 and cutoff['state']=='UNKNOWN_NO_RETRY' and cutoff['attempt']==intent['sha256']
                 and (cutoff['work'],cutoff['hard'])==(work,hard),'CUTOFF_JOIN')
            for label,body in zip(LANES,DATA,strict=True):
                x=cutoff['lanes'][label]
                need(x['pipe']==reads[label] and x['requested']==512 and x['prefix_sha256']==digest(body)
                     and work<=x['observed']<hard,'ORIGINAL_PREFIX')
            need(len({x['thread'] for x in cutoff['lanes'].values()})==2,'DISTINCT_READERS')
            need(all(not h.closed for h in guarded) and len(guarded)==initial_held,'FIRST_SOURCE_HOLD')
            first_live={key:confirm_live(key) for key in children}
            mark('BOTH_ALIVE_AT_CUTOFF')
            sealed=store_file('outside.first.json',dict(state='UNKNOWN_NO_RETRY',received=witness,clock=shared,
                live=first_live,source_list=source_list,held=initial_held,events=events,meter=api.budget.snapshot()))
            need(doc(sealed)['live']==first_live,'OUTSIDE_SEAL')
            stop_time(work+4_000_000_000)
            c=children['writer']
            verified=confirm_live('writer')
            peaks['writer']=api.peak(c['process'])
            mark('AUTHORIZE_FIXED_LATE_BYTES_ONLY',verified=verified)
            api.write(wi_other,b'Q',tail=True)
            wi_other.close(tail=True)
            need(api.wait(c['process'],min(2500,int(stop_time(hard)*1000)),tail=True),'WRITER_TERMINAL')
            terminal=api.terminal_fingerprint(c['process'],c['birth'])
            rc=api.exit_code(c['process'])
            dispositions['writer']=dict(birth=c['birth'],before_release=verified,terminal=terminal,
                                     original=c['process'].value,requested_exit=None,observed_exit=rc)
            need(rc==73 and terminal['same_original_handle'],'WRITER_CODE')
            mark('TERMINAL',name='writer',code=rc)
            reply=named_controls(api,hard-6_000_000_000,co,collected['stdout'],True)
            need(set(reply)=={'state','reason','archive'} and reply['state']=='UNKNOWN_RETAINED_NO_RETRY'
                 and reply['reason']==REASON,'STATUS_NOTICE')
            cert=reply['archive']
            need(type(cert) is dict and set(cert)=={'record_returned','identity','bytes','sha256','meter_after_record'}
                 and cert['record_returned'] is True and type(cert['bytes']) is int and cert['bytes']<=524288,'REPORT_RETURN_REQUIRED')
            raw_report=read_external('management.unknown.json',524288,cert['identity'])
            need(len(raw_report)==cert['bytes'] and digest(raw_report)==cert['sha256'],'RECEIPT_MATCH')
            unknown=json.loads(raw_report)
            need(unknown['state']==reply['state'] and unknown['reason']==REASON and unknown['formal_native_starts']==0
                 and unknown['automatic_retries']==0,'MANAGER_STATE')
            info=unknown['extra']
            need(info['writer']==writer and info['parent']==actor['pid'] and info['collector']==receiver['pid']
                 and info['attempt']==intent['sha256'] and info['first']==witness and info['pending']==0 and info['joined']==2
                 and info['pre_report_meter']['live_handles']==0 and info['pre_report_meter']['process_starts']==0,
                 'READER_RELEASE_PROOF')
            need(info['delivered_events']==['BEGIN_ONLY'] and info['fragment_unconsumed']==digest(PARTIAL)
                 and info['inflight_at_cutoff']==2,'PARTIAL_EVENT_REFUSED')
            last_meter=cert['meter_after_record']
            prior_meter=info['pre_report_meter']
            changes={k:v-prior_meter[k] for k,v in last_meter.items() if type(v) is int and v!=prior_meter[k]}
            need(changes==dict(tail_calls=10,tail_read_requests=1080,tail_write_requests=len(raw_report),
                              clock_reads=9,created_files=1) and last_meter['live_handles']==0 and
                 last_meter['owner']==prior_meter['owner'] and len(raw_report)<=8192,'FINAL_SDK_CHARGE')
            for label,expected,delayed in zip(LANES,WHOLE,LATE,strict=True):
                lane=info['failure_capture']['lanes'][label]
                late=lane['late']
                need(lane['state']==late['state']=='UNKNOWN_NO_RETRY' and lane['EOF'] and late['EOF']
                     and late['original_returned']==len(delayed) and late['original_sha256']==digest(delayed)
                     and late['subsequent_reads']==1 and late['result_source']=='ORIGINAL_STILL_PENDING'
                     and late['issuing_thread']==cutoff['lanes'][label]['thread']
                     and late['first_issue']==cutoff['lanes'][label]['initial'],'FIRST_ISSUE_PRESERVED')
                filename='management.observer.'+label+'.raw'
                data=read_external(filename,32768,lane['identity'])
                need(data==expected and digest(data)==lane['sha256']==late['sha256'] and
                     late['observed_ns']<=late['result_ns']<=late['completed_ns']<=lane['archive_return_ns']<=info['reader_close_ns']<hard,
                     'LANE_BYTES_AND_TIME')
            need(len({v['identity'] for v in observed.values()})==4,'ARCHIVE_IDENTITY')
            observed_before=dict(observed)
            need(read_external('cutoff.json',8192,witness['identity'])==initial_body,'FIRST_RECORD_PRESERVED')
            current=confirm_live('collector')
            mark('STREAMS_AND_UNKNOWN_VERIFIED',reader=current)
            retained=store_file('outside.before-collector-disposition.json',dict(writer=dispositions['writer'],
                      collector=current,observed=observed_before,first=sealed,readers_closed=True,events=events,confirmed_notice=reply))
            need(doc(retained)['collector']==current,'ACK_ARCHIVE')
            stop_time(hard-4_000_000_000)
            dispose('collector','own retained fixture after original confirmations and external readback')
            outer={}
            for label,h in [('stdout',co),('stderr',ce)]:
                eof=named_controls(api,hard-2_000_000_000,h,collected[label],False)
                h.close(tail=True)
                raw=bytes(collected[label])
                target=run/('outside.collector.'+label+'.raw')
                create(target,raw)
                need(target.read_bytes()==raw,'OUTER_RAW_READBACK')
                outer[label]=dict(file=ref(target,raw),EOF=eof,closed=h.closed)
            need(not collected['stderr'] and len(bytes(collected['stdout']).splitlines())==2,'OUTER_RAW_CONTENT')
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
        report=dict(schema='g2-v1242-dual-late-with-return/1',
            state='DUAL_LATE_BODY_AND_LIVE_REPORT_RETURN_OBSERVED',intent=intent,configuration=config,
            first=sealed,first_state="UNKNOWN_NO_RETRY",before_last_disposition=retained,actor=actor,observed=observed,streams=outer,
            original_processes=dispositions,peaks_before_disposition=peaks,events=events,
            work_until_ns=work,tail_until_ns=hard,observed_close_ns=end,remaining_ns=hard-end,
            source_rechecked_through_both_terminals=True,source_handles=initial_held,ordinary_attempts_remaining=0,
            outer_sdk=api.budget.snapshot(),collector_before_last_report=info['pre_report_meter'],
            collector_after_final_report=last_meter,final_record=cert,
            formal_dispatch_allowed=False,formal_native_starts=0,formal_native_remaining=1,automatic_retries=0,
            formal_role_starts=0,credential_reads=0,protected_writes=0,
            limits=['Inert writer and workspace capture functions only. No positive manager, authority or production observer was executed.',
                    'The two disposable ordinary children are siblings held by the controller. The writer exits by itself and only the waiting collector is disposed.',
                    'No bound on a stuck native call, storage outage, unconfirmed ownership, or a separate elevated host.',
                    'SDK operation meters omit controller file serialization, interpreter bootstrap, writer I/O and printing the final notice.'])
        result=store_file('outside.actual.json',report)
        need(doc(result)['first']==sealed,'FINAL_READBACK')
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
        if children and len(dispositions)<len(children):threading.Event().wait()
        raise

if __name__=='__main__':
    if sys.argv[1:]==['--ordinary-reader']:collector()
    elif sys.argv[1:]==['--one-dual-return-window']:
        owner(json.loads((HERE/'scope.frozen.json').read_bytes()))
    else:raise SystemExit('FIXTURE_ONLY')
