"""One paired no-output interval before the first fragment. No process or dispatch entry."""
import ast,ctypes,queue,sys,threading,time,types
from ctypes import wintypes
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

if not __debug__:raise RuntimeError('assertions required')
cfg=doc(checked(HERE/'pair.frozen.json','e039e1d6806e4497c8953d74e68340aa9d28a40101c51cb0012104bf47349a20'))
assert cfg['anchor']==ledger and cfg['formal_role_starts']==0 and cfg['maximum']==1
read(cfg['scope'])
timing_ref=a['native_V1172_in_person_comparison_and_R8']['readback']
timing=doc(timing_ref)
elapsed=doc(timing['result'])['elapsed_ns']
assert elapsed==19_249_198_100
prior=a['native_V1181_to_V1186_worktree_timed_read_and_retention']
assert prior['worktree']==cfg['existing']
route=doc(doc(prior['binding'])['route'])['selected_components']
sdk=types.ModuleType('_ordinary_quiet_clock')
sdk.__file__=route['WindowsHostSDK']['path']
sys.modules[sdk.__name__]=sdk
exec(compile(read(route['WindowsHostSDK']),sdk.__file__,'exec'),sdk.__dict__)
def subset(info,names):
    tree=ast.parse(read(info))
    body=[node for node in tree.body if getattr(node,'name',None) in names or
           (isinstance(node,ast.Assign) and any(getattr(t,'id',None) in names for t in node.targets))]
    assert len(body)==len(names)
    env=dict(ctypes=ctypes,wintypes=wintypes,json=json,os=os,threading=threading,queue=queue,sha256=sha256)
    exec(compile(ast.Module(body=body,type_ignores=[]),info['path'],'exec'),env)
    return types.SimpleNamespace(**{k:env[k] for k in names})
Capture=subset(route['Observer'],{'require','EventCapture'}).EventCapture
names={'require','OverlappedPacket','OverlappedByteReader','settle_manager_pending_read',
       'bind_manager_capture_kernel','drain_manager_capture_in_custody','open_manager_capture_pair',
       'close_manager_pipes','ERROR_BROKEN_PIPE','ERROR_IO_PENDING'}
class Trace:
    def __init__(self,kernel):
        self.kernel=kernel
        self.rows=[]
        self.first=threading.Event()
    def __getattr__(self,name):
        return getattr(self.kernel,name)
    def GetOverlappedResultEx(self,h,packet,width,ms,alert):
        row=dict(handle=h,packet=ctypes.addressof(packet._obj),requested_wait_ms=ms,
                 thread=threading.get_native_id(),before=time.perf_counter_ns())
        self.first.set()
        ok=self.kernel.GetOverlappedResultEx(h,packet,width,ms,alert)
        code=0 if ok else ctypes.get_last_error()
        row.update(after=time.perf_counter_ns(),ok=bool(ok),status=code,returned=width._obj.value)
        self.rows.append(row)
        ctypes.set_last_error(code)
        return ok

def prepare(tag,clock,limits):
    group=types.SimpleNamespace(tag=tag,pipes=[],members={})
    group.api=api=sdk.Win32(sdk.new_budget(limits,shared=clock))
    api.budget.charge('local_ordinary_only')
    local=api.token(types.SimpleNamespace(value=api.GetCurrentProcess()))
    assert local['type']==1 and local['elevated']==0 and local['user_sid']==sdk.OWNER_SID and not local['appcontainer']
    group.lib=lib=subset(cfg[tag],names)
    real=lib.bind_manager_capture_kernel(api)
    desc=f'O:{sdk.OWNER_SID}G:{sdk.OWNER_SID}D:P(A;;GA;;;{sdk.OWNER_SID})(A;;GA;;;SY)'
    for lane,n in [('stdout',32768),('stderr',8192)]:
        trace=Trace(real)
        ad,writer=lib.open_manager_capture_pair(sdk,api,trace,group.pipes,desc)
        ad.work_fence=api.budget.work_until_ns
        cap=Capture(ad,ad.pipe,n,events=lane=='stdout')
        cap.thread=threading.Thread(target=lib.drain_manager_capture_in_custody,args=(cap,ad),daemon=False)
        group.members[lane]=types.SimpleNamespace(ad=ad,writer=writer,cap=cap,trace=trace)
    return group

