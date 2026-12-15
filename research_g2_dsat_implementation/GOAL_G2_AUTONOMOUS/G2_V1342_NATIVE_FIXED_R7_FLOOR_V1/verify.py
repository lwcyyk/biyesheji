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
ledger=checked(ROOT/"G2_V1341_PARTIAL_LEDGER_V1.json","cb401ec5f18e4f5cb0b2e05f1adc38254cc4d59ba57a9a069c7fe2ae05891a2a")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1341'
assert prior['acceptance']['sha256']=='6dcaf700379374127a814a06d3dcb764ac574e29824ca300e5e9fd7518601c92'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

if not __debug__:raise RuntimeError('assertions required')
import ast
import threading
from copy import deepcopy
from types import SimpleNamespace as NS
def node(src,key):
    return next(t for t in ast.parse(src).body if getattr(t,'name',None)==key)
def subset(src,names,environment):
    defs=[node(src,k) for k in names]
    exec(compile(ast.Module(defs,type_ignores=[]),'<local arithmetic and serializers>','exec',dont_inherit=True),environment)
    return NS(**{k:environment[k] for k in names})
def directions(file):
    return read(file).decode('utf8')
def literal(src,name):
    return ast.literal_eval(next(t.value for t in ast.parse(src).body if isinstance(t,ast.Assign) and getattr(t.targets[0],'id',None)==name))
def plain(info):
    env={'__name__':'_read_only_admission','__file__':info['path']}
    exec(compile(read(info),info['path'],'exec',dont_inherit=True),env)
    return NS(**{k:v for k,v in env.items() if not k.startswith('__')})
def write_once(p,data):
    if p.exists():assert p.read_bytes()==data
    else:create(p,data)
    return ref(p,data)
scope=checked(ROOT/'G2_V1342_NATIVE_FIXED_R7_FLOOR_V1'/'SCOPE.md','410a92022d9807ac5f94e00b8cc205deaa60bd7fa3aeba5a8526aa17f2e909ee')
current=a['V1332_V1334_current_routes_and_R47_inputs']
route=doc(current['native_route']);plan_ref=current['native_draft'];plan=doc(plan_ref)
assert current['native_route']['sha256']=='f4f922f30f3b031300323c2eadff06889da015f1499b1d8b5ef1f7f991d0b7ef'
assert route['unapproved_base']==plan_ref and not plan['dispatch_enabled']
assert plan['formal_approved_resources']==a['formal_approved_resources']
assert route['new_publication']==a['V1330_V1331_actual_combined_publications']['independent']
published=doc(route['new_publication'])
assert published['publications']['V1324']['reader_state']=='PASS_INDEPENDENT_READBACK_NATIVE_V1317_CHECKPOINT_FOUR_SOURCES_ONLY'
units=route['selected_components']
for key in ('Observer','PositiveDriver','PositiveManager','LateManagerPlan'):
    assert units[key]==published['objects'][key] and units[key]['readback_state']=='PASS'
    read(units[key])
