"""Ordinary two-lane component controls only. No authority, Observer or Manager process launch."""
import ast, ctypes, sys, threading, time, queue, types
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
ledger=checked(ROOT/"G2_V1178_PARTIAL_LEDGER_V1.json","c03681416c35b545f5ebb9b0fa295d8d5439c5ece4bd11149cabcd3a6ae1cb7e")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1178'
assert prior['acceptance']['sha256']=='764d0e605f70879048bcc8c5d8327f7834b9307488db0e9b6394ad200ca19af6'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

if not __debug__:raise RuntimeError("requires assertions")
binding=checked(ROOT/"G2_V1183_NATIVE_MANAGER_TIMED_RESULT_WORKTREE_V1/timed.binding.json",
                "06e3cdba71d370ac96c53f653d59e3f2a88008911a93629d9d45439e5b4d7801")
revision=doc(binding)
assert revision['anchor']==ledger and not revision['formal_dispatch_allowed']
read(revision['scope'])
read(revision['old'])
roles=doc(revision['route'])['selected_components']
def subset(info, names, code):
    tree=ast.parse(read(info))
    rows=[n for n in tree.body if getattr(n,'name',None) in names or
           (isinstance(n,ast.Assign) and any(getattr(k,'id',None) in names for k in n.targets))]
    assert len(rows)==len(names)
    exec(compile(ast.Module(body=rows,type_ignores=[]),info['path'],'exec'),code)
    return code
sdk=types.ModuleType('_v1182_local_io')
sdk.__file__=roles['WindowsHostSDK']['path']
sys.modules[sdk.__name__]=sdk
exec(compile(read(roles['WindowsHostSDK']),sdk.__file__,'exec'),sdk.__dict__)
c_type=subset(roles['Observer'],{'require','EventCapture'},dict(threading=threading,queue=queue,json=json))['EventCapture']
names={'require','OverlappedPacket','OverlappedByteReader','bind_manager_capture_kernel',
       'open_manager_capture_pair','drain_manager_capture_in_custody','settle_manager_pending_read',
       'archive_manager_failure_lanes','close_manager_pipes','remaining_seconds','ManagerRetention',
       'persist_manager_file','ERROR_BROKEN_PIPE','ERROR_IO_PENDING'}
