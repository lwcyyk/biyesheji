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
ledger=checked(ROOT/"G2_V1350_PARTIAL_LEDGER_V1.json","20d873d67cfcd5c4c3ad309b3942236b58c3060aca1ec3b7fefd0da7f795f498")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1350'
assert prior['acceptance']['sha256']=='55ed3fb7d96d22b59b93590b5ccc52eb5201c9d155936a46284b31b6bf99141d'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

import ast,sys
assert __debug__
suite=a['r56_V1336_V1339_single_metadata_and_current_profile']
est=doc(suite['independent'])
staged=doc(suite['candidate'])
assert est['build']==suite['candidate'] and staged['catalogue']==suite['catalogue']
assert not staged['formal_loader_enabled'] and not staged['protected_publication_done'] and not staged['approved']
assert not suite['formal_R56_starts'] and not est['ordinary_remaining']
past=a['r56_V1310_to_V1312_ordinary_nested_job_and_same_W']
src=doc(past['inputs'])
oldrun=doc(past['actual'])
oldintent=doc(oldrun['intent'])
assert oldrun['ordinary_remaining']==0 and oldrun['held']==oldrun['released']==134
owner_template=read(oldintent['owner']).decode()
test_template=read(oldintent['script']).decode()
assert oldintent['owner']['sha256']=='9fa30aa9a6585e894c9e4ec80f104dae618f10bc9db67237645e22a9fc322015'
assert oldintent['script']['sha256']=='36216ae2afd7afec84faa1aa685eab06fc22cc5059e7c6a5f37118a31f01104e'
original_owner=read(src['owner']).decode()
kernel_source=src['kernel'];helper=src['helper']
read(kernel_source);read(helper)
initial_run=doc(oldrun['ready'])
oldfiles=initial_run['files']
files={Path(t['path']).name:t for t in staged['files']}
assert set(files)==set(oldfiles) and len(files)==22
for n,x in files.items():
    read(x)
    assert x['parent_sha256']==oldfiles[n]['sha256']
assert b'_QUALIFIED_LOADER_READY = False' in read(files['direct_loader.py'])
catalog=doc(suite['catalogue'])
assert not catalog['approved'] and not catalog['execution_authorized'] and not catalog['formal_dispatch_allowed']
profiles=catalog['local']
order=('ROOT','H','L','W')
assert [len(profiles[k]) for k in order]==[91,95,101,101] and profiles['L']==profiles['W']
rows={x['path']:x for group in profiles.values() for x in group}
held_map={x['path']:x for x in doc(doc(suite['actual'])['held_originals'])}
current=[]
def simple(x):
    return {k:x[k] for k in ('path','identity','bytes','sha256')}
for item in initial_run['physical'][:110]:
    p=Path(item['path'])
    if p.parent==Path(oldfiles['direct_loader.py']['path']).parent:
        new=files[p.name]
        replacement=rows.get(new['path'],held_map.get(new['path']))
        assert replacement and all(new[k]==replacement[k] for k in ('path','bytes','sha256'))
        current.append({**simple(replacement),'links':1})
    else:current.append({**simple(item),'links':item['links']})
assert len(current)==len(set(x['identity'] for x in current))==110
full={x['path']:x for x in current}
assert all(simple(full[x['path']])==simple(x) for v in profiles.values() for x in v)
initial=[]
for i in initial_run['initial']:
    r=Path(i['path'])
    target=files[r.name]['path'] if r.name in files else str(r)
    initial.append(simple(full[target]))
assert len(initial)==17 and all(x in v for v in profiles.values() for x in initial)
image=Path(src['python']);cwd=Path(src['cwd'])
assert cwd==ROOT.parent.parent/'auth-lifecycle' and cwd.is_dir() and full[str(image)]['sha256']=='50f885251e42eb8cd1fbf5d4fbcc01efdbe8b9f4d4379e16664d4d0f3d4a9869'
public={**src['public'],'candidate':files['targeted_validator.py']}
for x in public.values():read(x)
limits=src['limits'];job_settings=src['R5']
assert limits==dict(io=10000,faults=37,callbacks=66,trace=20480,milestones=1280,directories=22,payload=2097152,win32=1024,handles=16)
assert job_settings==dict(flags=0x308,active=4,per_process=134217728,aggregate=268435456,ws_min=204800,ws_max=67108864)
def localref(path):
    return ref(path,path.read_bytes())
def method(src,key):
    return next(n for n in ast.parse(src).body if getattr(n,'name',None)==key)

scope=checked(HERE/'SCOPE.md','cbabb4e88f2e9842d0c52082e5ffa43249a92f7c4f3d4fb697fd8e7990c724ca')
add="\norigin_checks=[]\ndef check_loaded(role,target,phase):\n    if role=='ROOT':return\n    method=target.module_origins if role=='H' else target.verify_loaded_origins\n    meter=target.IO_STATE if role=='H' else target.PRE_IO\n    origin=lambda:[(name,str(getattr(m,'__file__',None) or ''),str(getattr(m,'__cached__',None) or ''))\n        for name,m in tuple(sys.modules.items()) if m is not None]\n    old=origin()\n    n=meter['calls']\n    row=dict(phase=phase,entered_ns=time.perf_counter_ns(),calls_before=n,module_count=len(old),origins_digest=sha256(wire(old)).hexdigest())\n    origin_checks.append(row)\n    method({'files':origin_rows})\n    require(old==origin(),'ORIGIN_CHANGE')\n    count=meter['calls']-n\n    require(count==sum(1 for _,_,path in old if path),'CACHE_CALL_COUNT')\n    row.update(calls=count,calls_after=meter['calls'],returned_ns=time.perf_counter_ns(),\n        absolute=[path for _,path,_ in old if path and Path(path).is_absolute()] if phase in ('initial','provider','R52-MF-T01/BASE','prior_work') else None)\ndef start_local_origin(role,cfg,target,catalogue,local):\n    global origin_rows\n    if role=='ROOT':return\n    extra=[cfg['script'],cfg['files']['trusted_h.py' if role=='H' else 'targeted_validator.py']]\n    require(extra[1]['path']==target.__file__ and extra[0]['path']==str(Path(__file__).resolve()),'EXTRA_SCOPE')\n    for rec in extra:\n        require(all(local.rows[Path(rec['path'])][field]==rec[field] for field in ('bytes','sha256')),'LOCAL_ORIGINAL')\n    origin_rows=catalogue['rows']+extra\n    require(len(set(z['path'] for z in origin_rows))==len(origin_rows),'ORIGIN_UNIQUE')\n    check_loaded(role,target,'initial')\n"

