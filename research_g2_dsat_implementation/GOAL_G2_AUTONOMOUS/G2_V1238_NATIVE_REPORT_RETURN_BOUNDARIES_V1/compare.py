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
ledger=checked(ROOT/"G2_V1234_PARTIAL_LEDGER_V1.json","18be852ac10816f5fec1aecedf17a974d9a296304ec3ca457056d613b01d28ca")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1234'
assert prior['acceptance']['sha256']=='d86244b04ddbce8bc4872870d191566f5de0e492f1868dd3324a7fe0da9e3ac4'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}
evidence=checked(ROOT/'G2_V1236_NATIVE_ASYMMETRIC_INDEPENDENT_AUDIT_V1'/'asymmetric.actual.json','621c572c31f646bc2e3515d498839f60c7828c451acf81dc82da410e98e8e731')
audit=doc(evidence)
assert audit['anchor']==ledger and audit['ordinary_attempts_remaining']==0
for x in audit['inventory'].values():read(x)
source=audit['program']
assert source==a['native_V1193_to_V1195_quiet_and_full_fragment']['worktree']
assert not a['native_V1193_to_V1195_quiet_and_full_fragment']['worktree_published']
read(audit['unchanged_published'])

binding=checked(ROOT/'G2_V1237_NATIVE_REPORT_RETURN_WORKTREE_V1'/'notice.binding.json','baf7152ec4810f40e6416987fc45f87780dccfebdfb031e904f03530357fd678')
study=doc(binding)
assert study['anchor']==ledger and study['evidence']==evidence and study['old']==source
assert study['worktree']['sha256']=='916ffc1e22f4c4dd3114c47d822c9b9be403cc23fec512b22074bc469ad47862'
read(study['scope']);read(study['worktree'])
original=audit['inventory']['actual/management.unknown.json']
prior_error=doc(original)
sdk_ref=doc(audit['inventory']['actual/sources-held.json'])['refs']['SDK']
assert sdk_ref['sha256']=='1a8397bec67994ad92746c8de3f56b64e7fd80e1538203f107ba3c1e041a973d'

import sys,types,ast,ctypes
from types import SimpleNamespace
if not __debug__:raise RuntimeError('assertions required')
sdk=types.ModuleType('_ordinary_file_only')
sdk.__file__=sdk_ref['path']
sys.modules[sdk.__name__]=sdk
exec(compile(read(sdk_ref),sdk.__file__,'exec',dont_inherit=True),sdk.__dict__)
top=HERE/'observations'
CASES=('complete','flush_exception','close_exception')
class Wait:
    def __init__(self):
        self.hits=0
    def wait(self):
        self.hits+=1
def get_procedures(item,env,selected):
    nodes=[v for v in ast.parse(read(item)).body if getattr(v,'name',None) in selected]
    assert len(nodes)==len(selected)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),item['path'],'exec'),env)
    return env
class FileCall:
    def __init__(self,owner,raw):
        self.owner=owner
        self.raw=raw
    def __enter__(self):
        return self.raw.__enter__()
    def __exit__(self,kind,value,tb):
        self.raw.__exit__(kind,value,tb)
        assert self.raw.closed
        self.owner.events.append('underlying_close_return')
        if self.owner.case=='close_exception':raise OSError('TEST_CLOSE_EXCEPTION')
        self.owner.events.append('close_reported')
class Target:
    def __init__(self,api,case,folder):
        self.case=case
        self.folder=folder
        self.real=api
        self.budget=api.budget
        self.events=[]
        self.initial=None
    def open(self,path,*args,**kwargs):
        assert not self.events and kwargs['create'] and path==self.folder/'management.unknown.json'
        self.events.append('create_once')
        return FileCall(self,self.real.open(path,*args,**kwargs))
    def identity(self,h,path):
        self.initial=self.real.identity(h,path)
        self.events.append('empty_identity')
        return self.initial
    def write(self,h,body):
        assert body==read(original)
        self.real.write(h,body)
        self.events.append('write_return')
    def flush(self,h):
        self.real.flush(h)
        self.events.append('underlying_flush_return')
        if self.case=='flush_exception':raise OSError('TEST_FLUSH_EXCEPTION')
        self.events.append('flush_reported')
