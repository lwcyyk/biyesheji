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
ledger=checked(ROOT/"G2_V1282_PARTIAL_LEDGER_V1.json","4c45f433949ae6381474fde3f00a2d69c86265df28dbf95fd0a98320180689a4")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1282'
assert prior['acceptance']['sha256']=='196410064bacfe295d2d46ae910860b2307c5d20964de8e1490b46a9af053cb7'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

import ast
if not __debug__:raise RuntimeError("assertions required")
selection=a['native_V1150_current_console_draft_and_ordinary_source_window']
route=doc(selection['source_route'])
units=route['selected_components']
inactive=doc(selection['unapproved_base'])
assert not inactive['dispatch_enabled'] and inactive['formal_approved_resources']==a['formal_approved_resources']
p14,=[item for item in inactive['protected_role_objects'] if item['role']=='P']
assert p14['sha256']=='7668a341d4ac3e6b716e8877342e809217a053cce5542d64848f205926529c63'
program=read(p14).decode('utf8')
def literal(src,key):
    node,=[n for n in ast.parse(src).body if isinstance(n,ast.Assign) and getattr(n.targets[0],'id',None)==key]
    return ast.literal_eval(node.value)
assert literal(program,'SELF')==p14['path'] and literal(program,'ROLES')==('P','H_s','L_s','W_s')
native=a['native_issuer_trace_guard_successor']['native_same_build']
chain=doc(native)
layout=a['native_V988_current_role_R3_window']['output_layouts']
floors=doc(layout)
for role in ('S','ROOT','Entry','issuer'):
    record=chain['builds'][role]
    assert record['exit']==0 and read(record['binary'])==read(units[role])
    assert read(floors['roles'][role]['original_source'])==read(record['source'])
    prior_role,=[v for v in inactive['protected_role_objects'] if v['role']==role]
    assert all(prior_role[k]==units[role][k] for k in ('identity','bytes','sha256','path'))
super_src=read(chain['builds']['S']['source']).decode('utf8')
assert super_src.count(p14['sha256'])>=2 and 'supervisor_source_sha256' in super_src
baseline=checked(ROOT/'G2_NATIVE_INPUT_V415_PHYSICAL_DRAFT_V1'/'stage_actual.json','582d2bee927f7ea87773e02758f9a4f3053c2c06c9950981ea4f6b1815f9b454')
prior_docs=doc(baseline)['documents']
policy0=doc(prior_docs['policy_template.json'])
runtime0=doc(prior_docs['runtime_certificate.json'])
capacity0=doc(prior_docs['capacity_certificate.json'])
assert not any(x['approved'] for x in (policy0,capacity0,runtime0))
assert policy0['source']['sha256']==runtime0['source_sha256']==capacity0['source_sha256']!=p14['sha256']
assert policy0['supervision']['supervisor_source_sha256']!=units['S']['sha256']
py=policy0['python']
assert py['path']==literal(program,'PYTHON') and py['sha256']==literal(program,'PYTHON_SHA')
assert runtime0['code_archive']['sha256'] in program
def compact(info):
    return {key:info[key] for key in ('path','bytes','sha256')}
def same_bytes(info):
    return read(compact(info))
for row in (py,runtime0['frozen_code_provider'],*runtime0['files']):same_bytes(row)
assert len(runtime0['code_archive']['members'])==64
archive=next(x for x in runtime0['files'] if x['path']==runtime0['code_archive']['path'])
assert all(archive[k]==runtime0['code_archive'][k] for k in ('bytes','sha256','path'))
scope=checked(ROOT/'G2_V1283_NATIVE_CURRENT_P14_WORKSPACE_INPUTS_V1'/'SCOPE.md','9081fec63a7a0f8e4951ea6932be8cc059fee3e30764489f60e29d89f66566db')
inputs=checked(ROOT/'G2_V1283_NATIVE_CURRENT_P14_WORKSPACE_INPUTS_V1'/'current_inputs.json','20ca7d2392aa855e4994590edf36a9c77ee3615175f84990e99a65e49524d1b6')
current=doc(inputs)
assert current['anchor']==ledger and current['scope']==scope and current['P14']==p14
rt,cap,pol=current['updated']
runtime,capacity,policy=map(doc,current['updated'])
assert all(not x['approved'] and x['source_sha256']==p14['sha256'] for x in (runtime,capacity))
assert policy['runtime_certificate']==rt==capacity['runtime_certificate_ref'] and policy['capacity_certificate']==cap
assert policy['source']==compact(p14) and not policy['execution_authorized'] and not policy['approved']
assert policy['supervision']['supervisor_source_sha256']==units['S']['sha256']
assert all(r['approved_limit'] is None and r['approval_status']=='PENDING' for r in policy['resources'])
for item in current['program_inputs']:read(item)
proof=checked(ROOT/'G2_V1285_NATIVE_P14_COHABITATION_READBACK_V1'/'coexistence.actual.json','d0fe3570a64422eba86eae89230f9bff5a4914a5a9541acc1028a7efb689f6f9')
views=doc(proof)
assert views['anchor']==ledger and views['inputs']==inputs and views['state']=='FOUR_ORDINARY_HELPERS_SAME_SOURCE_VIEW_INTERVAL'
assert len(views['artifacts'])==22 and doc(views['receipt'])['role_starts']==views['formal_native_starts']==views['ordinary_remaining']==0
for f in views['artifacts']:read(f)
assert views['common_raw_bytes']==2043364 and views['simultaneous_graph_bytes']==16788680
assert views['retained_graph_per_copy']==4197170 and len(views['processes'])==4
binder=units['LateManagerPlan']
manager_work=a['native_V1237_to_V1239_return_notice']['worktree']
assert binder['sha256']=='7576fd6784144a1b0b5357797f9d381e052e5a6a4b7ef8a087a2ca26760eae56'
assert manager_work['sha256']=='916ffc1e22f4c4dd3114c47d822c9b9be403cc23fec512b22074bc469ad47862'
case_ref=checked(ROOT/'G2_V1286_NATIVE_ACTIVE_OWNER_WINDOW_COUNTEREXAMPLE_V1'/'split_windows.json','d5db24d4ecd5023ca510efb02a5b4a93973f8a703ecd8f551a40f542ef5255b1')
case=doc(case_ref)
assert case['anchor']==ledger and case['measured']==proof and case['omitted_declarations']==17444040
read(case['scope'])
for r in case['source_files'].values():read(r)
staged=checked(ROOT/'G2_V1287_NATIVE_ACTIVE_WINDOW_WORKTREE_V1'/'candidate_pair.json','6697445fc9fcced7042ec5ae6fefaa341902df4db1487ad55296f39aa8bf220e')
new=doc(staged)
assert new['anchor']==ledger and new['counterexample']==case_ref and new['observed_floor_basis']==proof
assert new['protected_published']==False and new['formal_dispatch_allowed']==False
for item in new['components'].values():
    assert item['future_identity'] is None
    for k in ('local','prior','last_published'):read(item[k])
