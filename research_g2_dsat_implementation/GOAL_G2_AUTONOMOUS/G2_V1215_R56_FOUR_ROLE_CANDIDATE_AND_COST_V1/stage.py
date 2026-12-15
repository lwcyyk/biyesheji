"""Stage a closed-loader four-role R56 source set in the worktree. No protected writes."""
import ast,re
from copy import deepcopy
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
ledger=checked(ROOT/"G2_V1205_PARTIAL_LEDGER_V1.json","07a67ba5d59ca3ab76d870c986c264c530df78f08c7e38a1129f963e9d3a0148")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1205'
assert prior['acceptance']['sha256']=='cf4556a791e99d44fdcdd8ba9fc454f7fadf140f20c60ee79afb87906aa028a2'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

if not __debug__:raise RuntimeError('assertions required')
verified_ref=checked(ROOT/'G2_V1214_R56_W_INPUT_COST_AND_CUSTODY_V1/archive.actual.json',
  'be48c89b282cecca3bec681353d47509ae0f1e4e204856a03be1d10d145b25ac')
verified=doc(verified_ref)
assert verified['anchor']==ledger and not verified['formal_dispatch_allowed']
local=doc(verified['source_binding'])
prior=a['r56_V1164_required_T01_source_rows_and_R2']
origin=doc(prior['report'])
v1002=doc(origin['sources']['V1002'])
old_publication=v1002['sources'][4]
readback=doc(old_publication)
assert readback['state']=='PASS_SCOPED_ORDINARY_PHYSICAL_READBACK' and readback['profile']=='V941'
catalogue=doc(origin['sources']['V942'])
old_dir=Path(local['driver']['path']).parent.parent.parent/'G2_R56_DIRECT_SOURCE_V941'
target=old_dir.with_name('G2_R56_DIRECT_SOURCE_V1215')
assert not target.exists() and target.parent==Path(r'D:\G2-CC02-FormalHostCode-V1')
source_rows={Path(r['path']):r for r in catalogue['source_rows']}
before={}
for r in readback['objects']['files']:
    path=Path(r['path'])
    assert path.parent==old_dir and r['protected'] and r['EOF']
    assert all(r[k]==source_rows[path][k] for k in ('identity','bytes','sha256'))
    before[path.name]=read(r)
assert len(before)==22
def value(body,key):
    found,=[n for n in ast.parse(body).body if isinstance(n,ast.Assign)
            and any(getattr(target,'id',None)==key for target in n.targets)]
    return ast.literal_eval(found.value)
def replace(raw,x,y):
    assert raw.count(x)==1,(x,raw.count(x))
    return raw.replace(x,y,1)
worktree=local['worktree']
new=before.copy()
new['targeted_validator.py']=read(worktree)
for name in ('targeted_validator.py','trusted_h.py','root_provider.py','direct_loader.py'):
    new[name]=replace(new[name],old_dir.name.encode(),target.name.encode())
new['trusted_h.py']=replace(new['trusted_h.py'],digest(before['targeted_validator.py']).encode(),
                            digest(new['targeted_validator.py']).encode())
loader='direct_loader.py'
old_specs=value(before[loader],'_SPECS')
assert all((len(before[leaf]),digest(before[leaf]))==(n,h) for leaf,n,h in old_specs.values())
new_specs={k:(leaf,len(new[leaf]),digest(new[leaf])) for k,(leaf,n,h) in old_specs.items()}
assert len(new_specs)==21 and {row[0] for row in new_specs.values()}==set(new)-{loader}
new[loader]=replace(new[loader],repr(old_specs).encode(),repr(new_specs).encode())
assert value(new[loader],'_QUALIFIED_LOADER_READY') is False and value(new[loader],'_SPECS')==new_specs
assert value(new['trusted_h.py'],'VALIDATOR_SHA')==digest(new['targeted_validator.py'])
assert value(new['targeted_validator.py'],'DRIVER_SHA')==verified['driver']['sha256']
assert value(new['targeted_validator.py'],'R52_LOCK_SHA')==value(before['targeted_validator.py'],'R52_LOCK_SHA')
assert value(new['root_provider.py'],'_EXACT_TWO_LINK_IMAGE')==value(before['root_provider.py'],'_EXACT_TWO_LINK_IMAGE')
roles=value(new[loader],'_ROLE_SOURCE')
assert roles==dict(ROOT='ROOT',H='H',L='L',W='L')
for name,raw in new.items():
    if name.endswith('.py'):
        compile(raw,str(target/name),'exec')
        assert old_dir.name.encode() not in raw
changes={k:len(new[k])-len(raw) for k,raw in before.items() if raw!=new[k]}
assert len(changes)==4
for name,key in [('trusted_h.py','R56_ROOT'),('targeted_validator.py','R56_ROOT'),('root_provider.py','ROOT'),(loader,'_ROOT')]:
    assert Path(value(new[name],key))==target
def loaders(table,items):
    return {k:sum(n+1 for key,(leaf,n,h) in table.items() if key not in ('ROOT','H','L') or key==which)
            +len(items[loader])+1 for k,which in roles.items()}