def run_pair():
    assert read(cfg['existing']).count(b'ms = min(1000,max(1,remaining // 1_000_000))')==1
    assert read(cfg['revised'])==read(cfg['existing']).replace(
        b'ms = min(1000,max(1,remaining // 1_000_000))',b'ms = min(0xFFFFFFFE,max(1,remaining // 1_000_000))',1)
    limits=sdk.default_limits()
    limits['R1']['process_starts']=0
    limits['R3']['handles']=16
    begin=sdk.moment_ns()
    limits['R8'].update(work_seconds=35,tail_seconds=10)
    until=begin+35_000_000_000
    clock={'--work-until':str(until),'--tail-until':str(until+10_000_000_000)}
    out=HERE/'paired'
    out.mkdir()
    intent=out/'pair.intent.json'
    create(intent,encode(dict(anchor=ledger,frozen=ref(HERE/'pair.frozen.json',(HERE/'pair.frozen.json').read_bytes()),
          source=ref(Path(__file__),Path(__file__).read_bytes()),duration_ns=elapsed,
          timer_evidence=timing_ref,shared=clock,per_owner_limits=limits,formal_role_starts=0,automatic_retries=0)))
    groups=[]
    payloads={'stdout':b'{"event":"AFTER_QUIET"}\n','stderr':b'\x00quiet\xff'}
    try:
        for tag in ('existing','revised'):groups.append(prepare(tag,clock,limits))
        members=[m for g in groups for m in g.members.values()]
        for m in members:m.cap.start()
        for m in members:assert m.trace.first.wait(2) and m.ad.pending is not None
        held=[m.ad.pending for m in members]
        start=time.perf_counter_ns()
        time.sleep(elapsed/1_000_000_000)
        woke=time.perf_counter_ns()
        assert woke-start>=elapsed and woke<until
        for original,m in zip(held,members,strict=True):
            assert m.ad.pending is original and m.cap.thread.is_alive() and not m.cap.raw
        # All four original requests are still outstanding. Write the two matching payloads.
        for lane,data in payloads.items():
            for group in groups:
                m=group.members[lane]
                m.sent=time.perf_counter_ns()
                group.api.write(m.writer,data)
                m.writer.close()
        for m in members:
            m.cap.thread.join(timeout=3)
            assert not m.cap.thread.is_alive() and m.cap.eof and m.ad.pending is None and m.ad.first_cutoff is None
            assert not m.cap.issue and not m.ad.late_error
        outputs={}
        for g in groups:
            lanes={}
            assert g.members['stdout'].cap.queue.get_nowait()=={'event':'AFTER_QUIET'}
            for lane,m in g.members.items():
                events=m.trace.rows
                assert events and events[0]['before']<=start
                done=next(i for i,v in enumerate(events) if v['ok'])
                assert all(not x['ok'] and x['status']==258 for x in events[:done])
                packet=events[0]['packet']
                assert all(x['packet']==packet and x['handle']==m.ad.pipe.value for x in events[:done+1])
                assert m.sent>=woke and events[done]['after']>=m.sent
                assert events[done]['returned']==len(payloads[lane])
                data=bytes(m.cap.raw)
                assert data==payloads[lane]
                p=out/(g.tag+'.'+lane+'.raw')
                create(p,data)
                lanes[lane]=dict(body=ref(p,data),first_original_timeout_count=done,all_timed_result_calls=events,
                                 send_begin_ns=m.sent,eof=True,thread_joined=True)
            g.lib.close_manager_pipes(g.pipes,[m.ad for m in g.members.values()])
            assert not g.api.budget.retained and g.api.budget.live_handles==g.api.budget.process_starts==0
            charge=g.api.budget.request_account()
            row,=[r for r in charge['rows'] if r[0]=='GetOverlappedResultEx_capture']
            count=sum(len(m.trace.rows) for m in g.members.values())
            assert row[2]==count==row[5] and row[3]==4*count
            n=sum(v['first_original_timeout_count'] for v in lanes.values())
            outputs[g.tag]=dict(lanes=lanes,first_packet_timeouts=n,additional_read_bytes=4*n,
                                additional_clocks_for_timeout_calls=2*n,snapshot=g.api.budget.snapshot(),charges=charge)
        finish=sdk.moment_ns()
        assert finish<until
        result=dict(schema='g2-v1193-real-dual-quiet-window/1',state='MEASURED_LOCAL_QUIET_INTERVAL',
                    intent=ref(intent,intent.read_bytes()),start_ns=start,woke_ns=woke,elapsed_ns=woke-start,
                    groups=outputs,one_process_sdk_clock=groups[-1].api.budget.snapshot()['clock_reads'],
                    extra_QPC_observations_outside_sdk=2+sum(1+2*len(m.trace.rows) for m in members),
                    final_same_window_ns=finish,formal_dispatch_allowed=False,formal_native_starts=0,
                    formal_native_remaining=1,role_starts=0,protected_writes=0,remaining=0,automatic_retries=0,
                    scope='Two ordinary groups, two local pipes each. Only first-packet timeouts priced. QPC observations in the trace, file writes and harness overhead are distinct from SDK charges.')
        report=out/'quiet.actual.json'
        create(report,encode(result))
        print(json.dumps([ref(report,report.read_bytes()),woke-start,[(tag,y['first_packet_timeouts']) for tag,y in outputs.items()]]))
    except BaseException as error:
        import traceback
        issue=dict(state='UNKNOWN_NO_RETRY',reason=str(error),traceback=traceback.format_exc()[-1500:])
        create(out/'first.issue.json',encode(issue))
        print(issue,flush=True)
        raise

if __name__=='__main__':
    assert sys.argv[1:]==['--quiet-pair-once']
    run_pair()
