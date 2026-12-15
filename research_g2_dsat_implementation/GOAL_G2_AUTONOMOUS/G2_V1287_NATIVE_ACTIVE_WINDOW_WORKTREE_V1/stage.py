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

import difflib
base=case['source_files']
before={k:read(v) for k,v in (('manager',manager_work),('binder',binder))}
published=units['PositiveManager']
assert published['sha256']!=manager_work['sha256']
read(published)
lim={role:floors['roles'][role]['selected_named_and_stack_reservation_bytes'] for role in ('S','ROOT','Entry','issuer')}
assert sum(lim.values())==case['four_compiled_total']
assert literal(before['binder'],'NATIVE_CURRENT_ROLE_R3_FLOORS')==lim
p_roles=literal(program,'ROLES')
floor={**lim,**dict.fromkeys(p_roles,views['retained_graph_per_copy'])}
hashes={k:units[k]['sha256'] for k in lim}
hashes['P']=p14['sha256']
assert (set(case['owners'])-set(floor))=={'manager','observer','authority'}
guard='# Current build only. Reserve the four disjoint retained source views.\n'
guard+='ACTIVE_BUILD_HASHES = '+repr(hashes)+'\n'
guard+='ACTIVE_RESERVATION_FLOORS = '+repr(floor)+'\n\n\n'
guard+="def require_active_named_window(candidate, named):\n    \"\"\"Keep distinct per-process reservations together at the live worker barrier.\"\"\"\n    rows = candidate.get(\"protected_role_objects\")\n    require(type(rows) is list and all(type(row) is dict and type(row.get(\"role\")) is str for row in rows),\n            \"NATIVE_ACTIVE_ROLE_BINDINGS\")\n    selected = {row[\"role\"]: row for row in rows}\n    require(len(selected) == len(rows) and all(selected.get(key, {}).get(\"sha256\") == expected\n            for key, expected in ACTIVE_BUILD_HASHES.items()), \"NATIVE_ACTIVE_BUILD_BINDING\")\n    limits = named[\"owner_bytes\"]\n    require(all(type(limits.get(key)) is int and limits[key] >= width\n                for key, width in ACTIVE_RESERVATION_FLOORS.items()), \"NATIVE_ACTIVE_ROLE_BYTES\")\n    required = set(ACTIVE_RESERVATION_FLOORS) | {\"manager\", \"observer\", \"authority\"}\n    require(any(required <= members.keys() for members in named[\"windows\"].values()),\n            \"NATIVE_ACTIVE_BARRIER_WINDOW\")\n"+'\n\n'
names={'manager':'management_host.positive_candidate_v1287.py','binder':'late_bound_manager_plan_v1287.py'}
def get_func(blob,fn):
    return next(n for n in ast.parse(blob).body if isinstance(n,ast.FunctionDef) and n.name==fn)
def named(blob):
    return {x.name:ast.dump(x) for x in ast.parse(blob).body if isinstance(x,(ast.ClassDef,ast.FunctionDef))}
def changed(payload):
    src=payload.decode('utf8')
    p='def require_positive_named_capacity(candidate, selected):'
    check='    require(proof["capacity_satisfied"], "POSITIVE_MANAGER_NAMED_JOINT_CAPACITY")\n    return proof'
    assert src.count(p)==src.count(check)==1
    revised=src.replace(p,guard+p,1).replace(check,check.replace('    return proof','    require_active_named_window(candidate, named)\n    return proof'),1)
    assert len(revised.encode())<=131072
    compile(revised,'<ordinary-guard-check>','exec')
    a0,a1=named(src),named(revised)
    assert set(a1)-set(a0)=={'require_active_named_window'} and set(a0)<=set(a1)
    assert {k for k in a0 if a0[k]!=a1[k]}=={'require_positive_named_capacity'}
    new_check=get_func(revised,'require_positive_named_capacity')
    guard_call=new_check.body.pop(-2)
    assert ast.unparse(guard_call)=='require_active_named_window(candidate, named)'
    assert ast.dump(new_check)==a0['require_positive_named_capacity']
    return revised.encode('utf8')
body={k:changed(v) for k,v in before.items()}
for field in ('require_active_named_window','require_positive_named_capacity','named_capacity_proof'):
    assert named(body['manager'])[field]==named(body['binder'])[field],field
for key,node in body.items():
    assert literal(node,'ACTIVE_BUILD_HASHES')==hashes and literal(node,'ACTIVE_RESERVATION_FLOORS')==floor
assert b'require_current_native_named_reservation(plan)' in body['binder']
assert b'require_positive_named_capacity(candidate, selected)' in body['manager']
def save(path,data):
    if path.exists():assert path.read_bytes()==data
    else:create(path,data)
    return ref(path,data)
new={}
for k,v in body.items():
    p=HERE/names[k]
    new[k]=dict(local=save(p,v),prior=base[k],last_published=published if k=='manager' else binder,
        future_path=str(Path(published['path']).parent/names[k]),future_identity=None,
        byte_delta_vs_prior=len(v)-len(before[k]),byte_delta_vs_published=len(v)-(published if k=='manager' else binder)['bytes'])
diff=''.join(''.join(difflib.unified_diff(before[k].decode().splitlines(True),body[k].decode().splitlines(True),base[k]['path'],new[k]['local']['path'])) for k in ('manager','binder'))
report=dict(schema='g2-v1287-two-native-window-gates/1',anchor=ledger,counterexample=case_ref,previous_program=p14,
    inputs=inputs,compiler_layout=layout,guard_floors=floor,build_pins=hashes,components=new,
    diff=save(HERE/'changes.patch',diff.encode()),
    builder=ref(Path(__file__),Path(__file__).read_bytes()),observed_floor_basis=proof,
    protected_published=False,role_starts=0,formal_native_starts=0,formal_native_remaining=1,formal_dispatch_allowed=False,
    formal_approved_resources=a['formal_approved_resources'],protected_writes=0,
    limits=['Applies only to the pinned P14 plus four V971 program hashes and the per-owner lifetime allocation model.',
     'The four Python graph floors are current observed charges, not demonstrated maxima or OS working-set figures.',
     'Existing positive/negative eligibility, ownership, document and resource checks remain. Other actors, transient buffers and formal timing are not established.'])
print(json.dumps([save(HERE/'candidate_pair.json',encode(report)),new['manager']['local'],new['binder']['local']]))