def rep(txt,old,new):
    assert txt.count(old)==1,old
    return txt.replace(old,new,1)
code=rep(test_template,'G2_V1302_R56_T01_EXTENSION_METER_WORKTREE_V1','G2_V1337_R56_SINGLE_LSTAT_GUARDS_WORKTREE_V1')
code=rep(code,'def prepare_subject(role,',add+'\ndef prepare_subject(role,')
code=rep(code,'    shared.read_catalogue(role,',"""    start_local_origin(role,cfg,target,catalogue,local)
    shared.read_catalogue(role,""")
code=rep(code,'    return target,charge,shared',"""    if role=='H':check_loaded(role,target,'after_catalogue')
    return target,charge,shared""")
code=rep(code,"        budget.take('io',charge['io']);budget.take('win32',charge['win32'])\n        budget.deadline","        budget.take('io',target.PRE_IO['calls']);budget.take('win32',charge['win32'])\n        budget.deadline")
code=rep(code,"        stage='budget'", """        stage='budget'""")
code=rep(code,"        calls=local.reserved['native_calls']", """        stage='origins'
        if role in ('H','L'):check_loaded(role,target,'provider')
        if role=='W':check_loaded(role,target,'prior_work')
        calls=local.reserved['native_calls']""")
code=rep(code,'                if finder is not None:\n                    require(set(consumed)',"""                check_loaded('W',target,variant)
                if finder is not None:
                    require(set(consumed)""")
code=rep(code,"        stage='terminal_guard'","""        stage='terminal_guard'
        require(len(origin_checks)==dict(ROOT=0,H=3,L=2,W=22)[role],'CALLS')""")
code=rep(code,"    report=seal('observations/'","""    result.update(origins=origin_checks,cache_count=sum(x.get('calls',0) for x in origin_checks))
    report=seal('observations/'""")
code=code.replace('--nested-once','--catalogue-once')
for name in ('Local','stamp','wire','drain','launch','role_launch','census','restrict'):
    assert ast.dump(method(code,name))==ast.dump(method(test_template,name))
assert ast.dump(method(code,'workload')).count("id='check_loaded'")==1
compile(code,'exercise.py','exec')
script=ref(HERE/'exercise.py',code.encode())
fixed=dict(schema='v1353-unapproved-diagnostic/1',anchor=ledger,scope=scope,source=localref(Path(__file__)),build=suite['candidate'],
    catalogue=suite['catalogue'],ordinary_remaining_at_freeze=1,automatic_retries=0,script=script,helper=helper,kernel=kernel_source,
    template=oldrun['intent'],interpreter=full[str(image)],cwd=str(cwd),originals=current,initial=initial,public=public,limits=limits,
    R5=job_settings,roles=order,approved=False,execution_authorized=False,formal_role_starts=0,formal_dispatch_allowed=False)
inputs=ref(HERE/'inputs.json',encode(fixed))
preamble=Path(__file__).read_text('utf8').split('\nadd=')[0]
common=preamble+f"""
inputs=checked(HERE/'inputs.json','{inputs["sha256"]}')
spec=doc(inputs)
read(spec['source'])
script=spec['script']
assert spec['anchor']==ledger and spec['scope']==scope and spec['build']==suite['candidate'] and spec['catalogue']==suite['catalogue']
assert spec['initial']==initial and spec['originals']==current and spec['R5']==job_settings and spec['limits']==limits
assert spec['public']==public and not spec['formal_dispatch_allowed'] and not spec['approved'] and spec['ordinary_remaining_at_freeze']==1
assert spec['script']['path']==str(HERE/'exercise.py') and spec['template']==oldrun['intent']
code=read(script).decode()
"""
runner=common+'\n'+owner_template[owner_template.index('import ctypes,types,sys,subprocess,time,msvcrt,_winapi'):]
runner=rep(runner,"kernel_source,*public.values()","kernel_source,suite['catalogue'],spec['source'],*public.values()")
runner=rep(runner,'--one-nested-accounting-control','--one-v1337-catalogue')
runner=rep(runner,'g2-v1311-held-tree-ordinary-component','g2-v1353-current-catalogue-and-cache')
compile(runner,'owner.py','exec')
assert 'def check_loaded' not in runner
assert all(ast.dump(method(runner,k))==ast.dump(method(owner_template,k)) for k in ('make_job','sample','exercise','run_tree'))
create(Path(script['path']),code.encode())
create(HERE/'inputs.json',encode(fixed))
create(HERE/'owner.py',runner.encode())
print(localref(HERE/'owner.py'),script,inputs)