binder_ref=units['LateManagerPlan'];manager_ref=units['PositiveManager']
assert manager_ref['sha256']=='98acc2c607057edf5e7310fc55124ed4dc033dbe96561b3fd7186a113c5c250f'
assert binder_ref['sha256']=='0a6be689347c119330fc152c07ebacf561835c5c2ecc09c53385bd98fd62d7cc'
binder=plain(binder_ref);manager=directions(manager_ref);observer=directions(units['Observer'])
driver=directions(units['PositiveDriver']);sdk=directions(units['WindowsHostSDK'])
guard_src=directions(binder_ref)
stage_ref=a['native_V1283_to_V1285_simultaneous_P14_source_views']['inputs']
stage=doc(stage_ref)
cc_ref=stage['CC01']
cc=doc(cc_ref)
p_ref=stage['P14']
assert p_ref==next(z for z in plan['protected_role_objects'] if z['role']=='P')
p=read(p_ref)
canonical=subset(p,['canonical'],dict(json=json)).canonical
assert cc_ref['sha256']=='073acf19fef7ea98ae655cb0ff191597bdeddb13fce8c3bafda92b22eefe9824'
assert cc['user_decision_received'] and cc['CC01_USER_DECISION']=='APPROVE' and cc['CC01_PRINCIPLE_OR_CONTRACT_APPROVED']
ev,=cc['approval_events']
assert ev['event_id']=='R61-CC01-APPROVE-001' and ev['decision']=='APPROVE'
assert digest(canonical(ev))==cc['user_decision_evidence']['event_sha256']=='0b426a74ccdff8a88c163d082afbac9100eb4861d44821f98a55feb5ace45ecd'
request=doc(ev['R60_request'])
claim,=[x for x in request['approval_items'] if x['id']=='CC01']
assert digest(canonical(claim['profile_core']))==ev['profile_sha256']==claim['profile_core_SHA256']
assert ev['profile_sha256']=='8a9b24926932669336e5a12f6c2e6886784842904646aaf4f7a72bc4ef5f4895'
assert json.loads(cc['review_object']['CC01_verbatim'])==claim
global_cap=claim['profile_core']['global_evidence_bytes_unchanged']
reservation=claim['profile_core']['A_package_envelope_proposal']
marginal=global_cap-reservation
assert (global_cap,reservation,marginal)==(2097152,655360,1441792)
assert marginal==claim['profile']['other_Producer_reserve_proposal']
assert literal(p,'MAX_EVIDENCE_BYTES')==global_cap
assert b'profile["A_package_envelope_proposal"] + other_artifact_caps' in p
old_ref=a['native_V1320_V1321_authority_tail_and_rebound_widths']['pricing']
old=doc(old_ref)
assert old['reference_line']==marginal and old['joint']['capacity_bytes']==3369067
assert old['conditional_gap']==1927275
def refuse(fn,expected):
    try:fn()
    except ValueError as exc:assert str(exc)==expected,(str(exc),expected)
    else:raise AssertionError(expected)
    return expected
def refusal_unapproved(module,rec):
    return refuse(lambda:module.bind_manager_plan(None,None,None,read(rec),rec['sha256'],None,None,None,None),'LATE_PLAN_EXISTING_DISPATCH_SCOPE')

# Proof only uses unconditional predicates. Omit startup records, all of the
# control payloads, P post-lock files and the remaining groups for a relaxation.
C=binder.MANAGER_TERMINAL_RECORD_CAP
R=binder.MANAGER_RAW_STREAM_RESERVE
A=binder.AUTHORITY_AND_MANAGER_KNOWN_OUTER_RESERVE
receipt_cap=literal(read(units['AuthorityReceiptSeal']),'RECORD_CAP')
assert (C,R,A)==(524288,40960,589825) and A==2*receipt_cap+C+1
assert 'require(len(raw)<=512*1024' in manager
assert 'stdout_capture.pipe, 32768, events=True' in manager and 'stderr_capture.pipe, 8192' in manager
assert 'len(raw)<=32768' in driver
assert set(binder.BH_NONLOCAL_GROUPS)==set(old['nonlocal_groups'])
core=2*C+R
def budgets(m,o,u=C):
    ledger_limits=dict(R7=dict(retained_bytes=m),R2=dict(owners=dict(manager=dict(write_bytes=m+1))))
    local=dict(R7=dict(retained_bytes=o))
    return dict(manager_limits=ledger_limits,r7_manager_unknown_reserve_bytes=u),local
def control(m,u=C):binder.require_manager_receipt_reservation(budgets(m,0,u)[0])
def joint(total,m=core,o=0,external=A,slots=None):
    groups=dict.fromkeys(binder.BH_NONLOCAL_GROUPS,0)
    groups['authority_and_outer_records']=external
    if slots is not None:groups.update(slots)
    params,local=budgets(m,o)
    return binder.require_native_joint_bh(dict(joint_retained_bytes=total,nonlocal_retained_bytes=groups),
        params['manager_limits'],local)
