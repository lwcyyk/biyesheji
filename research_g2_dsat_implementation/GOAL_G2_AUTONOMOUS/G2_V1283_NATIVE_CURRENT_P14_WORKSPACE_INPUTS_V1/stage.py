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

import sys,copy
from types import SimpleNamespace
new_dir=HERE/'REVIEW_ONLY'
state='V1283_UNSIGNED_LOCAL_REVIEW_ONLY'
current_build=sys.getwindowsversion().build
assert current_build>=10240
runtime=copy.deepcopy(runtime0)
capacity=copy.deepcopy(capacity0)
policy=copy.deepcopy(policy0)
assert not any(runtime[k] for k in ('physical_origin_verified','closure_verified','bootstrap_and_shutdown_included',
   'documented_API_prerequisites_approved','physical_provider_authority_qualified','runtime_pin_lifetime_qualified'))
assert all(x['approved_limit'] is None and x['approval_status']=='PENDING' for x in policy['resources'])
assert [x['original_name'] for x in policy['resources']]==list(literal(program,'RESOURCE_NAMES'))
assert [x['unit'] for x in policy['resources']]==list(literal(program,'RESOURCE_UNITS'))
assert policy['roles']==list(literal(program,'ROLES')) and policy['runs']==1 and policy['automatic_reruns']==0
assert not policy['native_probe_authorized'] and not policy['execution_authorized'] and not policy['external_launch_coverage_approved']
assert capacity['approved_limits']==[None]*8 and not any(capacity[k] for k in ('P37_complete','controller_tail_covered',
 'failure_complete','normal_complete','whole_process_memory_bound','reader_thread_costs_bound','pre_P_bootstrap_covered'))
assert capacity['cc01_profile']==policy['cc01_profile'] and policy['cc01_profile']['event_sha256'] in program
decision=checked(ROOT.parent/'2026-11-18_r61'/'R61_CC01_DECISION_RECORD.json','073acf19fef7ea98ae655cb0ff191597bdeddb13fce8c3bafda92b22eefe9824')
assert doc(decision)['CC01_USER_DECISION']=='APPROVE' and decision['bytes']==8792
runtime.update(source_sha256=p14['sha256'],document_state=state)
def relative_doc(name,obj):
    raw=encode(obj)
    return ref(new_dir/name,raw),raw
rt,rt_bytes=relative_doc('runtime_certificate.unapproved.json',runtime)
capacity.update(source_sha256=p14['sha256'],runtime_certificate_ref=rt,document_state=state)
# The earlier normal projection is valid only in its original historical build.
old_normal=capacity.pop('normal_projection_ref')
capacity['normal_projection_ref']=None
cap,cap_bytes=relative_doc('capacity_certificate.unapproved.json',capacity)
policy.update(source=compact(p14),runtime_certificate=rt,capacity_certificate=cap,document_state=state)
policy['platform']['windows_build']=current_build
policy['supervision']['supervisor_source_sha256']=units['S']['sha256']
# Keep dynamic epoch and supervisor identity absent. They must be set by the authorized instance route.
assert policy['supervision']['supervisor_pid'] is None and policy['external_start_monotonic'] is None
pol,pol_bytes=relative_doc('policy_template.unapproved.json',policy)
assert len(pol_bytes)<policy['cc01_profile']['raw_pair_max_bytes']
dlls=[checked(Path(py['path']).parent/leaf,sha) for leaf,sha in [
 ('python312._pth','cd36e5edce970f0f985033e9bc13504e3d012b04dbdf4602b4ad30a698fdbeb1'),
 ('python3.dll','bf0a2f67a2d314fe09b50c1e6e074ed207735552241546a7268f5986ab669206'),
 ('VCRUNTIME140.dll','d5e4d9a3e835fa679450145d6a7d94e36573a509317111904d9b3712c30d9066')]]
assert read(dlls[0]).splitlines()==[b'stdlib.zip',b'DLLs',b'.']
static_program=checked(Path(literal(program,'IMPLEMENTATION_AUTH')),literal(program,'IMPLEMENTATION_SHA'))
assert static_program['bytes']<=1048576
assert not Path(policy['output']).exists()
base_rows=[compact(v) for v in (py,p14,runtime['frozen_code_provider'],*runtime['files'],*dlls)]
assert len(set(x['path'] for x in base_rows))==9
assert len({v['identity'] for v in inactive['protected_role_objects']})==6

# Count only fixed positive-path named reads. No later control is assumed to be approved.
fixed_pins={'policy_draft':pol,'program':compact(p14),'interpreter':py,'prior_implementation_scope':static_program,'runtime_draft':rt,
  'capacity_draft':cap,'CC01':decision,**{f'input_{j}':r for j,r in enumerate(runtime['files'])}}
def store_file(path,raw):
    if path.exists():assert path.read_bytes()==raw
    else:create(path,raw)
    return ref(path,raw)
new_dir.mkdir(exist_ok=True)
for info,raw in ((rt,rt_bytes),(cap,cap_bytes),(pol,pol_bytes)):
    assert store_file(Path(info['path']),raw)==info
assert doc(policy['runtime_certificate'])==runtime and doc(capacity['runtime_certificate_ref'])==runtime
assert doc(policy['capacity_certificate'])==capacity
assert all(sha not in f.decode() for sha in (policy0['source']['sha256'],policy0['supervision']['supervisor_source_sha256']) for f in (rt_bytes,cap_bytes,pol_bytes))
status=dict(schema='g2-v1283-current-p-source-reference-only/1',anchor=ledger,scope=scope,compiler_build=native,
    state='P14_LOCAL_INPUTS_REBOUND_NO_FORMAL_QUALIFICATION',previous_draft=baseline,
    rebuild=ref(Path(__file__),Path(__file__).read_bytes()),current_native_route=selection['source_route'],
    current_role_inputs={k:units[k] for k in ('S','ROOT','Entry','issuer')},P14=p14,program_inputs=base_rows,
    updated=[rt,cap,pol],CC01=decision,retired_normal_projection=old_normal,known_reference_widths={k:x['bytes'] for k,x in fixed_pins.items()},
    previous_platform=policy0['platform']['windows_build'],current_observed_build=current_build,
    changed_fields=['current P source path, size, SHA-256','S image SHA-256','observed Windows build',
       'non-authorizing runtime and capacity references','withdrawn prior-build normal projection'],
    not_bound=['real approval, execution/launch coverage, epoch or supervisor process','current source descriptor and G4 coverage for every load and teardown',
       'all owner limits and live proof','final protected paths, policy issuance and actual approval body'],
    old_still_inactive=True,document_approvals=0,role_starts=0,formal_native_starts=0,
    formal_native_remaining=1,formal_dispatch_allowed=False,protected_writes=0,
    formal_approved_resources=a['formal_approved_resources'],actual_formal_overrun='UNKNOWN')
print(json.dumps([store_file(HERE/'current_inputs.json',encode(status)),status['rebuild'],status['known_reference_widths']]))
