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
ledger=checked(ROOT/"G2_V1300_PARTIAL_LEDGER_V1.json","6c0ba374fe1174a261ff2ae045ca181817f3a0ebaa5dbb19421538c329623235")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1300'
assert prior['acceptance']['sha256']=='b68a4bf63b3dd2684b1b33f9687ac6727750c951f9cdf308293dd0334551457d'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

import ast
if not __debug__:raise RuntimeError('assertions required')
scope=checked(ROOT/'G2_V1301_R56_T01_EXTENSION_READ_ATTRIBUTION_V1'/'SCOPE.md','aa354e3bc8a4873297134876c1d3d8664b521fee144b19b219412a3d32ee713f')
guard=a['r56_V1276_to_V1280_terminal_mapping_and_W']
evidence=guard['independent']
assert evidence['sha256']=='1788b9c6a81da231971b70c9a6e1aa00a0e8a5f8c1feac772ccc1dab09c3ccaa'
v=doc(evidence)
orig=doc(guard['actual'])
intent=doc(orig['intent'])
cfg=doc(orig['ready'])
assert v['owner']==guard['actual'] and v['build']==guard['candidate']==intent['build']
stage=doc(v['build'])
assert not stage['formal_loader_enabled'] and stage['formal_R56_starts']==v['formal_R56_starts']==0
files={Path(x['path']).name:x for x in stage['files']}
assert len(files)==22 and len(v['artifacts'])==77 and len(v['documents'])==37
for x in [*files.values(),*v['artifacts'],*v['documents'],intent['owner'],intent['component']]:read(x)
def const(src,key):
    return ast.literal_eval(next(n.value for n in ast.parse(src).body if isinstance(n,ast.Assign) and getattr(n.targets[0],'id',None)==key))
def func(src,key):
    return next(n for n in ast.parse(src).body if getattr(n,'name',None)==key)
target='targeted_validator.py'
loader='direct_loader.py'
old=read(files[target]).decode()
assert not const(read(files[loader]),'_QUALIFIED_LOADER_READY')
assert files[target]['sha256']=='5c6feb2dbd424dfdfd81d7e7623a9dfdbe52001326524eea588a4267d6263e4f'
t01=const(old,'T01_FIXED_SOURCES')
check_name='verify_t01_extension_images'
def seal(name,obj):
    output=HERE/name
    raw=encode(obj)
    if output.exists():assert output.read_bytes()==raw
    else:create(output,raw)
    print(json.dumps(ref(output,raw)))

facts_ref=checked(ROOT/'G2_V1301_R56_T01_EXTENSION_READ_ATTRIBUTION_V1'/'same_w.json','b2db163550a71ee00c1bb65b3fcc2db4252c46f95a47bb6d62cb7cfc8a3369d3')
facts=doc(facts_ref)
assert facts['anchor']==ledger and facts['scope']==scope and facts['original']==evidence
assert facts['missing_request']==43204 and facts['gap_to_recorded_increment']==0
assert facts['components']==dict(driver=61799,four_sources=87391,artifact_readbacks=57304)
assert facts['corrected_comparison']['gap_plus_110']==63202
read(facts['verifier'])
def once(src,find,replace):
    assert src.count(find)==1,find
    return src.replace(find,replace)

work_ref=checked(ROOT/'G2_V1302_R56_T01_EXTENSION_METER_WORKTREE_V1'/'candidate.json','3760ea422395c10cff08ce9baffcc17da0c420938cd24e197ea734ced9a2b96e')
work=doc(work_ref)
assert work['anchor']==ledger and work['scope']==scope and work['issue']==facts_ref
assert not work['formal_loader_enabled'] and not work['protected_publication_done']
read(work['builder']);read(work['patch'])
current={Path(r['path']).name:r for r in work['files']}
assert len(current)==22 and set(current)==set(files)
for name,r in current.items():
    assert r['parent_sha256']==files[name]['sha256']
    read(r)
new=read(current[target]).decode()
assert const(new,'T01_FIXED_SOURCES')==t01
assert not const(read(current[loader]),'_QUALIFIED_LOADER_READY')
assert const(read(current['trusted_h.py']),'VALIDATOR_SHA')==digest(new.encode())
for leaf,n,h in const(read(current[loader]),'_SPECS').values():assert len(read(current[leaf]))==n and current[leaf]['sha256']==h

off_ref=checked(ROOT/'G2_V1303_R56_T01_METADATA_BOUNDARIES_V1'/'offline.json','e47a8936b679e35283dd2785d1e843aecca19909c9cd0ad7a756dc7094ee1dcb')
off=doc(off_ref)
assert off['candidate']==work_ref and off['anchor']==ledger and len(off['samples'])==511
assert len(off['first_failure_and_room_checks'])==28 and len(off['retained_guards'])==7
read(off['verifier'])
helper=doc(intent['prior_inputs'])['helper']
assert helper['sha256']=='a7ad16614a70e755f96764a739521210d8cdb6fb7ed5695ca34acabe3316f92c'
assert intent['owner']['sha256']=='e0feed5c58d7abce2d7689d5e2c5c604282f83e2dd8b17eb4ee2e2bf750f4beb'
assert intent['component']['sha256']=='19bba286393305bb61297de17a5a7e4e73b77ee7f501cbbbf0392abf5d83da0d'
assert cfg['files']==files
image=Path(cfg['python'])
assert image==Path(r'D:\G2-CC02-FormalHostCode-V1\G2_R56_PY312_V2\python.exe')
cwd=ROOT.parent.parent/'auth-lifecycle'
assert cwd.is_dir()
def claims():
    found={}
    for x in cfg['physical'][:110]:
        p=Path(x['path'])
        if p.parent==Path(files[loader]['path']).parent:
            assert files[p.name]['sha256']==x['sha256']
            x=current[p.name]
            p=Path(x['path'])
        assert p not in found
        found[p]=x
    assert len(found)==110 and all(Path(row['path']) in found for row in current.values())
    assert found[image]['sha256']=='50f885251e42eb8cd1fbf5d4fbcc01efdbe8b9f4d4379e16664d4d0f3d4a9869'
    return found
