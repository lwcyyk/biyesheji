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
ledger=checked(ROOT/"G2_V1335_PARTIAL_LEDGER_V1.json","b35fc557793355592644ef2f2b1a2831ecf3c00a06b768df121ce98411c5c964")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1335'
assert prior['acceptance']['sha256']=='9b38d4ff26a036e487cbe2439b17c46963da4625ce128d0f67c8ab1aab19b0eb'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

if not __debug__:raise RuntimeError('assertions required')
import ast,hashlib,stat
from collections import Counter
from types import SimpleNamespace as NS
scope=checked(ROOT/'G2_V1336_R56_PATH_METADATA_COUNTEREXAMPLE_V1'/'SCOPE.md','bbd508ae1abcd41c1e7d61ebff2b34c322c65538e17b80bcd4a05de8288fb61d')
inventory=a['r56_V1328_V1329_current_origin_inventory']
case=doc(inventory['independent'])
assert inventory['independent']['sha256']=='c6052bf8118c33145ed2c31583a33852826900864e8d903bf4b1a352aca546a2'
for t in case['inventory']:read(t)
read(case['verifier'])
assert case['selected_conditional_calls']==11042 and case['selected_conditional_gap']==1042
profile=doc(inventory['proposed'])
assert not profile['approved'] and not profile['formal_dispatch_allowed'] and profile['local']['L']==profile['local']['W']
assert profile['base']==a['r56_V1310_to_V1312_ordinary_nested_job_and_same_W']['inputs']
window=doc(profile['base']);driver=window['public']['Driver']
old=doc(profile['build']);objects={Path(x['path']).name:x for x in old['files']}
assert len(objects)==22 and not old['protected_publication_done'] and not old['formal_loader_enabled']
for x in objects.values():read(x)
H='trusted_h.py';V='targeted_validator.py';L='direct_loader.py';R='root_provider.py'
def take(src,k):
    return next(n for n in ast.parse(src).body if getattr(n,'name',None)==k)
def literal(src,k):
    return ast.literal_eval(next(n.value for n in ast.parse(src).body if isinstance(n,ast.Assign) and getattr(n.targets[0],'id',None)==k))
assert not literal(read(objects[L]),'_QUALIFIED_LOADER_READY')
assert literal(read(objects[H]),'DRIVER_SHA')==literal(read(objects[V]),'DRIVER_SHA')==driver['sha256']
assert len(Path(driver['path']).parts)==5 and driver['bytes']==59734
def instrument(raw,role):
    h=role=='H'
    keys=('AdmissionError','require','io_call')+(('safe_path','bounded_read','pinned') if h else ('checked_path','read_bytes','read_pin'))
    env=dict(Path=Path,stat=stat,os=os,hashlib=hashlib,ACTIVE_BUDGET=None)
    code=[x for x in ast.parse(raw).body if (isinstance(x,ast.Assign) and x.lineno<24) or getattr(x,'name',None) in keys]
    assert {x.name for x in code if hasattr(x,'name')}==set(keys)
    exec(compile(ast.Module(code,type_ignores=[]),'<read-only-methods>','exec',dont_inherit=True),env)
    counter={'calls':0,'read_bytes':0,'budget':None}
    env['IO_STATE' if h else 'PRE_IO']=counter
    original=env['io_call']
    calls=[]
    def meter(name,fn,*args,**kw):
        observed=getattr(fn,'__self__',None)
        obj=observed if isinstance(observed,Path) else None
        row=dict(site=name,object=str(obj) if obj is not None else None,ok=False)
        calls.append(row)
        try:
            x=original(name,fn,*args,**kw)
            row['ok']=True
            if name=='read':row.update(n=args[0],returned=len(x))
            if name=='lstat':row.update(regular=stat.S_ISREG(x.st_mode),directory=stat.S_ISDIR(x.st_mode),links=x.st_nlink)
            return x
        except BaseException as exc:
            row['failure']=type(exc).__name__;raise
    env['io_call']=meter
    return NS(context=env,counter=counter,calls=calls,check=env[keys[3]],read=env[keys[5]])

results={}
path=Path(driver['path'])
parents=[str(p) for p in reversed((path,*path.parents))]
before=path.stat()
for role,name in [('H',H),('W',V)]:
    x=instrument(read(objects[name]),role)
    assert x.context['DRIVER']==str(path)
    body=x.read(driver)
    assert len(body)==driver['bytes'] and digest(body)==driver['sha256']
    assert x.counter==dict(calls=15,read_bytes=59735,budget=None) and len(x.calls)==15
    assert [row['site'] for row in x.calls]==['exists','lstat']*5+['stat','read.open','read','read.close','stat']
    assert all(row['ok'] for row in x.calls)
    assert [r['object'] for r in x.calls if r['site']=='exists']==parents==[r['object'] for r in x.calls if r['site']=='lstat']
    results[role]=dict(source=objects[name],calls=x.calls,reads=x.counter['read_bytes'])
after=path.stat()
assert all(getattr(before,k)==getattr(after,k) for k in ('st_dev','st_ino','st_size','st_nlink','st_mtime_ns')) and after.st_nlink==1
file_id=f'{before.st_dev:016x}'+before.st_ino.to_bytes(16,'little').hex()
nested=doc(case['nested'])
assert file_id==nested['driver_file_id']
def seal(name,obj):
    output=HERE/name
    raw=encode(obj)
    if output.exists():assert output.read_bytes()==raw
    else:create(output,raw)
    print(json.dumps(ref(output,raw)))

assert not (HERE/'counterexample.json').exists()
record=dict(schema='g2-v1336-five-component-path-baseline/1',anchor=ledger,scope=scope,
    verifier=ref(Path(__file__),Path(__file__).read_bytes()),current_profile=inventory['independent'],
    measurements=results,driver=driver,identity=file_id,components=parents,
    prior_conditional_calls=case['selected_conditional_calls'],predicted_saved_during_read=5,unchanged_body_charge=59735,
    state='EXISTENCE_AND_UNFOLLOWED_METADATA_PAIRS_REPRODUCED',ordinary_remaining=0,
    role_starts=0,protected_writes=0,formal_R56_starts=0,formal_native_starts=0,formal_native_remaining=1,
    formal_dispatch_allowed=False,automatic_retries=0)
seal('counterexample.json',record)
