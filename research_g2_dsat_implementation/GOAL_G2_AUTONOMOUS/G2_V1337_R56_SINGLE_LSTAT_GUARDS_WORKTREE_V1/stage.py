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

base_ref=checked(ROOT/'G2_V1336_R56_PATH_METADATA_COUNTEREXAMPLE_V1'/'counterexample.json','f03391503b4571bff3c6cb9e46d3dc3d7c62f156effc4ea6830b4a2b0831639b')
baseline=doc(base_ref)
assert baseline['anchor']==ledger and baseline['scope']==scope and baseline['driver']==driver
assert baseline['current_profile']==inventory['independent'] and baseline['state']=='EXISTENCE_AND_UNFOLLOWED_METADATA_PAIRS_REPRODUCED'
for sample in baseline['measurements'].values():
    assert len(sample['calls'])==15 and sample['reads']==59735
    assert [r['site'] for r in sample['calls'][:10]]==['exists','lstat']*5
read(baseline['verifier'])

import difflib
def one(text,old,new):
    assert text.count(old)==1,old
    return text.replace(old,new,1)
raws={name:read(item) for name,item in objects.items()}
text={key:v.decode('utf8') for key,v in raws.items() if key.endswith('.py')}
revised={H:'safe_path',V:'checked_path'}
for key in (H,V,L,R):
    text[key]=one(text[key],'G2_R56_DIRECT_SOURCE_V1302','G2_R56_DIRECT_SOURCE_V1337')
for key,fn in revised.items():
    msg='MISSING_PATH' if key==H else 'PATH_PARENT_MISSING'
    original='''        if not io_call("exists", item.exists):
            require(not exists and item in (path, path.parent), "'''+msg+'''")
            continue
        info = io_call("lstat", item.lstat)'''
    adjusted='''        try: info = io_call("lstat", item.lstat)
        except FileNotFoundError:
            require(not exists and item in (path, path.parent), "'''+msg+'''")
            continue'''
    text[key]=one(text[key],original,adjusted)
    restored=one(text[key],adjusted,original).replace('G2_R56_DIRECT_SOURCE_V1337','G2_R56_DIRECT_SOURCE_V1302')
    assert restored.encode()==raws[key]
    assert len(raws[key].splitlines())==len(text[key].splitlines())
    assert 'info.st_mode' in text[key] and 'io_call("lstat", anchor.lstat)' in text[key]
    assert text[key].count('io_call("cache.exists", Path(cached).exists)')==1
    assert 'if not io_call("exists", item.exists)' not in text[key]
text[H]=one(text[H],objects[V]['sha256'],digest(text[V].encode()))
previous_specs=literal(raws[L],'_SPECS')
new=raws.copy()
new.update({key:t.encode() for key,t in text.items()})
updated_specs={name:(leaf,len(new[leaf]),digest(new[leaf])) for name,(leaf,n,h) in previous_specs.items()}
assert len(updated_specs)==21 and {x[0] for x in updated_specs.values()}==set(raws)-{L}
new[L]=one(text[L],repr(previous_specs),repr(updated_specs)).encode()
assert not literal(new[L],'_QUALIFIED_LOADER_READY') and literal(new[L],'_SPECS')==updated_specs
assert literal(new[H],'VALIDATOR_SHA')==digest(new[V])
assert len(raws[V].splitlines())==len(new[V].splitlines())
for key in ('T01_FIXED_SOURCES','CASE_VARIANTS','DRIVER_SHA','SUBJECT_CAPS','SUITE_CAPS','R52_LOCK_SHA'):
    assert literal(new[V],key)==literal(raws[V],key)
for k,content in new.items():
    if k.endswith('.py'):
        compile(content,k,'exec',dont_inherit=True)
        def definitions(blob):
            return {n.name:ast.dump(n) for n in ast.parse(blob).body if isinstance(n,(ast.ClassDef,ast.FunctionDef))}
        lhs,rhs=definitions(raws[k]),definitions(content)
        assert lhs.keys()==rhs.keys() and {x for x in lhs if lhs[x]!=rhs[x]}==({revised[k]} if k in revised else set())
