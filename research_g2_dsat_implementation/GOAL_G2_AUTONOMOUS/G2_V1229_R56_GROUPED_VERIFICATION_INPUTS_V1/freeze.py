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
ledger=checked(ROOT/"G2_V1225_PARTIAL_LEDGER_V1.json","6e5027e8392495b62facc5d86a3cf1eb2ed981a56c75f2b03ccd94df931067c0")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1225'
assert prior['acceptance']['sha256']=='57321a81d255b385e0a049345698a441881ef6de46678a6ce686cad4fe457cba'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

import ast,zlib,types
from contextlib import ExitStack
if not __debug__:raise RuntimeError()
prior=a['r56_V1221_to_V1223_image_profile_and_staged_set']['prepared_only']
staged=doc(prior)
origin=staged['V942']
catalogue=doc(origin)
roles=doc(staged['minimum_lists'])
fixtures=a['r56_V1201_to_V1203_trace_ceiling_and_disjoint_reads']['reader_measurement']
reader=doc(fixtures)
fee_ref=checked(ROOT/'G2_V1228_R56_FOUR_READER_COST_AND_ROOT_CHARGES_V1/selected_sites.actual.json','2bb9f965dc28a2c0c40babbe68d518a268a92cba1cf948f49dfcf6ec1208bb2d')
previous=doc(fee_ref)
assert previous['prior_build']==prior and previous['anchor']==ledger
helper_ref=doc(doc(previous['owner'])['intent'])['holder']
helper=types.ModuleType('_verify_regular_files')
helper.__file__=helper_ref['path']
exec(compile(read(helper_ref),helper.__file__,'exec'),helper.__dict__)
workers=('ROOT','H','L','W')
stage={Path(row['future_path']):row for row in staged['files']}
stage_names={n.name:n for n in stage}
assert len(stage_names)==len(stage)==22
excluded={Path(row['path']) for row in catalogue['current_T01_originals']}
assert len(excluded)==6
rolesets={}
for name in workers:
    group=roles['L_W_shared' if name in ('L','W') else name]
    rows=group['runtime_files'] if name=='ROOT' else group['files']
    for row in rows:
        path=Path(row['path'])
        if path.suffix=='.py' and path not in excluded and path.name!='root_provider.py':
            rolesets.setdefault(path,set()).add(name)
catalogued={Path(row['path']):row for row in catalogue['source_rows']}
fixed={}
for row in reader['measured']['H']['files']:
    if row['group']=='fixed_source' and row['leaf'].endswith('.py') and row['leaf']!='trusted_h.py':
        path=stage_names.get(row['leaf'],Path(row['path']))
        if path not in stage:
            fixed[path]=dict(path=str(path),bytes=row['size'],sha256=row['sha256'])
        rolesets.setdefault(path,set()).update(workers)
sdk=previous['sdk']
fixed[Path(sdk['path'])]=sdk
rolesets[Path(sdk['path'])]={'ROOT','H','L'}
assert len(fixed)==4
sets={'A':list(workers),'B':['H','L','W'],'C':['ROOT','H','L']}
chosen={k:[p for p in sorted(rolesets) if rolesets[p]==set(members)] for k,members in sets.items()}
assert [len(v) for v in chosen.values()]==[71,8,1]
assert set.union(*(set(p) for p in chosen.values())).isdisjoint(excluded)
assert sorted(x.name for x,v in rolesets.items() if len(v)<3)==['copy.py','datetime.py']
# The 22 physical workspace inputs replace their predecessors only for this local comparison.
rows=[]
for old,row in catalogued.items():
    if old.parent.name=='G2_R56_DIRECT_SOURCE_V941':
        new=stage[stage_names[old.name]]
        assert new['parent_sha256']==row['sha256']
        rows.append(dict(path=new['path'],bytes=new['bytes'],sha256=new['sha256'],links=1))
    else:rows.append({k:row[k] for k in ('path','bytes','identity','links','sha256')})
rows.extend(dict(r,links=1) for r in fixed.values())
assert len(rows)==len({r['path'] for r in rows})==110
by_path={}
with ExitStack() as stack:
    for row in rows:
        p=Path(row['path'])
        fd,h=helper.original_source(stack,p)
        before=os.fstat(fd)
        obj,charge=helper.check_body(fd,h)
        assert obj['bytes']==row['bytes'] and obj['sha256']==row['sha256']
        assert obj['identity']==row.get('identity',obj['identity']) and before.st_nlink==row['links']
        assert not before.st_file_attributes&0x400
        row['identity']=obj['identity']
        by_path[p]=row
assert len({t['identity'] for t in rows})==110
profiles={}
for k,targets in chosen.items():
    actual=[Path(stage[path]['path']) if path in stage else path for path in targets]
    # Real paths, sorted at the measurement site. Reserve the entire logical size.
    arr=[{field:by_path[p][field] for field in ('path','bytes','identity','sha256')} for p in sorted(actual)]
    data=b''.join(read(o) for o in arr)
    block=zlib.compress(data,9)
    profiles[k]=dict(members=sets[k],rows=arr,raw_bytes=len(data),compressed_bytes=len(block),
                     compressed_sha256=digest(block),row_digest=digest(json.dumps(arr,ensure_ascii=True,sort_keys=True,separators=(',',':')).encode('ascii')),
                     count=len(arr),largest=max(x['bytes'] for x in arr))
assert sum((x['raw_bytes']+x['count'])*len(x['members']) for x in profiles.values())==8261755
assert sum(x['bytes']+1 for x in fixed.values())==447553
print([(k,{key:x for key,x in val.items() if key not in ('rows','members')}) for k,val in profiles.items()])

scope=HERE/'SCOPE.md'
record=dict(schema='g2-v1229-fixed-reader-inputs/1',anchor=ledger,previous=fee_ref,original=origin,
  staged=prior,worker_r2=fixtures,helper=helper_ref,scope=ref(scope,scope.read_bytes()),checker=ref(Path(__file__),Path(__file__).read_bytes()),
  sources=rows,profiles=profiles,existing_archive_assumptions_preserved=True,source_scope='Temporary physical identities. No future published file ID or code authorization is assigned.',
  role_starts=0,protected_writes=0,formal_dispatch_allowed=False,formal_native_starts=0,formal_native_remaining=1,
  plan_order='Sorted physical paths rather than projected future paths. Group A differs by +455 bytes from the preliminary estimate.')
target=HERE/'public_groups.json'
raw=encode(record)
if target.exists():assert target.read_bytes()==raw
else:create(target,raw)
print(json.dumps(ref(target,raw)))
