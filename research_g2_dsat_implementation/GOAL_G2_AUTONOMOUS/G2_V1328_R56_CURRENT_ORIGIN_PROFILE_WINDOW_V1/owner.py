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
ledger=checked(ROOT/"G2_V1327_PARTIAL_LEDGER_V1.json","e2252b412c614d003a679cc098b876787e6433b88ad0b7d6f9330f9c9080ac96")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1327'
assert prior['acceptance']['sha256']=='d31d47ad835a4f49d2141f886b6c7d7cb8ca353f26cd0a486dab07d00a1d7ab4'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

if not __debug__:raise RuntimeError('assertions required')
import ast
def method(src,k):
    return next(t for t in ast.parse(src).body if getattr(t,'name',None)==k)
def literal(src,k):
    return ast.literal_eval(next(t.value for t in ast.parse(src).body if isinstance(t,ast.Assign) and getattr(t.targets[0],'id',None)==k))
control_scope=checked(ROOT/'G2_V1328_R56_CURRENT_ORIGIN_PROFILE_WINDOW_V1'/'SCOPE.md','b65401f8b496f445a4005935d9f07da5111c0f548c49cc683e309d93e7822cdc')
prefix=a['r56_V1310_to_V1312_ordinary_nested_job_and_same_W']
assert prefix['independent']['sha256']=='4b550a65cbf39b998526cbf72a29b564c36b7629a3a4677eaf326e13d8173055'
proof=doc(prefix['independent'])
spec=doc(prefix['inputs'])
actual=doc(prefix['actual'])
assert proof['actual']==prefix['actual'] and proof['inputs']==prefix['inputs'] and proof['ordinary_remaining']==0
assert proof['counts']['variants']==20 and proof['counts']['matched_events']==1121 and actual['released']==actual['held']==134
assert not spec['approved'] and not spec['formal_dispatch_allowed'] and spec['build']==prefix['source']
stage=doc(spec['build'])
assert len(stage['files'])==22 and not stage['formal_loader_enabled'] and not stage['protected_publication_done']
current={Path(r['path']).name:r for r in stage['files']}
for x in current.values():read(x)
data=doc(actual['ready'])
phys=data['physical'][:110]
records={r['path']:{k:r[k] for k in ('path','bytes','sha256','identity')} for r in phys}
assert len(records)==len(phys)==110 and len({x['identity'] for x in phys})==110
def detail(name):return records[current[name]['path']]
loader='direct_loader.py';provider='root_provider.py';worker='targeted_validator.py';host='trusted_h.py'
names={'H':host,'L':worker,'W':worker}
profiles=spec['roles']
assert literal(read(current[loader]),'_QUALIFIED_LOADER_READY') is False
assert [len(profiles[k]) for k in names]==[93,99,99] and profiles['L']==profiles['W']
assert all([item==records[item['path']] for r in profiles.values() for item in r])
for row,subject in names.items():
    assert all(detail(f) not in profiles[row] for f in (subject,loader,provider))
for k,marker in [(provider,'DIRECT_LOADER, "--r56-role", "H"'),(host,'DIRECT_LOADER, "--r56-role", "L"'),(worker,'DIRECT_LOADER, "--r56-role", "W"')]:
    assert marker in read(current[k]).decode()
helper=spec['helper']
parent=spec['owner']
assert helper['sha256']=='a7ad16614a70e755f96764a739521210d8cdb6fb7ed5695ca34acabe3316f92c'
assert parent['sha256']=='e0feed5c58d7abce2d7689d5e2c5c604282f83e2dd8b17eb4ee2e2bf750f4beb'
read(helper);read(parent)
image=Path(spec['python']);cwd=Path(spec['cwd'])
assert image.is_absolute() and cwd.is_dir() and records[str(image)]['sha256']=='50f885251e42eb8cd1fbf5d4fbcc01efdbe8b9f4d4379e16664d4d0f3d4a9869'
def line(profile,role):
    # Local copies carry the actual target, separate from the formal SELF exception.
    baseline=profiles[role]+[detail(names[role])]
    if profile=='stage_only':return baseline
    if profile=='one_loader':return baseline+[detail(loader)]
    if profile=='joint':return baseline+[detail(loader),detail(provider)]
    raise AssertionError(profile)

script=checked(ROOT/'G2_V1328_R56_CURRENT_ORIGIN_PROFILE_WINDOW_V1'/'origins.py','cb88809051ffb9ab0925b54b92b17e58aae7361b0606f496521e08fac77f984f')
observations={k:{m:line(m,k) for m in ('stage_only','one_loader','joint')} for k in names}
assert observations['L']['joint']==observations['W']['joint']
sheet=dict(candidates=observations,loader=current[loader],provider=current[provider],targets={k:current[y] for k,y in names.items()},
    formal_dispatch_allowed=False,python=str(image),cwd=str(cwd))

