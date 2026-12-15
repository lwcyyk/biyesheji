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
ledger=checked(ROOT/"G2_V1275_PARTIAL_LEDGER_V1.json","c697b1c2da22980932d80993866713d6c9325175f65317044e9c3f399a2a8069")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1275'
assert prior['acceptance']['sha256']=='253b1ac9b6e5b6e350eae5ce3b0d603f90d7b4b65d33a6e0e7f0bf57c1721aea'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

import ast
base_stage=a['r56_V1221_to_V1223_image_profile_and_staged_set']['prepared_only']
prior_stage=doc(base_stage)
boundary=a['r56_V1259_to_V1262_late_parent_mapping']['independent']
initial=a['r56_V1257_V1258_nested_prefix_origins']['audit']
study=doc(boundary)
assert study['prior']==initial and doc(initial)['build']==base_stage
assert study['comparisons']['synchronous_then_thread']['first_seen']=='single_thread_active'
assert not prior_stage['formal_loader_enabled'] and not prior_stage['protected_publication_done']
prior_files={Path(i['path']).name:i for i in prior_stage['files']}
assert len(prior_files)==22
def const(body,key):
    return ast.literal_eval(next(n.value for n in ast.parse(body).body if isinstance(n,ast.Assign)
          and any(getattr(t,'id',None)==key for t in n.targets)))
def all_functions(raw):
    return {node.name:ast.dump(node) for node in ast.parse(raw).body if isinstance(node,ast.FunctionDef)}
build=checked(ROOT/'G2_V1277_R56_RECEIPT_IMAGE_GUARD_WORKTREE_V1'/'candidate.json','7312adf7a0b240fe031e337eae6ebb123fbc527ed617b98f222e10a8490e2417')
candidate=doc(build)
assert candidate['anchor']==ledger and candidate['first_counterexample']==boundary and candidate['prior']==base_stage
assert candidate['formal_loader_enabled']==candidate['formal_dispatch_allowed']==False
assert candidate['formal_native_starts']==candidate['formal_R56_starts']==candidate['protected_writes']==0
for key in ('scope','builder','patch'):read(candidate[key])
sources={Path(row['path']).name:row for row in candidate['files']}
assert len(sources)==22 and set(sources)==set(prior_files)
for name,row in sources.items():
    assert row['parent_sha256']==prior_files[name]['sha256']
    if name.endswith('.py'):compile(read(row),row['path'],'exec')
    else:read(row)
loader=read(sources['direct_loader.py'])
assert const(loader,'_QUALIFIED_LOADER_READY') is False and all_functions(loader)['main']==all_functions(read(prior_files['direct_loader.py']))['main']
assert all((sources[n]['bytes'],sources[n]['sha256'])==(size,h) for n,size,h in const(loader,'_SPECS').values())
controls=checked(ROOT/'G2_V1278_R56_TERMINAL_GUARD_BOUNDARIES_V1'/'controls.json','be5543300d31068b2d5a89e7a04bec700404d5c5e5c805d3204b8e07e6d1b3e4')
model=doc(controls)
assert model['build']==build and model['anchor']==ledger and len(model['tests'])==27 and len(model['budget_rows'])==6

wold=doc(prior_stage['V1220'])
old_owner=doc(wold['owner'])
old_local=doc(old_owner['inside'])
previous_data=doc(old_local['intent'])
public={k:v for k,v in previous_data['inputs'].items() if k in ('fixture','manifest','Driver','proposal')}
public['candidate']=sources['targeted_validator.py']
assert len(public)==5 and const(read(public['candidate']),'DRIVER_SHA')==public['Driver']['sha256']
limits=previous_data['limited'].copy()
assert limits['win32']==512 and limits['trace']==20480 and limits['io']==10000
limits['win32']=1024
prior_set=a['r56_V1229_to_V1232_grouped_comparison']['groups']
data=doc(prior_set)
assert data['staged']==base_stage and len(data['sources'])==110
helper=data['helper']
image=Path(r'D:\G2-CC02-FormalHostCode-V1\G2_R56_PY312_V2\python.exe')
cwd=ROOT.parent.parent/'auth-lifecycle'
cat=doc(prior_stage['V942'])
original_dir=Path(prior_files['direct_loader.py']['path']).parent
projected=Path(prior_files['direct_loader.py']['future_path']).parent
def local_path(z):
    p=Path(z)
    return Path(sources[p.name]['path']) if p.parent in (projected,original_dir) else p
def minimum(rows):
    return [{k:r[k] for k in ('path','identity','bytes','sha256')} for r in rows]
initial_set={Path(sources['g2_platform_abi.cp312-win_amd64.pyd']['path']) if 'g2_platform_abi.' in k else Path(k)
    for k in cat['proposed_shared_image_rows']}
