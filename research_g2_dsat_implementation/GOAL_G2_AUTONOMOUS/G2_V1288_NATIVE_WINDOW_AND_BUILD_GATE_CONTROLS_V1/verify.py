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
from types import SimpleNamespace as NS
from copy import deepcopy
def select_rules(raw,source,extra=()):
    required={'require','named_capacity_proof','require_positive_named_capacity',*extra}
    group=[v for v in ast.parse(raw).body if getattr(v,'name',None) in required or
          (isinstance(v,ast.Assign) and any(getattr(z,'id',None) in required for z in v.targets))]
    assert len(group)==len(required)
    env={}
    exec(compile(ast.Module(body=group,type_ignores=[]),source,'exec'),env)
    return NS(**{name:env[name] for name in required})
def produce(bounds,windows,limit):
    return dict(native_named_data=dict(owner_bytes=deepcopy(bounds),windows=deepcopy(windows)),manager_limits={'R3':{'named_bytes':limit}})
def group(members):return {name:1 for name in members}
def expect_refused(fn,plan,expected):
    try:fn(plan)
    except ValueError as exc:
        assert str(exc)==expected,(str(exc),expected)
        return str(exc)
    raise AssertionError('unexpected acceptance')
binder_fields={'NATIVE_CURRENT_ROLE_R3_FLOORS','require_current_native_named_reservation'}
old_impl=select_rules(read(binder),binder['path'],binder_fields)
old_mgr=select_rules(read(manager_work),manager_work['path'])
native_floors={k:r['selected_named_and_stack_reservation_bytes'] for k,r in floors['roles'].items()}
assert native_floors==old_impl.NATIVE_CURRENT_ROLE_R3_FLOORS and sum(native_floors.values())==9023857
roles=literal(program,'ROLES')
chosen={'manager':32768+8192,'observer':16384+8192,'authority':524288+65536,**native_floors,
        **dict.fromkeys(roles,views['retained_graph_per_copy'])}
active=['manager','observer','authority',*native_floors,*roles]
assert len(set(active))==len(chosen)==11
split={'registration':group(active[:3]),'release':group(native_floors),
       **{k+'_isolated':{k:1} for k in roles}}
together={'barrier':group(active)}
small=sum(native_floors.values())
combined=sum(chosen.values())
assert combined==26467897

from collections import Counter
import itertools
addition={'ACTIVE_BUILD_HASHES','ACTIVE_RESERVATION_FLOORS','require_active_named_window'}
staged_late=new['components']['binder']['local']
staged_mgr=new['components']['manager']['local']
new_bind=select_rules(read(staged_late),staged_late['path'],addition|binder_fields)
new_mgr=select_rules(read(staged_mgr),staged_mgr['path'],addition)
assert new_bind.ACTIVE_BUILD_HASHES==new_mgr.ACTIVE_BUILD_HASHES==new['build_pins']
assert new_bind.ACTIVE_RESERVATION_FLOORS==new_mgr.ACTIVE_RESERVATION_FLOORS==new['guard_floors']
def same(c):
    assert c['dispatch_enabled'] is False and c['formal_approved_resources']==a['formal_approved_resources']
    def run(fn):
        try:return fn(c)
        except ValueError as e:return str(e)
    t=run(new_bind.require_current_native_named_reservation)
    m=run(lambda candidate:new_mgr.require_positive_named_capacity(candidate,candidate['manager_limits']))
    assert t==m,(t,m)
    return t
def shape(windows=together,bound=combined,alloc=chosen):
    c=produce(alloc,windows,bound)
    c['protected_role_objects']=deepcopy(inactive['protected_role_objects'])
    c['dispatch_enabled']=False
    c['formal_approved_resources']=deepcopy(inactive['formal_approved_resources'])
    return c
cases={}
def trial(key,value,issue):
    result=same(value)
    assert result==issue,(key,result,issue)
    cases[key]=result
exact=same(shape())
assert exact==case['complete_declaration'] and exact['remaining_named_bytes']==0
assert old_impl.require_current_native_named_reservation(shape(split,small))==case['prior_check']
trial('split',shape(split,small),'NATIVE_ACTIVE_BARRIER_WINDOW')
trial('short',shape(bound=combined-1),'POSITIVE_MANAGER_NAMED_JOINT_CAPACITY')
trial('boolean_cap',shape(bound=True),'NATIVE_NAMED_LIMIT_REQUIRED')
trial('zero_instances',shape({'barrier':{**group(active),'S':0}}),'NATIVE_NAMED_WINDOW_MEMBERS')
for owner in active:
    rest=set(active)-{owner}
    changed=deepcopy(chosen)
    del changed[owner]
    code='POSITIVE_MANAGER_NAMED_REGISTRATION_WINDOW' if owner in active[:3] else 'NATIVE_ACTIVE_ROLE_BYTES'
    trial('missing_'+owner,shape({'short':group(rest)},alloc=changed),code)
    trial('invalid_'+owner,shape(alloc={**chosen,owner:True}),'NATIVE_NAMED_OWNER_BOUNDS_REQUIRED')
    if owner in new['guard_floors']:
        trial('one_under_'+owner,shape(alloc={**chosen,owner:chosen[owner]-1}),'NATIVE_ACTIVE_ROLE_BYTES')
        trial('duplicate_count_'+owner,shape({'barrier':{**group(active),owner:2}}),'POSITIVE_MANAGER_NAMED_JOINT_CAPACITY')
    trial('detached_'+owner,shape({'rest':group(rest),'one':{owner:1}}),
          'POSITIVE_MANAGER_NAMED_REGISTRATION_WINDOW' if owner in active[:3] else 'NATIVE_ACTIVE_BARRIER_WINDOW')