def run_notice(program,folder,fixture,substitute=None):
    wait=Wait()
    wire=[]
    def output(line,*,flush):
        assert flush and type(line) is str and not wire
        wire.append((line+'\r\n').encode('ascii'))
    from threading import Lock
    env=dict(api=fixture,DIRECTORY=folder,PRIVATE=f'O:{sdk.OWNER_SID}G:{sdk.OWNER_SID}D:P(A;;GA;;;{sdk.OWNER_SID})(A;;GA;;;SY)',
        threading=SimpleNamespace(Event=lambda:wait,Lock=Lock),print=output,json=json,sha256=sha256)
    get_procedures(program,env,{'require','retained_report','persist_manager_file','record','ManagerRetention'})
    env['manager_retention']=env['ManagerRetention'](1096567,524288)
    if substitute is not None:env['record']=substitute
    env['retained_report'](prior_error['reason'],prior_error['extra'])
    assert wait.hits==len(wire)==1
    return wire[0],env['manager_retention'].snapshot()
def put(name,raw):
    dest=top/name
    create(dest,raw)
    return ref(dest,raw)
def local_actor(api):
    current=SimpleNamespace(value=api.GetCurrentProcess())
    token=api.token(current)
    assert token['user_sid']==sdk.OWNER_SID and token['type']==1 and not token['appcontainer'] and token['elevated']==0
    return api.fingerprint(current,expected_pid=os.getpid())
def main():
    assert sys.argv[1:]==['--one-ordinary-batch'] and not top.exists()
    top.mkdir()
    seal=put('intent.json',encode(dict(anchor=ledger,binding=binding,code=ref(Path(__file__),Path(__file__).read_bytes()),
        cases=CASES,old_body=original,max_per_case=1,role_starts=0,automatic_retries=0)))
    result=dict(schema='g2-v1238-file-return-boundaries/1',intent=seal,anchor=ledger,state='UNKNOWN_NO_RETRY',cases={},
        formal_native_starts=0,formal_native_remaining=1,formal_dispatch_allowed=False,formal_role_starts=0,
        automatic_retries=0,attempts_remaining=0,protected_writes=0)
    try:
        limits=sdk.default_limits()
        limits['R1']['process_starts']=0
        limits['R4']['files']=3
        limits['R8'].update(work_seconds=10,tail_seconds=15)
        api=sdk.Win32(sdk.new_budget(limits))
        result['actor']=local_actor(api)
        api.budget.cleanup=True
        reference=dict(path=original['path'],identity=doc(audit['inventory']['actual/outside.actual.json'])['observed']['management.unknown.json']['identity'],
                       bytes=original['bytes'],sha256=original['sha256'])
        def successful(*args):return reference
        def refused(*args):raise OSError('TEST_INDETERMINATE')
        old=[run_notice(source,top,None,fn)[0] for fn in (successful,refused)]
        assert old[0]==old[1]==read(audit['inventory']['actual/outside.collector.stdout.raw']).splitlines(keepends=True)[-1]
        result['old_replay']=put('old-both-notices.raw',b''.join(old))
        for case in CASES:
            folder=top/case
            folder.mkdir()
            test=Target(api,case,folder)
            before=api.budget.snapshot()
            line,reservations=run_notice(study['worktree'],folder,test)
            after=api.budget.snapshot()
            captured=put(case+'.notice.raw',line)
            msg=json.loads(line)
            assert len(line)<=1024 and msg['reason']==prior_error['reason'] and msg['state']==prior_error['state']
            assert api.budget.live_handles==0 and not api.budget.retained
            target=folder/'management.unknown.json'
            facts,data=api.file_bytes(target,8192,expected_id=test.initial['identity'])
            record=ref(target,data)
            assert data==read(original)
            confirmation=msg['archive']
            if case=='complete':
                assert confirmation==dict(identity=facts['identity'],bytes=len(data),sha256=digest(data),record_returned=True,meter_after_record=after)
                assert test.events[-1]=='close_reported'
            else:assert confirmation is None
            result['cases'][case]=dict(before=before,after=after,notice=captured,file=record,
                physical_id=facts['identity'],events=test.events,retention=reservations,wait_request_intercepted=True)
        assert len({v['physical_id'] for v in result['cases'].values()})==3
        result['final']=api.budget.snapshot()
        assert api.budget.created_files==3 and api.budget.process_starts==0 and api.budget.live_handles==0
        result['state']='ORDINARY_NOTICE_DISTINGUISHES_RETURN_FROM_SAME_CONTENT_FAILURE'
    except BaseException:
        import traceback
        result['issue']=traceback.format_exc()[-1550:]
    item=put('actual.json',encode(result))
    print(json.dumps([item,result['state'],result.get('issue')]))
    return 2 if 'issue' in result else 0
if __name__=='__main__':raise SystemExit(main())