minimums=doc(prior_stage['minimum_lists'])
assert len(initial_set)==17 and not minimums['approved'] and not minimums['execution_authorized']
def role_paths(role):
    group=minimums['L_W_shared' if role in ('L','W') else role]
    return [local_path(row['path']) for row in group.get('files',group.get('runtime_files'))]
cases=['ROOT','H','L','W','H_extra']
expected_paths={role:role_paths(role) for role in cases[:4]}
assert [len(expected_paths[key]) for key in cases[:4]]==[91,93,99,99]
assert all(initial_set<=set(value) for value in expected_paths.values())

from contextlib import ExitStack
import ctypes,sys,types,subprocess,time
from ctypes import wintypes
script=checked(HERE/'exercise.py','19bba286393305bb61297de17a5a7e4e73b77ee7f501cbbbf0392abf5d83da0d')
assert helper['sha256']=='a7ad16614a70e755f96764a739521210d8cdb6fb7ed5695ca34acabe3316f92c'
mod=types.ModuleType('_locked_regular_files')
mod.__file__=helper['path']
exec(compile(read(helper),mod.__file__,'exec'),mod.__dict__)
api=ctypes.WinDLL('kernel32.dll',use_last_error=True)
api.GetProcessTimes.argtypes=[wintypes.HANDLE]+[ctypes.POINTER(ctypes.c_ulonglong)]*4
api.GetProcessTimes.restype=wintypes.BOOL
api.GetProcessId.argtypes=[wintypes.HANDLE]
api.GetProcessId.restype=wintypes.DWORD
def stamp(child):
 times=[ctypes.c_ulonglong() for _ in range(4)]
 h=wintypes.HANDLE(int(child._handle))
 assert api.GetProcessTimes(h,*(ctypes.byref(t) for t in times))
 assert api.GetProcessId(h)==child.pid
 return dict(pid=child.pid,created=str(times[0].value),exited=str(times[1].value))

class Handles(ExitStack):
    def __init__(self):
        super().__init__()
        self.closed=[]
    def callback(self,f,*a,**k):
        assert f is os.close and len(a)==1
        def finish(fd):
            f(fd)
            self.closed.append(fd)
        return super().callback(finish,*a,**k)


live=HERE/'observations'
def save(name,data):
    path=live/name
    raw=data if type(data) is bytes else encode(data)
    create(path,raw)
    return ref(path,raw)
def one(case,info,ready):
    deadline=info['deadline_ns']
    before=time.perf_counter_ns()
    assert before<deadline
    with subprocess.Popen([str(image),'-I','-S','-B','-X','utf8',script['path'],'--local-guard-only',case,ready['sha256']],
           cwd=str(cwd),env={'SystemRoot':r'C:\Windows','WINDIR':r'C:\Windows'},
           stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,close_fds=True,creationflags=8) as child:
        born=stamp(child)
        intro=dict(holder=info['holder'],recipient={k:born[k] for k in ('pid','created')})
        ticket=save(case+'.birth.json',dict(identity=born,owner=info['holder'],ready=ready,observed=time.perf_counter_ns(),start=before))
        late=False
        try:out,err=child.communicate(encode(intro),timeout=max(.1,min(32,(deadline-time.perf_counter_ns())/1e9)))
        except subprocess.TimeoutExpired:
            late=True
            save(case+'.cutoff.json',dict(state='UNKNOWN_NO_RETRY',birth=ticket))
            out,err=child.communicate()
        end=stamp(child)
        code=child.returncode
        eof=child.stdout.closed and child.stderr.closed
    child._handle.Close()
    stdout=save(case+'.stdout.raw',out)
    stderr=save(case+'.stderr.raw',err)
    stop=time.perf_counter_ns()
    terminal=save(case+'.terminal.json',dict(birth=ticket,original=end,exit=code,stdout=stdout,stderr=stderr,streams_ended=eof,
          close_returned=True,observed=stop,late=late))
    assert born['pid']==end['pid'] and born['created']==end['created'] and int(end['exited'])>int(born['created']) and born['exited']=='0'
    assert not late and stop<deadline and eof
    return terminal
def roster():
    inputs={}
    for item in data['sources']:
        p=Path(item['path'])
        if p.parent==original_dir:
            h=sources[p.name]
            assert item['sha256']==h['parent_sha256']
            inputs[local_path(p)]=dict(path=h['path'],bytes=h['bytes'],sha256=h['sha256'],links=1)
        else:inputs[p]=item
    assert len(inputs)==110 and inputs[image]['sha256']=='50f885251e42eb8cd1fbf5d4fbcc01efdbe8b9f4d4379e16664d4d0f3d4a9869'
    for h in [script,ref(Path(__file__),Path(__file__).read_bytes()),helper,controls,base_stage,build,prior_set,candidate['scope'],
              study['extra_input'],doc(study['extra_input'])['late'],*public.values()]:
        p=Path(h['path'])
        if p in inputs:
            assert inputs[p]['sha256']==h['sha256']
        else:inputs[p]=h
    assert all(set(group)<=inputs.keys() for group in expected_paths.values())
    return inputs