for name in new['build_pins']:
    example=shape()
    row,=[r for r in example['protected_role_objects'] if r['role']==name]
    row['sha256']='0'*64
    trial('wrong_program_'+name,example,'NATIVE_ACTIVE_BUILD_BINDING')
    example['protected_role_objects'].remove(row)
    trial('missing_program_'+name,example,'NATIVE_ACTIVE_BUILD_BINDING')
duplicate=shape()
duplicate['protected_role_objects'].append(duplicate['protected_role_objects'][0].copy())
trial('duplicate_program',duplicate,'NATIVE_ACTIVE_BUILD_BINDING')
# A covering family may contain every ten-member subset and still omit the common point.
proper={name:group(r for r in active if r!=name) for name in active}
trial('all_proper_maximal',shape(proper),'NATIVE_ACTIVE_BARRIER_WINDOW')
separate=Counter();old_accepted=0
for mask in range(1,1<<(len(active)-1)):
    left={active[i+1] for i in range(len(active)-1) if mask & (1<<i)}
    partition={'left':group(left),'right':group(set(active)-left)}
    c=shape(partition)
    result=same(c)
    assert result in ('NATIVE_ACTIVE_BARRIER_WINDOW','POSITIVE_MANAGER_NAMED_REGISTRATION_WINDOW')
    separate[result]+=1
    try:old_impl.require_current_native_named_reservation(c)
    except ValueError:pass
    else:old_accepted+=1
assert sum(separate.values())==1023 and old_accepted==31
extra={**chosen,'extra_reader':4}
w={**together,'tail':{'extra_reader':2}}
ok=same(shape(w,combined,extra))
assert ok['named_bytes_by_window']=={'barrier':combined,'tail':8}
trial('unpriced_tail',shape(alloc=extra),'NATIVE_NAMED_OWNER_WINDOW_MISSING')
# Only the reject path of bind_manager_plan, before it needs any live handles.
bind_env={'json':json,'Path':Path,'sha256':sha256}
src=ast.parse(read(staged_late))
pieces=[r for r in src.body if getattr(r,'name',None) in ('unique_members','require','bind_manager_plan') or
        isinstance(r,ast.Assign) and any(getattr(k,'id',None)=='PLAN_CAP' for k in r.targets)]
assert len(pieces)==4
exec(compile(ast.Module(body=pieces,type_ignores=[]),staged_late['path'],'exec'),bind_env)
raw=read(selection['unapproved_base'])
first=expect_refused(lambda _:bind_env['bind_manager_plan'](None,None,None,raw,digest(raw),None,None,None,None),None,'LATE_PLAN_EXISTING_DISPATCH_SCOPE')
assert not inactive['dispatch_enabled']
sizes={}
for label,row in new['components'].items():
    entries={key:dict(bytes=row[key]['bytes'],chunks_if_64KiB=(row[key]['bytes']+65535)//65536) for key in ('local','prior','last_published')}
    assert entries['prior']['chunks_if_64KiB']==entries['local']['chunks_if_64KiB']==entries['last_published']['chunks_if_64KiB']
    sizes[label]=dict(widths=entries,delta_selected_once=row['local']['bytes']-row['prior']['bytes'])
observed=a['native_V1252_to_V1254_joint_clock_and_control_width']['independent']
cost=doc(observed)
assert cost['actual']==a['native_V1252_to_V1254_joint_clock_and_control_width']['actual']
case_changes=sum(x['delta_selected_once'] for x in sizes.values())
sensitivity=dict(previous_manager_work_requests=cost['owners']['manager']['charged']['work_read_bytes'],
   if_prior_worktree_and_binder_both_substituted_once=cost['owners']['manager']['charged']['work_read_bytes']+case_changes,
   two_file_delta=case_changes,previous_shared_clock=cost['shared_clock'],
   previous_conditional_room=cost['selected_clock_projection']['conditional_room_after_one_refusal_check'])
summary=dict(schema='g2-v1288-active-named-window-controls/1',anchor=ledger,case=case_ref,binder_and_manager=staged,previous_scope=observed,
    state='BOTH_CANDIDATE_SECTIONS_REFUSE_SPLIT_AND_MATCH_BOUNDS',examples=cases,exact=exact,additional_window=ok,
    previous_acceptances_at_generous_limit=old_accepted,two_set_splits=separate,draft_first_refusal=first,read_widths=sizes,
    selected_request_substitution=sensitivity,formal_approvals_created=0,formal_native_starts=0,formal_native_remaining=1,
    formal_dispatch_allowed=False,protected_writes=0,role_starts=0,formal_actual_overrun='UNKNOWN',
    limitations=['Section arithmetic and original unsigned refusal only. No complete dispatch acceptance or actual authority/peers.',
    'The 11-owner set is a single selected barrier path. Extra participants must still be declared and assigned to their actual windows. A program digest does not prove a live mapping.',
    'The requested width substitution assumes one full read each, matching the two compared V1252 inputs. Other owners and further reads are not counted. Guard execution cost and full attempt bounds remain open.'])
dest=HERE/'gate_results.json'
data=encode(summary)
if dest.exists():assert dest.read_bytes()==data
else:create(dest,data)
print(json.dumps([ref(dest,data),ref(Path(__file__),Path(__file__).read_bytes()),len(cases),old_accepted,separate,sensitivity]))