import ctypes,types,sys,time,subprocess
from ctypes import wintypes
from contextlib import ExitStack
mod=types.ModuleType('_r56_held_origins')
mod.__file__=helper['path']
exec(compile(read(helper),mod.__file__,'exec',dont_inherit=True),mod.__dict__)
exec(compile(ast.Module([method(read(parent),k) for k in ('Handles','stamp','guard','recheck')],type_ignores=[]),'<prior-ordinary-originals>','exec'),globals())
api=ctypes.WinDLL('kernel32.dll',use_last_error=True)
api.GetProcessTimes.argtypes=[wintypes.HANDLE]+[ctypes.POINTER(ctypes.c_ulonglong)]*4
api.GetProcessTimes.restype=wintypes.BOOL
api.GetProcessId.argtypes=[wintypes.HANDLE];api.GetProcessId.restype=wintypes.DWORD
bootstrap="""import sys
from pathlib import Path
from _sha2 import sha256
p=Path(sys.argv[1])
with p.open('rb',buffering=0) as f:code=f.read(int(sys.argv[2])+1)
assert len(code)==int(sys.argv[2]) and sha256(code).hexdigest()==sys.argv[3]
exec(compile(code,str(p),'exec',dont_inherit=True),{'__name__':'_origin_observation'})
"""
compile(bootstrap,'-c','exec')
live=HERE/'actual'
def keep(name,value):
    raw=value if isinstance(value,bytes) else encode(value)
    file=live/name
    create(file,raw)
    return ref(file,raw)
def one(role,owner,config,until):
    assert time.perf_counter_ns()<until
    args=[str(image),'-I','-S','-B','-X','utf8','-c',bootstrap,script['path'],str(script['bytes']),script['sha256']]
    with subprocess.Popen(args,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,close_fds=True,
                          cwd=str(cwd),env={'SystemRoot':r'C:\Windows','WINDIR':r'C:\Windows'},creationflags=8) as proc:
        b=stamp(proc)
        args=dict(parent=owner,child={k:b[k] for k in ('pid','created')},role=role,references=config,deadline=until)
        birth=keep(role+'.birth.json',dict(original=b,request=args,at=time.perf_counter_ns()))
        late=False
        try:
            out,err=proc.communicate(encode(args),timeout=min(20,max(.1,(until-time.perf_counter_ns())/1e9)))
        except subprocess.TimeoutExpired:
            late=True;keep(role+'.cutoff.json',dict(birth=birth,state='UNKNOWN_NO_RETRY'))
            out,err=proc.communicate()
        t=stamp(proc)
        rc=proc.returncode
        drained=proc.stderr.closed and proc.stdout.closed
    proc._handle.Close()
    receipt=keep(role+'.terminal.json',dict(birth=birth,original=t,exit=rc,closed=True,streams_ended=drained,late=late,
        stdout=keep(role+'.stdout.raw',out),stderr=keep(role+'.stderr.raw',err),at=time.perf_counter_ns()))
    assert b['exited']=='0' and int(t['exited'])>=int(t['created']) and b['pid']==t['pid'] and b['created']==t['created']
    assert not late and drained and len(out)<=262144 and len(err)<=262144
    assert rc==0 and not err,err[-320:]
    inner=json.loads(out)
    assert inner['child']==args['child'] and inner['references']==config and inner['role_main']==0
    return receipt
def main():
    assert sys.argv[1:]==['--one-origin-window'] and not live.exists() and not ctypes.windll.shell32.IsUserAnAdmin()
    caller=ref(Path(__file__),Path(__file__).read_bytes())
    start=time.perf_counter_ns()
    end=start+90_000_000_000
    stamp0=stamp(types.SimpleNamespace(_handle=-1,pid=os.getpid()))
    owner={k:stamp0[k] for k in ('pid','created')}
    live.mkdir()
    purpose=keep('intent.json',dict(anchor=ledger,scope=control_scope,owner=caller,holder=owner,component=script,
        helper=helper,control=parent,sources=prefix['source'],nested=prefix['independent'],bootstrap_sha256=digest(bootstrap.encode()),
        ordinary_order=list(names),quota_each=1,formal_native_starts=0,formal_R56_starts=0,automatic_retries=0,begin=start,end=end))
    run=dict(anchor=ledger,schema='g2-v1328-ordinary-module-inventory/1',intent=purpose,state='UNKNOWN_NO_RETRY',
        terminals={},ordinary_remaining=0,formal_native_starts=0,formal_native_remaining=1,formal_R56_starts=0,
        formal_dispatch_allowed=False,protected_writes=0,automatic_retries=0)
    stack=Handles();held=[]
    try:
        try:
            references=keep('references.json',sheet)
            run['references']=references
            with stack:
                for item in [*phys,script,caller,helper,control_scope,references]:
                    guard(stack,held,Path(item['path']),item)
                assert len(held)==len({x['identity'] for _,_,x in held})==115
                run['held']=keep('originals.json',[x for _,_,x in held])
                recheck(held)
                run['ready_at']=time.perf_counter_ns()
                for k in names:run['terminals'][k]=one(k,owner,references,end)
                recheck(held)
                run['last_identity_at']=time.perf_counter_ns()
        finally:
            run.update(held_count=len(held),released=len(stack.closed),closed_ns=time.perf_counter_ns())
        assert len(stack.closed)==115 and run['closed_ns']<end
        run['state']='ORDINARY_ORIGIN_RESULTS_CAPTURED'
    except BaseException:
        import traceback
        run['issue']=traceback.format_exc()[-1400:]
    result=keep('outside.actual.json',run)
    print(json.dumps([result,run['state'],run.get('issue')]))
    return 2 if run.get('issue') else 0
if __name__=='__main__':raise SystemExit(main())