def control(which):
    assert which=='late'
    late=which=='late'
    f=HERE/which
    manifest=doc(ref(HERE/'test.inputs.json',(HERE/'test.inputs.json').read_bytes()))
    assert manifest['checker']==ref(Path(__file__),Path(__file__).read_bytes()) and manifest['worktree_binding']==binding
    assert manifest['limits'][which]==1 and manifest['automatic_retries']==0
    impl=subset(revision['worktree'],names,dict(ctypes=ctypes,wintypes=wintypes,threading=threading,
        json=json,os=os,sdk=sdk,sha256=sha256,DIRECTORY=f))
    spec=sdk.default_limits()
    spec['R1']['process_starts']=0
    spec['R4'].update(files=2,directories=0)
    spec['R3']['handles']=10
    spec['R8'].update(work_seconds=4,tail_seconds=12)
    api=sdk.Win32(sdk.new_budget(spec))
    end=api.budget.tail_until_ns
    cut=api.budget.work_until_ns
    kernel=impl['bind_manager_capture_kernel'](api)
    desc=f"O:{sdk.OWNER_SID}G:{sdk.OWNER_SID}D:P(A;;GA;;;{sdk.OWNER_SID})(A;;GA;;;SY)"
    account=impl['ManagerRetention'](1096567,524288)
    impl.update(api=api,PRIVATE=desc,manager_retention=account)
    f.mkdir()
    intent=f/'intent.json'
    create(intent,encode(dict(mode=which,checker=manifest['checker'],binding=binding,
           starts=0,automatic_retries=0,limits=spec,work_until_ns=cut,tail_until_ns=end)))
    labels=['stdout','stderr']
    initial=[b'{"event":"FIRST"}\n',b'error-prefix\n']
    suffix=[b'{"event":"LATE_UNUSED","value":"'+b'X'*724+b'"}\n',bytes(range(256))*5+b'raw']
    captures=[]
    adapters=[]
    writers=[]
    pipes=[]
    first=None
    try:
        for j in range(2):
            adapter,writer=impl['open_manager_capture_pair'](sdk,api,kernel,pipes,desc)
            writers.append(writer)
            adapters.append(adapter)
            adapter.work_fence=cut
            cap=c_type(adapter,adapter.pipe,32768 if j==0 else 8192,events=j==0)
            cap.thread=threading.Thread(target=impl['drain_manager_capture_in_custody'],args=(cap,adapter))
            captures.append(cap)
        for cap in captures:cap.start()
        for j,w in enumerate(writers):
            api.write(w,initial[j])
            if not late:w.close()
        assert captures[0].event("FIRST",seconds=2)=={'event':'FIRST'}
        if late:
            for cap in captures:
                assert cap.done.wait(6) and cap.issue and cap.issue['message']=='CAPTURE_OVERLAPPED_DEADLINE'
            assert all(c.thread.is_alive() and not c.eof for c in captures)
            assert all(ad.pending and ad.first_cutoff for ad in adapters)
            first_file=f/'cutoff.json'
            create(first_file,encode(dict(state='UNKNOWN_NO_RETRY',cutoff=cut,at=sdk.moment_ns(),
                issues=[c.issue for c in captures],prefixes=[digest(c.raw) for c in captures],
                live_threads=[ad.first_cutoff['thread'] for ad in adapters],
                pending=len(api.budget.retained),meter=api.budget.snapshot())))
            first=ref(first_file,first_file.read_bytes())
            assert doc(first)['pending']==2 and doc(first)['prefixes']==[digest(b) for b in initial]
            api.budget.cleanup=True
            for j,w in enumerate(writers):
                api.write(w,suffix[j],tail=True)
                w.close(tail=True)
        for cap in captures:
            cap.thread.join(timeout=2)
            assert not cap.thread.is_alive() and cap.done.is_set()
        assert all(ad.pending is None and ad.late_error is None for ad in adapters)
        assert not api.budget.retained and captures[0].queue.empty()
        api.budget.cleanup=True
        archived={}
        if late:
            impl['archive_manager_failure_lanes'](archived,captures,adapters)
            assert archived['failure_capture']['state']=='UNKNOWN_NO_RETRY'
        info={}
        for j,k in enumerate(labels):
            cap,ad=captures[j],adapters[j]
            body=initial[j]+(suffix[j] if late else b'')
            assert bytes(cap.raw)==body
            path=f/('management.observer.'+k+'.raw')
            if late:
                saved=archived['failure_capture']['lanes'][k]
                assert saved['EOF'] and saved['late']['EOF'] and not cap.eof
                assert saved['late']['first_issue']==cap.issue==doc(first)['issues'][j]
                assert saved['late']['state']=='UNKNOWN_NO_RETRY' and saved['late']['result_source']=='ORIGINAL_STILL_PENDING'
                assert saved['late']['issuing_thread']==doc(first)['live_threads'][j]
                assert saved['late']['prefix_sha256']==digest(initial[j])
                assert saved['late']['original_sha256']==digest(suffix[j][:saved['late']['original_returned']])
                assert saved['sha256']==digest(body) and saved['bytes']==len(body)
                assert cut<=saved['late']['observed_ns']<=doc(first)['at']<saved['late']['result_ns']<=saved['late']['completed_ns']<=saved['archive_return_ns']<end
            else:
                assert not cap.issue and cap.eof and ad.first_cutoff is None and ad.late is None
                identity=impl['persist_manager_file'](path,body,report_identity=True)
                saved=dict(identity=identity["identity"],EOF=True)
            assert path.read_bytes()==body
            info[k]=dict(file=ref(path,body),identity=saved['identity'],initial_eof=cap.eof,
                         initial_issue=cap.issue,late=ad.late,thread_joined=True)
        assert len(account.claimed)==2 and account.normal==sum(v['file']['bytes'] for v in info.values())
        impl['close_manager_pipes'](pipes,adapters)
        finish=sdk.moment_ns()
        assert finish<end and api.budget.live_handles==api.budget.process_starts==0
        if first:read(first)
        result=dict(mode=which,manager_charges=api.budget.request_account(),state=('UNKNOWN_NO_RETRY_LATE_RAW_PRESERVED' if late else 'PASS_ORDINARY_LANES'),
            original_cutoff=first,streams=info,work_until_ns=cut,tail_until_ns=end,closed_ns=finish,
            intent=ref(intent,intent.read_bytes()),meter=api.budget.snapshot(),archive_account=account.snapshot(),
            observed_event_count=1,late_events_accepted=0,role_starts=0,protected_writes=0,formal_native_starts=0,
            formal_native_remaining=1,formal_dispatch_allowed=False,automatic_retries=0)
        target=f/'actual.json'
        create(target,encode(result))
        print(json.dumps([ref(target,target.read_bytes()),result['state'],result['meter']]),flush=True)
    except BaseException as problem:
        import traceback
        status=dict(state='UNKNOWN_NO_RETRY',issue=traceback.format_exc()[-1400:],meter=api.budget.snapshot(),
            retained=len(api.budget.retained),formal_native_starts=0,automatic_retries=0)
        create(f/'issue.json',encode(status))
        print(json.dumps(status),flush=True)
        if api.budget.retained:threading.Event().wait()
        raise

if __name__=='__main__':
    assert len(sys.argv)==2 and sys.argv[1]=='--timed-late-only'
    control('late')