read(new['builder']);read(new['diff'])
limits_check=checked(ROOT/'G2_V1288_NATIVE_WINDOW_AND_BUILD_GATE_CONTROLS_V1'/'gate_results.json','1e24ea841b8053c9dabebfa135c61ea8d25973819b20c186800ffd59add12851')
guards=doc(limits_check)
assert guards['anchor']==ledger and guards['case']==case_ref and guards['binder_and_manager']==staged and guards['formal_approvals_created']==0
assert guards['draft_first_refusal']=='LATE_PLAN_EXISTING_DISPATCH_SCOPE'

import re
refs={'V1283':inputs,'V1284':views['receipt'],'V1285':proof,'V1286':case_ref,'V1287':staged,'V1288':limits_check}
checks={'V1283':current['rebuild'],'V1284_outer':doc(doc(views['receipt'])['intent'])['owner'],'V1284_worker':doc(doc(views['receipt'])['intent'])['exercise'],
    'V1285':checked(Path(proof['path']).with_name('verify.py'),'95862e314d2be10108b07b659f215939f468052b554086244207f25f13cb79f2'),
    'V1286':checked(Path(case_ref['path']).with_name('check_windows.py'),'14a9b51cf16802ac10feea0507cc319fd61e91663dd73eb14e4601fdf4c43833'),
    'V1287':new['builder'],'V1288':checked(Path(limits_check['path']).with_name('verify.py'),'049ea37b11b765b6917018744eeeaa552204405686119b7aef24f7ac65bd81ac')}
for info in checks.values():read(info)
previous=a['thesis_V1281_receipt_image_and_W']['paper']
read(previous)
paper=checked(HERE/'G2_NATIVE_BARRIER_AND_RETAINED_VIEWS_V19.md','93f250273ab960c1044ffadb63ba9698b97186714fe042ebd5cb6446ce0adae6')
body=read(paper).decode()
links=[(HERE/x).resolve() for x in re.findall(r'\]\(([^)]+)\)',body)]
assert len(links)==len(set(links))==8 and set(links)=={Path(x['path']) for x in (previous,scope,*refs.values())}
assert current['current_observed_build']==26300
assert len(views['processes'])==4 and all(v['exit']==0 for v in views['processes'].values())
for k in ('raw_objects','incremental_line_objects','total'):
    sizes=[r['graph'][k] for r in views['processes'].values()]
    assert len(set(sizes))==1 and f"| {sizes[0]:,} | {sum(sizes):,} |" in body
assert views['independent']['lines']==46283 and views['measurement_ns']['sample_span']==102800
assert views['measurement_ns']['minimum_live_intersection']==58406500
assert views['component_samples']==dict(working_set=108503040,private=84779008)
assert case['selected_control_sum']==sum(case['owners'].values())==26467897 and case['four_compiled_total']==9023857
assert len(guards['examples'])==66 and sum(guards['two_set_splits'].values())==1023
assert guards['previous_acceptances_at_generous_limit']==31 and guards['selected_request_substitution']['two_file_delta']==3358
record=dict(schema='g2-v1289-conditional-named-overlap-thesis/1',anchor=ledger,paper=paper,verifier=ref(Path(__file__),Path(__file__).read_bytes()),
    refs=refs,checkers=checks,previous=previous,links=len(links),formal_native_starts=0,formal_native_remaining=1,formal_dispatch_allowed=False,goal_complete=False)
dest=HERE/'evidence_index.json'
data=encode(record)
if dest.exists():assert dest.read_bytes()==data
else:create(dest,data)
print(json.dumps([ref(dest,data),record['verifier'],len(links)]))
