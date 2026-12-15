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

import difflib
previous={k:read(row) for k,row in files.items()}
body=previous.copy()
for key in (loader,target,'root_provider.py','trusted_h.py'):
    body[key]=once(body[key],b'G2_R56_DIRECT_SOURCE_V1277',b'G2_R56_DIRECT_SOURCE_V1302')
text=body[target].decode('utf8')
initial=ast.get_source_segment(old,func(old,check_name))
changed=once(initial,'    current = native.good("GetCurrentProcess")','''    # Reuse the T01 source budget. Failed or late calls retain the charge.
    def charge(width):
        require(PRE_IO["read_bytes"] + width <= 33554432, "T01_EXTENSION_READ_GUARD")
        PRE_IO["read_bytes"] += width

    current = native.good("GetCurrentProcess")''')
for indent,key,width in [(4,'K32EnumProcessModulesEx','len(modules) + len(needed)'),
                         (8,'K32GetModuleFileNameExW','len(raw_path)'),
                         (8,'GetFileInformationByHandleEx", handle, 18','len(raw_id)'),
                         (8,'GetFileInformationByHandleEx", handle, 1,','len(standard)')]:
    line,=[l for l in changed.splitlines() if 'native.good("'+key in l]
    changed=once(changed,line,' '*indent+'charge('+width+')\n'+line)
body[target]=once(text,initial,changed).encode()
body['trusted_h.py']=once(body['trusted_h.py'],digest(previous[target]).encode(),digest(body[target]).encode())
specs=const(previous[loader],'_SPECS')
assert len(specs)==21 and set(previous)=={x[0] for x in specs.values()}|{loader}
updated={k:(leaf,len(body[leaf]),digest(body[leaf])) for k,(leaf,n,h) in specs.items()}
body[loader]=once(body[loader],repr(specs).encode(),repr(updated).encode())
assert const(body[loader],'_SPECS')==updated and const(body[loader],'_QUALIFIED_LOADER_READY') is False
assert const(body['trusted_h.py'],'VALIDATOR_SHA')==digest(body[target])
for k in ('T01_FIXED_SOURCES','R52_LOCK_SHA','DRIVER_SHA','CASE_VARIANTS','SUBJECT_CAPS'):
    assert const(body[target],k)==const(old,k)
for k,s in body.items():
    if k.endswith('.py'):
        compile(s,k,'exec',dont_inherit=True)
        def methods(raw):
            return {n.name:ast.dump(n) for n in ast.parse(raw).body if isinstance(n,(ast.ClassDef,ast.FunctionDef))}
        left,right=methods(previous[k]),methods(s)
        assert left.keys()==right.keys()
        assert {x for x in left if left[x]!=right[x]}==({check_name} if k==target else set())
modified=sorted(k for k in body if body[k]!=previous[k])
assert set(modified)=={loader,target,'root_provider.py','trusted_h.py'}
patch=''.join(''.join(difflib.unified_diff(previous[k].decode().splitlines(True),body[k].decode().splitlines(True),
    'V1277/'+k,'V1302/'+k)) for k in modified).encode()
future=Path(files[loader]['future_path']).parent.with_name('G2_R56_DIRECT_SOURCE_V1302')
assert future==Path(const(body[loader],'_ROOT'))
sizes={k:len(body[k])-len(previous[k]) for k in modified}
widths={role:stage['candidate_loader_requests'][role]+sizes[loader]+sizes[updated[key][0]]
    for role,key in const(body[loader],'_ROLE_SOURCE').items()}
assert all(0<=n<33554432 for n in widths.values())

dest=HERE/'STAGED'
assert not dest.exists() and not (HERE/'candidate.json').exists()
dest.mkdir()
def saved(path,data):
    create(path,data)
    return ref(path,data)
rows=[dict(**saved(dest/name,raw),future_path=str(future/name),parent_sha256=digest(previous[name])) for name,raw in sorted(body.items())]
assert len(rows)==22
for row in rows:read(row)
record=dict(schema='g2-v1302-r56-extension-read-accounting/1',anchor=ledger,scope=scope,
    prior=v['build'],issue=facts_ref,builder=ref(Path(__file__),Path(__file__).read_bytes()),
    files=rows,changes=sizes,patch=saved(HERE/'t01.patch',patch),candidate_loader_requests=widths,
    state='WORKSPACE_ONLY_T01_PRE_IO_READ_GUARD',changed_method=check_name,required_extension_names=stage['required_extension_names'],
    approved_profile_changes=0,actual_formal_overrun='UNKNOWN',protected_publication_done=False,
    formal_dispatch_allowed=False,formal_loader_enabled=False,formal_R56_starts=0,formal_native_starts=0,
    formal_native_remaining=1,protected_writes=0,formal_approved_resources=a['formal_approved_resources'])
seal('candidate.json',record)