def guard(stack,held,p,item):
    assert not p.lstat().st_file_attributes&0x400
    fd,h=mod.original_source(stack,p)
    fact,cost=mod.check_body(fd,h,item if 'identity' in item else None)
    st=os.fstat(fd)
    assert st.st_nlink==item.get('links',1) and fact['sha256']==item['sha256'] and fact['bytes']==item['bytes']
    held.append((fd,h,dict(path=str(p),**fact,**cost,links=st.st_nlink,mtime=st.st_mtime_ns)))
def recheck(held):
    for fd,h,row in held:
        st=os.fstat(fd)
        assert (mod.file_id(h),st.st_size,st.st_mtime_ns,st.st_nlink)==(row['identity'],row['bytes'],row['mtime'],row['links'])
def main():
    assert sys.argv[1:]==['--one-ordinary-prefix-set'] and not live.exists()
    claims=roster()
    live.mkdir()
    t=time.perf_counter_ns();until=t+90_000_000_000
    here=type('Current',(),{'_handle':-1,'pid':os.getpid()})()
    myself=stamp(here)
    assert int(myself['created'])>0 and int(myself['exited'])==0
    holder={k:myself[k] for k in ('pid','created')}
    purpose=save('outside.intent.json',dict(scope=ref(HERE/'SCOPE.md',(HERE/'SCOPE.md').read_bytes()),owner=ref(Path(__file__),Path(__file__).read_bytes()),
        anchor=ledger,holder=holder,component=script,build=build,controls=controls,prior_inputs=prior_set,
        old_model=prior_stage['V1220'],ordered_cases=cases,quota_each=1,automatic_retries=0,begin=t,deadline=until,
        maximum_ordinary_children=5,formal_native_starts=0,formal_R56_starts=0,protected_writes=0))
    summary=dict(schema='g2-v1279-standalone-ordinary-guard/1',intent=purpose,state='UNKNOWN_NO_RETRY',anchor=ledger,terminals={},
       formal_R56_starts=0,formal_native_starts=0,formal_native_remaining=1,formal_dispatch_allowed=False,automatic_retries=0,
       protected_writes=0,ordinary_remaining=0)
    try:
        with Handles() as stack:
            held=[]
            for p,row in claims.items():guard(stack,held,p,row)
            index={Path(r['path']):r for _,_,r in held}
            assert len(index)==len(held)==len(set(row['identity'] for row in index.values()))
            catalogues={}
            for key,paths in expected_paths.items():
                book=save(key+'.catalogue.json',dict(formal_dispatch_allowed=False,role=key,ordinary=True,rows=minimum([index[p] for p in paths])))
                catalogues[key]=book
                guard(stack,held,Path(book['path']),book)
            recheck(held)
            cfg=dict(intent=purpose,holder=holder,physical=[r for _,_,r in held],catalogues=catalogues,public=public,files=sources,
                initial=minimum([index[p] for p in sorted(initial_set)]),limits=limits,deadline_ns=until,python=str(image),script=script,
                abi=sources['g2_platform_abi.cp312-win_amd64.pyd']['path'],held_at=time.perf_counter_ns(),formal_role_starts=0)
            ready=save('ready.json',cfg)
            guard(stack,held,Path(ready['path']),ready)
            summary['ready']=ready
            for case in cases:
                summary['terminals'][case]=one(case,cfg,ready)
                assert not stack.closed
            recheck(held)
            summary.update(held_through_end=len(held),last_identity_ns=time.perf_counter_ns())
        assert len(stack.closed)==len(set(stack.closed))==len(held) and time.perf_counter_ns()<until
        summary.update(original_close_returns=len(stack.closed),closed_ns=time.perf_counter_ns())
        if all(doc(r)['exit']==0 and not read(doc(r)['stderr']) for r in summary['terminals'].values()):
            summary['state']='LOCAL_TERMINAL_GUARD_CASES_OBSERVED'
    except BaseException:
        import traceback
        summary['issue']=traceback.format_exc()[-1600:]
    out=save('outside.actual.json',summary)
    print(json.dumps([out,summary['state'],list(summary['terminals']),summary.get('issue')]))
    return 0 if summary['state'].startswith('LOCAL_') else 2
if __name__=='__main__':raise SystemExit(main())