scope4=checked(ROOT/'G2_V1304_R56_T01_SINGLE_COMPONENT_OBSERVATION_V1'/'SCOPE.md','09e3fa234c8d745fa031346993b2bf9c15ce1dd439fa95e860cd6a09e46f2512')
script=checked(ROOT/'G2_V1304_R56_T01_SINGLE_COMPONENT_OBSERVATION_V1'/'exercise.py','58b83e38c330ce8b9d931c4f94f3aab93c3126df2315b68a848d5b313d99a8f2')
i0=guard["actual"]
from contextlib import ExitStack
import ctypes,sys,types,subprocess,time
from ctypes import wintypes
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
    assert sys.argv[1:]==['--one-extension-observation'] and not live.exists()
    assert not ctypes.windll.shell32.IsUserAnAdmin()
    items=claims()
    owner=ref(Path(__file__),Path(__file__).read_bytes())
    for extra in (script,scope4,helper,work_ref,off_ref,owner):
        p=Path(extra['path'])
        assert p not in items
        items[p]=extra
    assert len(items)==116
    live.mkdir()
    t=time.perf_counter_ns()
    deadline=t+90_000_000_000
    self_stamp=stamp(type('Owner',(),{'_handle':-1,'pid':os.getpid()})())
    holder={k:self_stamp[k] for k in ('pid','created')}
    purpose=save('intent.json',dict(scope=scope4,owner=owner,controls=off_ref,script=script,holder=holder,
          anchor=ledger,build=work_ref,helper=helper,previous=i0,begin=t,deadline=deadline,quota=1,automatic_retries=0))
    result=dict(schema='g2-v1304-T01-read-window/1',anchor=ledger,intent=purpose,state='UNKNOWN_NO_RETRY',
        formal_R56_starts=0,formal_native_starts=0,formal_native_remaining=1,ordinary_remaining=0,
        automatic_retries=0,protected_writes=0,formal_dispatch_allowed=False)
    stack=Handles()
    held=[]
    try:
        try:
            with stack:
                for p,item in items.items():guard(stack,held,p,item)
                originals=[obj for _,_,obj in held]
                assert len(set(x['identity'] for x in originals))==len(originals)
                ready=save('ready.json',dict(intent=purpose,originals=originals,at=time.perf_counter_ns()))
                result['ready']=ready
                recheck(held)
                assert time.perf_counter_ns()<deadline
                with subprocess.Popen([str(image),'-I','-S','-B','-X','utf8',script['path'],'--local-meter-only'],
                     cwd=str(cwd),env={'SystemRoot':r'C:\Windows','WINDIR':r'C:\Windows'},
                     stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,close_fds=True) as child:
                    born=stamp(child)
                    launch=dict(holder=holder,child={k:born[k] for k in ('pid','created')},intent=purpose,
                           loader=current[loader],source=current[target],deadline=deadline,image=str(image),limits=cfg['limits'])
                    ticket=save('birth.json',dict(original=born,request=launch,ready=ready,at=time.perf_counter_ns()))
                    result['birth']=ticket
                    late=False
                    try:out,err=child.communicate(encode(launch),timeout=max(.1,min(32,(deadline-time.perf_counter_ns())/1e9)))
                    except subprocess.TimeoutExpired:
                        late=True
                        result['timeout']=save('timeout.json',dict(birth=ticket,state='UNKNOWN_NO_RETRY'))
                        out,err=child.communicate()
                    end=stamp(child)
                    rc=child.returncode
                    stdout_end=child.stdout.closed
                    stderr_end=child.stderr.closed
                child._handle.Close()
                sout=save('stdout.raw',out)
                serr=save('stderr.raw',err)
                final=save('terminal.json',dict(birth=ticket,original=end,stdout=sout,stderr=serr,
                    stdout_ended=stdout_end,stderr_ended=stderr_end,exit=rc,late=late,
                    after=time.perf_counter_ns(),original_close_returned=True))
                result['terminal']=final
                recheck(held)
                result['last_identity_ns']=time.perf_counter_ns()
                assert born['pid']==end['pid'] and born['created']==end['created'] and int(end['exited'])>int(born['created']) and born['exited']=='0'
                assert not late and stdout_end and stderr_end and rc==0 and not err
                finding=json.loads(out)
                assert finding['state']=='ORDINARY_T01_METADATA_CHARGED' and finding['child']==launch['child']
                assert finding['intent']==purpose and finding['method']==current[target]
                assert finding['after']['read_bytes']-finding['before']['read_bytes']==finding['proof']['metadata_request_bytes']
        finally:
            result.update(held=len(held),close_returns=len(stack.closed),end=time.perf_counter_ns())
        assert len(stack.closed)==len(held)==len(items) and result['end']<deadline
        result['state']='ORDINARY_T01_METADATA_AND_ORIGINAL_CONFIRMED'
    except BaseException:
        import traceback
        result['issue']=traceback.format_exc()[-1800:]
    entry=save('outside.actual.json',result)
    print(json.dumps([entry,result['state'],result.get('issue')]))
    return 2 if 'issue' in result else 0
if __name__=='__main__':raise SystemExit(main())