old_fees=loaders(old_specs,before)
new_fees=loaders(new_specs,new)
assert old_fees==v1002['role_loader_current']
prior_lists=doc(prior['projected_rows_only'])
new_lists=deepcopy(prior_lists)
def width(obj):return len(json.dumps(obj,ensure_ascii=False,separators=(',',':')).encode('utf8'))
fees={}
for tag in ('ROOT','H','L_W_shared'):
    before_group=prior_lists[tag]
    after_group=new_lists[tag]
    source_delta=0
    touched=[]
    for row in after_group['runtime_files' if tag=='ROOT' else 'files']:
        path=Path(row['path'])
        if path.parent==old_dir:
            assert 'identity' not in row
            assert len(before[path.name])==row['bytes'] and digest(before[path.name])==row['sha256']
            touched.append(path.name)
            source_delta+=len(new[path.name])-row['bytes']
            row.update(path=str(target/path.name),bytes=len(new[path.name]),sha256=digest(new[path.name]))
    original=origin['widths']['L' if tag=='L_W_shared' else tag]
    assert width(before_group)==original['with_required_IDs']
    fees[tag]=dict(changed_paths=len(touched),certificate_addition=width(after_group)-width(before_group),
                   body_delta=source_delta,projected_width=width(after_group))
new_lists.update(approved=False,execution_authorized=False,formal_loader_enabled=False,
                 scope='Candidate paths for byte arithmetic only. File identities at future destinations are not available.')
fixed=doc(verified['older_R2'])
extras=fixed['new_distinct_read_sites']
assert extras['H_root_provider']==extras['H_second_ROOT_provider']==extras['L_root_provider']==len(before['root_provider.py'])+1
assert fixed['prior_interval']==prior['conditional_selected_range']
def count(b):return sum(len(x) for x in b.values())
# Each role still pays its fixed reads. The reusable original ROOT read is charged only once.
inner=changes['targeted_validator.py']
increases={
  'holder_22_sources':count(new)-count(before),
  'loader_and_loaded_files':sum(new_fees.values())-sum(old_fees.values()),
  'role_local_catalogues':fees['ROOT']['body_delta']+fees['H']['body_delta']+2*fees['L_W_shared']['body_delta'],
  'root_reuse_adjustment':-changes['root_provider.py'],
  'minimum_certificate_bytes':sum(fees[k]['certificate_addition']*n for k,n in origin['explicit_document_read_multiplicity'].items()),
  'H_fixed_H_and_validator':changes['trusted_h.py']+inner,
  'L_W_fixed_validator':2*inner,
  'H_twice_and_L_once_root_provider':3*changes['root_provider.py']}
range1=[x+sum(increases.values()) for x in verified['existing_build_sensitivity']['conditional_selected_range']]
gap=[x-fixed['reference_bytes'] for x in range1]
assert min(gap)>0
def save_or_verify(path,body):
    if path.is_file():assert path.read_bytes()==body,path
    else:create(path,body)
    return ref(path,body)
stage=HERE/'STAGED'
stage.mkdir(exist_ok=True)
rows=[dict(**save_or_verify(stage/k,raw),future_path=str(target/k),parent_sha256=digest(before[k])) for k,raw in sorted(new.items())]
assert set(p.name for p in stage.iterdir())==set(new)
proposed=save_or_verify(HERE/'minimum_role_lists.unapproved.json',encode(new_lists))
result=dict(schema='g2-v1215-r56-closed-worktree-candidate/1',state='COHERENT_WORKTREE_ONLY_READ_BUDGET_OPEN',anchor=ledger,
  V941_readback=old_publication,V942=origin['sources']['V942'],V1164=prior['report'],V1214=verified_ref,
  worktree_input=worktree,files=rows,changes=changes,role_source_keys=roles,minimum_lists=proposed,
  old_payload=count(before),new_payload=count(new),prior_loader_requests=old_fees,candidate_loader_requests=new_fees,
  minimum_list_shapes=fees,conditional_source_cost_deltas=increases,
  prior_conditional_gap=verified['existing_build_sensitivity']['conditional_gap'],
  projected_selected_range=range1,projected_proof_gap=gap,full_attempt_upper=None,
  actual_formal_overrun='UNKNOWN',future_file_identities=None,protected_writes=0,protected_publication_done=False,
  formal_loader_enabled=False,formal_native_starts=0,formal_native_remaining=1,formal_R56_starts=0,formal_dispatch_allowed=False,
  limitations=['Only 22 source records and three role-list shapes were rebuilt. The approved issuer ticket and original custody at the future path are absent.',
  'Measured V1213 worktree outputs and old unpriced control and failure items have not been remeasured at the proposed path. The nominal gap is conditional, not a final upper bound.',
  'V1213 exercised the W methods in a local component initializer. All four staged roles and the formal loader require separate admission.'])
output=save_or_verify(HERE/'candidate_source_set.json',encode(result))
print(json.dumps([output,ref(Path(__file__),Path(__file__).read_bytes()),changes,fees,increases,gap]))