fn=node(guard_src,'bind_manager_plan')
checks=[ast.unparse(n.func) for n in ast.walk(fn) if isinstance(n,ast.Call)]
assert all(x in checks for x in ('require_native_joint_bh','require_manager_receipt_reservation','require_manager_precreate_receipt_reservation'))
assert 'retained - unknown >= ordinary_floor' in guard_src and 'MANAGER_TERMINAL_RECORD_CAP <= unknown <= retained' in guard_src
assert 'outer >= AUTHORITY_AND_MANAGER_KNOWN_OUTER_RESERVE' in guard_src
assert 'type(width) is not int or width < 0' in guard_src and 'type(width) is not int or width < 0' in ast.get_source_segment(guard_src,node(guard_src,'retention_proof'))
assert 'reserved = fixed + sum(owners.values())' in guard_src and 'reserved <= capacity' in guard_src
assert 'sum(widths.values()) + MANAGER_RAW_STREAM_RESERVE + MANAGER_TERMINAL_RECORD_CAP' in guard_src
assert binder.local_retention({'R7':{'retained_bytes':0}})==0
required=core+A
control(core)
exact=joint(required)
assert exact['remaining_bytes']==0 and required-marginal==237569
test=dict(unknown=refuse(lambda:control(core,C-1),'LATE_PLAN_MANAGER_UNKNOWN_RECEIPT_RESERVE'),
          ordinary=refuse(lambda:control(core-1),'LATE_PLAN_MANAGER_ORDINARY_RECEIPT_RESERVE'),
          outer=refuse(lambda:joint(required,external=A-1),'LATE_PLAN_KNOWN_AUTHORITY_AND_MANAGER_OUTER_RESERVE'),
          minus_one=refuse(lambda:joint(required-1),'NATIVE_BH_JOINT_CAPACITY'),
          historical=refuse(lambda:joint(marginal),'NATIVE_BH_JOINT_CAPACITY'),
          draft=refusal_unapproved(binder,plan_ref))
Observer=plain(units['Observer']).R7ObserverReservation
F=sum(Observer.FAILURE_CAPS.values())
assert F==65536 and Observer(F).snapshot()['normal_limit']==0
test['observer']=refuse(lambda:Observer(F-1),'OBSERVER_R7_FAILURE_RESERVE')
with_observer=joint(required+F,o=F)
assert with_observer['remaining_bytes']==0
# Probe all distinct nonlocal groups and both local ledgers. No negative offsets.
failed_offsets={}
for k in binder.BH_NONLOCAL_GROUPS:
    code='LATE_PLAN_KNOWN_AUTHORITY_AND_MANAGER_OUTER_RESERVE' if k=='authority_and_outer_records' else 'NATIVE_BH_FIXED_SLOT_REQUIRED'
    failed_offsets[k]=refuse(lambda:joint(required,slots={k:-1}),code)
test['zero_startup_is_relaxed']=refuse(lambda:joint(marginal,o=F),'NATIVE_BH_JOINT_CAPACITY')
# A caller cannot fix the conflict merely by transferring capacity from
# UNKNOWN to ordinary, or vice versa. Check every byte redistribution.
split_states={}
for m in (core-1,core):
    # Solve the interval and check the edges with the original method.
    allowed_hi=m-(R+C)
    count=max(0,allowed_hi-C+1)
    split_states[str(m)]=dict(min_unknown=C,max_unknown=allowed_hi,integer_solutions=count)
    for u in (C-1,C,C+1,allowed_hi,allowed_hi+1):
        if u<C:refuse(lambda:control(m,u),'LATE_PLAN_MANAGER_UNKNOWN_RECEIPT_RESERVE')
        elif u>allowed_hi:refuse(lambda:control(m,u),'LATE_PLAN_MANAGER_ORDINARY_RECEIPT_RESERVE')
        else:control(m,u)
