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
owner_ref=checked(ROOT/'G2_V1279_R56_RECEIPT_GUARD_LOCAL_ROLES_V1'/'observations'/'outside.actual.json','ed30ed2897e3d5487e93e61e2b0dc02c72131023c195b9275abc6cafce98ce2f')
batch=doc(owner_ref)
claim=doc(batch['intent'])
ready=doc(batch['ready'])
assert batch['anchor']==claim['anchor']==ledger and claim['build']==build and claim['controls']==controls
assert batch['state']=='LOCAL_TERMINAL_GUARD_CASES_OBSERVED' and batch['ordinary_remaining']==batch['formal_R56_starts']==batch['formal_native_starts']==0
assert claim['quota_each']==1 and claim['automatic_retries']==0 and claim['ordered_cases']==cases and claim['maximum_ordinary_children']==5
for k in ('owner','component','scope','prior_inputs'):read(claim[k])
assert ready['holder']==claim['holder'] and ready['intent']==batch['intent'] and ready['formal_role_starts']==0
assert ready['files']==sources and ready['public']==public and ready['limits']==limits
audit_ref=checked(ROOT/'G2_V1280_R56_GUARD_AND_W_INDEPENDENT_READBACK_V1'/'terminal_and_workload.json','1788b9c6a81da231971b70c9a6e1aa00a0e8a5f8c1feac772ccc1dab09c3ccaa')
review=doc(audit_ref)
assert review['anchor']==ledger and review['owner']==owner_ref and review['offline']==controls
assert review['ordinary_remaining']==review['formal_R56_starts']==review['formal_native_starts']==0
for info in [*review['documents'],*review['artifacts'],review['initial_verifier']]:read(info)

import re
previous=a['thesis_V1271_r47_output_returns']['paper']
refs={'V1276':candidate['scope'],'V1277':build,'V1278':controls,'V1279':owner_ref,'V1280':audit_ref}
tests={'V1277':candidate['builder'],'V1278':checked(Path(controls['path']).with_name('check.py'),'786841b3346ef32a337a4dd5d1cd8c40c752ddc1d903fbeb92880e631bcc7cf3'),
  'V1279_owner':claim['owner'],'V1279_component':claim['component'],'V1280':checked(Path(audit_ref['path']).with_name('verify_cost.py'),
  'd47f6710cce7ada521b81e0e9cd8e332147210f15db18c29eca08b2e8494c043')}
for obj in [previous,*tests.values()]:read(obj)
paper=checked(HERE/'G2_R56_RECEIPT_IMAGE_EVIDENCE_V18.md','d208002d8a76544ce90f300dba1c6deb1c86c8ff1323cf04d79a36dcb577e076')
body=read(paper).decode()
links=[(HERE/v).resolve() for v in re.findall(r'\]\(([^)]+)\)',body)]
assert len(links)==len(set(links))==7 and set(links)=={Path(t['path']) for t in (previous,*refs.values(),review['terminals']['W']['inside'])}
for k in cases[:4]:
    q=review['terminals'][k]
    z=q['proof']
    assert f"| {k} | 17 | {z['matched']} | {z['calls_observed']} | {z['calls_reserved']} | {z['read_observed']:,} |" in body
x=review['terminals']['H_extra']
assert x['refusal']=='R56_SERIAL_LIVE_SET_CHANGED' and x['terminal_status']=='UNKNOWN_NO_RETRY' and x['proof'] is None
assert review['terminal_backing_matches']==70 and review['held_count']==128
t=review['transfers']
assert (t['templates'],t['variants'],t['faults'],t['callbacks'],t['events_matched'],t['total'],t['margin'])==(14,20,37,66,1121,6618,13862)
assert t['delta']['exception']==360 and t['delta']['unwind']==120 and t['causal_attribution']=='UNKNOWN'
x=review['W_bytes']
assert (x['charged'],x['retained'])==(193225,190611)
assert sum(i['charged']-i['retained'] for i in x['short_files'].values())==2614
cost=review['four_role_selected_cost']
assert cost['gap_if_adding_first_110_held']==19998 and cost['conditional_gap_if_all_selected']==1051476
assert review['initial_verifier_exit']==1 and not candidate['formal_loader_enabled']
report=dict(schema='g2-v1281-ordinary-late-source-evidence/1',anchor=ledger,paper=paper,verifier=ref(Path(__file__),Path(__file__).read_bytes()),
 refs=refs,checkers=tests,previous=previous,links=len(links),formal_native_starts=0,formal_native_remaining=1,
 formal_dispatch_allowed=False,goal_complete=False)
dest=HERE/'evidence_index.json'
data_bytes=encode(report)
if dest.exists():assert dest.read_bytes()==data_bytes
else:create(dest,data_bytes)
print(json.dumps([ref(dest,data_bytes),report['verifier'],len(links)]))