changed={k:len(new[k])-len(raws[k]) for k in new if raws[k]!=new[k]}
assert set(changed)=={H,V,L,R}
future=Path(literal(new[L],'_ROOT'))
assert future==Path(objects[L]['future_path']).parent.with_name('G2_R56_DIRECT_SOURCE_V1337') and not future.exists()
widths={role:old['candidate_loader_requests'][role]+changed[L]+changed[updated_specs[n][0]]
        for role,n in literal(new[L],'_ROLE_SOURCE').items()}
diff=''.join(''.join(difflib.unified_diff(raws[k].decode().splitlines(True),new[k].decode().splitlines(True),'V1302/'+k,'V1337/'+k,n=1))
       for k in sorted(changed))
def seal(name,obj):
    output=HERE/name
    raw=encode(obj)
    if output.exists():assert output.read_bytes()==raw
    else:create(output,raw)
    print(json.dumps(ref(output,raw)))

def material(path,data):
    create(path,data)
    return ref(path,data)
dest=HERE/'STAGED'
assert not dest.exists() and len(HERE.name)==len(Path(objects[L]['path']).parent.parent.name)
dest.mkdir()
staged={k:dict(**material(dest/k,t),future_path=str(future/k),parent_sha256=objects[k]['sha256']) for k,t in sorted(new.items())}
assert len(staged)==22
def relocate(item,project):
    path=Path(item['path'])
    if path.parent!=Path(objects[L]['path']).parent:return item
    assert item['sha256']==objects[path.name]['sha256']
    row=staged[path.name]
    st=Path(row['path']).stat()
    assert st.st_nlink==1 and read(row)==new[path.name]
    local_id=f'{st.st_dev:016x}'+st.st_ino.to_bytes(16,'little').hex()
    assert local_id!=item['identity']
    return dict(path=row['future_path'] if project else row['path'],sha256=row['sha256'],bytes=row['bytes'],
                identity=None if project else local_id)
base_rows={'ROOT':window['roles']['ROOT'],**profile['local']}
local={k:[relocate(x,False) for x in rows] for k,rows in base_rows.items()}
proposed={k:[relocate(x,True) for x in rows] for k,rows in base_rows.items()}
assert [len(local[k]) for k in ('ROOT','H','L','W')]==[91,95,101,101]
for role,rows in local.items():
    assert len({r['identity'] for r in rows})==len(rows)
    if role!='ROOT':
        for name in (R,L):assert sum(x['path']==staged[name]['path'] for x in rows)==1
assert local['L']==local['W'] and proposed['L']==proposed['W']
assert all(x['identity'] is None for rows in proposed.values() for x in rows if Path(x['path']).parent==future)
doc0=material(HERE/'catalogue.unapproved.json',encode(dict(schema='g2-v1337-current-projected-role-files/1',
   local=local,proposed=proposed,source=inventory['proposed'],approved=False,formal_dispatch_allowed=False,execution_authorized=False)))
result=dict(schema='g2-v1337-staged-current-origin-reader/1',anchor=ledger,scope=scope,prior=profile['build'],
    source_baseline=base_ref,comparison=inventory['independent'],builder=ref(Path(__file__),Path(__file__).read_bytes()),
    state='LOCAL_ORIGIN_LIST_AND_SINGLE_METADATA_WORKTREE_ONLY',catalogue=doc0,files=list(staged.values()),changes=changed,
    patch=material(HERE/'path_guard.patch',diff.encode()),changed_methods=revised,candidate_loader_requests=widths,
    formal_loader_enabled=False,protected_publication_done=False,formal_R56_starts=0,formal_native_starts=0,formal_native_remaining=1,
    formal_dispatch_allowed=False,protected_writes=0,role_starts=0,actual_formal_overrun='UNKNOWN',approved=None)
seal('candidate.json',result)