assert required==1679361 and core==1089536 and required+F==1744897
# Current driver row under the actual rebound source, still unsigned.
endpoint=r'\\.\pipe\g2-native-commit-v684-'+'b'*32
assert plain(units['AuthorityRegistration']).valid_witness_endpoint(endpoint)
widths=[]
for digits in range(1,7):
    parts=dict(driver=plan['driver'],run_directory=str(ROOT/('G2_NATIVE_FORMAL_ATTEMPT_'+'9'*digits)),
               issuer_formal_contract=deepcopy(plan['issuer_formal_contract']))
    assert parts['issuer_formal_contract']['formal_resources_approved'] is False
    x=binder.manager_precreate_receipt_widths(parts,endpoint)
    widths.append(x)
    refuse(lambda:binder.require_manager_precreate_receipt_reservation({**parts,**budgets(core,F)[0]},endpoint),
        'LATE_PLAN_MANAGER_PRECREATE_RECEIPT_RESERVE')
assert all(q['observer.bootstrap.recipe.json']==4096 and q['bootstrap.frame.metadata.json']==1106 for q in widths)
assert widths[-1]['management.create.intent.json']==477
minimum_fields=4096+1106+min(q['management.create.intent.json'] for q in widths)
# Only count these three known startup files. Omit the contract completely.
selected_low=required+F+minimum_fields
previous_scenario=joint(old['joint']['capacity_bytes'],old['manager_file_envelope'],old['observer_file_envelope'],slots=old['nonlocal_groups'])
assert previous_scenario==old['joint']
def seal(name,obj):
    output=HERE/name
    raw=encode(obj)
    if output.exists():assert output.read_bytes()==raw
    else:create(output,raw)
    print(json.dumps(ref(output,raw)))

record=dict(schema='g2-v1342-cc01-installed-necessary-r7/1',anchor=ledger,scope=scope,
    state='NO_NONNEGATIVE_ASSIGNMENT_AT_CC01_BH_WITH_INSTALLED_V1296',
    verifier=ref(Path(__file__),Path(__file__).read_bytes()),source_route=current['native_route'],
    installed=dict(Manager=manager_ref,Binder=binder_ref,Observer=units['Observer'],AuthoritySeal=units['AuthorityReceiptSeal'],P=p_ref),
    issuance=route['new_publication'],decision=cc_ref,request=ev['R60_request'],policy=plan_ref,comparison=old_ref,
    contract=dict(global_limit=global_cap,A=reservation,B_H=marginal),manager=dict(raw=R,record=C,unknown=C,mandatory=core),
    authority_minimum=A,relaxed_required=required,relaxed_gap=required-marginal,
    zero_more_allocations=exact,observer_failure_minimum=F,including_observer_reserve=with_observer,
    isolated_actual_driver_shapes=widths,current_three_precreate_terms=minimum_fields,
    current_shape_floor_excluding_contract=selected_low,current_shape_gap=selected_low-marginal,
    rejections=test,negative_offsets=failed_offsets,split_boundaries=split_states,
    earlier_conditional_scenario=previous_scenario,
    limits=['The contradiction uses the CC01 B-H allowance and the mandatory joint retention checks. The binder by itself does not encode an absolute physical quota of 1441792.',
          'Allowing zeros for every other reserve and dropping startup checks is a relaxation. Even that relaxation is infeasible. Its boundary is not a proposed release value.',
          'The deployed driver shape fixes three precreate widths. Its actual contract fields and all other producers must still be covered.',
          'No statement about physical overrun. No real execution, approval, publication or authority lookup.'],
    actual_formal_overrun='UNKNOWN',formal_dispatch_allowed=False,formal_approved_resources=a['formal_approved_resources'],
    formal_native_starts=0,formal_native_remaining=1,formal_R56='NOT_RUN',formal_28_54='NOT_RUN',role_starts=0,protected_writes=0)
seal('minimum.json',record)
