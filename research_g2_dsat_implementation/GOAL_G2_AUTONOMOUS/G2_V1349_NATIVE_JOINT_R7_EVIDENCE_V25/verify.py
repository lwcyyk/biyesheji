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

import itertools
from collections import Counter
hard_ref=checked(ROOT/'G2_V1342_NATIVE_FIXED_R7_FLOOR_V1'/'minimum.json','23f80621a49f0fbfef25059570daff4791408bac3029f8e934e08b1d9d8936bf')
hard=doc(hard_ref)
assert hard['anchor']==ledger and hard['installed']['Manager']==manager_ref and hard['installed']['Binder']==binder_ref
read(hard['verifier'])
assert hard['relaxed_required']==1679361 and hard['relaxed_gap']==237569
separation=checked(ROOT/'G2_V1343_MANAGER_TERMINAL_RECORD_BOUNDS_V1'/'SCOPE.md','4cf6eb86d071c2c69f56817d2828ba0597f46368c57d7d5e7e01e34480a2ea4c')
legacy_ref=a['native_V1169_V1170_conditional_finalization_cost']['result_readback']
assert legacy_ref['sha256']=='2b47cd0f612e653ecd93445509ece515860627040feef3fd4a8a5d700daf36e7'
previous_shape=doc(legacy_ref)
C=binder.MANAGER_TERMINAL_RECORD_CAP
U='management.unknown.json'
F='management.result.json'
reasons=('MANAGEMENT_FINAL_RECORD_UNCONFIRMED','MANAGEMENT_FINAL_GUARD_CLOSE_UNCONFIRMED')
def check_routes(src):
    caller=node(src,'run_positive_manager')
    inside=next(n for n in caller.body if isinstance(n,ast.FunctionDef) and n.name=='retain_with_streams')
    final_try=next(q for q in caller.body if isinstance(q,ast.Try) and any(isinstance(t,ast.Constant) and t.value==F for t in ast.walk(q)))
    start_at=caller.body.index(final_try)-1
    label=caller.body[start_at]
    assert isinstance(label,ast.Assign) and ast.literal_eval(label.value)==reasons[0]
    assert ast.literal_eval(final_try.body[1].value)==reasons[1]
    assert final_try.handlers[0].name=='error' and isinstance(final_try.handlers[0].body[-1],ast.Return)
    uses={}
    for t in ast.walk(ast.parse(src)):
        if isinstance(t,ast.Call) and ast.unparse(t.func) in ('retain_with_streams','retained_report','record'):
            uses.setdefault(ast.unparse(t.func),[]).append(t.lineno)
    assert len(uses['retained_report'])==2
    assert min(uses['retained_report'])==inside.body[-1].lineno and isinstance(inside.body[-1],ast.Return)
    assert max(uses['retained_report'])==final_try.handlers[0].body[-1].lineno
    early=[t for t in ast.walk(caller) if isinstance(t,ast.Return) and isinstance(t.value,ast.Call)
         and ast.unparse(t.value.func)=='retain_with_streams']
    assert len(early)==len(uses['retain_with_streams'])==8 and all(x.lineno<label.lineno for x in early)
    assert max(uses['record'])==final_try.body[0].body[0].lineno
    for key in (F,U):
        assert sum(isinstance(t,ast.Constant) and t.value==key for t in ast.walk(caller))==(1 if key==F else 0)
    assert sum(isinstance(t,ast.Constant) and t.value==U for t in ast.walk(node(src,'retained_report')))==1
    assert not any(t.lineno>final_try.end_lineno for t in ast.walk(caller) if isinstance(t,ast.Call) and ast.unparse(t.func) in ('record','persist_manager_file'))
    return caller.body[start_at:start_at+2],dict(first_calls=sorted(uses['retain_with_streams']),retain_calls=sorted(uses['retained_report']),
        record_calls=sorted(uses['record']),result_call=max(uses['record']),last_handler=final_try.handlers[0].body[-1].lineno)
body_nodes,source_map=check_routes(manager)
# The unreachable real retained wait is replaced by a sentinel. No process, file or permission operation.
class Captured(BaseException):pass
class WaitOnly:
    def wait(self):raise Captured()
def compact(value):
    return (json.dumps(value,ensure_ascii=True,indent=2)+'\n').encode('ascii')
def serializer(src,branch,formal,error):
    writes=[];notices=[]
    wrapper=ast.parse('def finish(result,directory_created,control_guard):\n    pass').body[0]
    wrapper.body=check_routes(src)[0] if src!=manager else body_nodes
    def save_file(path,raw,report_identity=False):
        assert raw==compact(json.loads(raw))
        writes.append((path.name,raw))
        if path.name==F and branch=='record':raise error
        return {'identity':'a'*48}
    def close(tail):
        assert tail and branch=='guard'
        raise error
    env=dict(threading=NS(Event=WaitOnly),json=json,sha256=sha256,Path=Path,DIRECTORY=Path('MODEL'),
             api=NS(budget=NS(snapshot=lambda:{},live_handles=0,retained=[])),
             print=lambda text,flush:notices.append(text),persist_manager_file=save_file)
    subset(src,('require','record','retained_report'),env)
    exec(compile(ast.fix_missing_locations(ast.Module([wrapper],type_ignores=[])),'<active-final-handler>','exec'),env)
    try:env['finish'](dict(formal_native_starts=formal),True,NS(close=close))
    except Captured:pass
    else:raise AssertionError('missing controlled retention')
    assert [x for x,_ in writes]==[F,U] and len(notices)==1
    saved=json.loads(writes[1][1]);assert saved['reason']==reasons[int(branch=='guard')]
    assert json.loads(notices[0])['archive']['record_returned'] is True
    return saved,writes[1][1]

proof_ref=checked(ROOT/'G2_V1343_MANAGER_TERMINAL_RECORD_BOUNDS_V1'/'finalization.json','75e920af2a24975c1014347d3f301070fd836bf49c7a6b8fb2ef94024e01a7d7')
protocol=doc(proof_ref)
read(protocol['program'])
assert protocol['anchor']==ledger and protocol['scope']==separation and protocol['producer']==manager_ref
assert protocol['post_result_bound']==269 and protocol['one_file_cap']==C and protocol['prior']==hard_ref
assert len(protocol['model'])==84 and protocol['calls']==source_map
K=protocol['post_result_bound']

controls_scope=checked(ROOT/'G2_V1345_MANAGER_TERMINAL_ORDER_CONTROLS_V1'/'SCOPE.md','948cdfb8cb091eae3d859c875a5b8d5cfb0f84a6741aea4070ef0d67536e28a6')
pair_ref=checked(ROOT/'G2_V1344_MANAGER_ORDERED_TERMINAL_WORKTREE_V1'/'candidate.json','b7c91c8c3dcd6133c59cf99828fe9ca3b2f33ec68ee773d43484e7e03641c83f')
pair=doc(pair_ref)
assert pair['anchor']==ledger and pair['method_proof']==proof_ref and not pair['protected_published']
assert pair['original_draft_refusal']=='LATE_PLAN_EXISTING_DISPATCH_SCOPE'
read(pair['builder']);read(pair['diff'])
m_ref=pair['components']['PositiveManager']['local'];b_ref=pair['components']['LateManagerPlan']['local']
candidate=directions(m_ref);bound=plain(b_ref)
assert m_ref['sha256']==pair['mandatory_manager_sha']==bound.ORDERED_MANAGER_SHA256
assert bound.POST_RESULT_UNKNOWN_CAP==K and bound.ORDERED_TERMINAL_CAP==C
assert all(t['future_identity'] is None for t in pair['components'].values())
assert refusal_unapproved(bound,plan_ref)=='LATE_PLAN_EXISTING_DISPATCH_SCOPE'
current_suffix,site_map=check_routes(candidate)
assert site_map==pair['unchanged_main_finish'] and [ast.dump(x) for x in current_suffix]==[ast.dump(x) for x in body_nodes]
for f in ('retained_report','record','persist_manager_file','archive_manager_failure_lanes','ManagerRetention'):
    assert ast.dump(node(manager,f))==ast.dump(node(candidate,f))
parts=old['precreate'].copy()
parts.update({'management.observer.stdout.raw':32768,'management.observer.stderr.raw':8192})
assert len(parts)==6 and sum(parts.values())==54831
leading=sum(parts.values());total=leading+C+K
config=dict(r7_manager_terminal_accounting=bound.ORDERED_TERMINAL_PROFILE,
            r7_ordered_manager_sha256=m_ref['sha256'],r7_manager_unknown_reserve_bytes=C)
assert total==579388 and total==old['manager_file_envelope']-protocol['difference']

report_ref=checked(ROOT/'G2_V1346_NATIVE_TERMINAL_RESERVE_RECONCILIATION_V1'/'independent.json','8f49e20333deb80290b03639512f278e9f81bfca65acb1edd832158221fcff15')
report=doc(report_ref)
p_lower_ref=checked(ROOT/'G2_V1347_P14_SUCCESS_CONTENT_LOWER_BOUND_V1'/'lower.json','383c3a12e098ba821c6fb7a4515ed7f1fe89ffb370f06521fa874c1c24428488')
p_lower=doc(p_lower_ref)
assert p_lower['ordered_evidence']==report_ref and report['pair']==pair_ref
assert p_lower['source']==p_ref and p_lower['anchor']==report['anchor']==ledger
read(p_lower['scope']);read(p_lower['verifier']);read(report['verifier'])
for x in report['inventory']:read(x)
basis933=checked(ROOT/'G2_V933_CC01_NATIVE_CURRENT_BH_RESERVATION_V1'/'selected_BH_reservation.unapproved.json','a977fcb55565b36b4b2a8bce9997ac5e6ab0a5d891db8383e7f6f11cfd922d3d')
s933=doc(basis933)
source1100=a['native_V1100_V1101_current_terminal_and_outer_reservations']['witness']
source1307=a['native_V1306_V1307_observer_local_retention_and_sdk_deduction']['independent']
record1100=doc(source1100);record1307=doc(source1307)
assert record1100['six_nonlocal_groups_in_current_selected_cap_scenario']==old['nonlocal_groups']
assert old['observer_file_envelope']==record1307['R7_selected'] and old['reference_line']==marginal
def seal(name,obj):
    output=HERE/name
    raw=encode(obj)
    if output.exists():assert output.read_bytes()==raw
    else:create(output,raw)
    print(json.dumps(ref(output,raw)))

import re
bound_ref=checked(ROOT/'G2_V1348_CURRENT_BH_FLOOR_AND_VERIFY_V1'/'joined_floor.json','e184fd914a5d7e4d069356fe9c00be55dec5308c9b0c31cf0037c0833e1f7f5b')
math=doc(bound_ref)
assert math['P14']==p_lower_ref and math['installed_floor']==hard_ref and math['controls']==report_ref
source=checked(HERE/'G2_NATIVE_JOINT_RESERVATION_V25.md','76d2967c33d77c0b63edb924490afb2c0b82840dadabe029d8712836a60886b2')
previous=a['thesis_V1340_release_and_origins']['paper']
trial=doc(report['test'])
refs=dict(V1342=hard_ref,V1343=proof_ref,V1344=pair_ref,V1345=report['test'],V1346=report_ref,V1347=p_lower_ref,
          V1348=bound_ref,decision=cc_ref,scope42=scope,scope43=separation,scope47=p_lower['scope'])
checks=dict(V1342=hard['verifier'],V1343=protocol['program'],V1344=pair['builder'],V1345=doc(trial['intent'])['caller'],
    V1346=report['verifier'],V1347=p_lower['verifier'],V1348=math['verifier'])
for x in (*refs.values(),*checks.values(),previous):read(x)
text=read(source).decode()
linked=[(HERE/z).resolve() for z in re.findall(r'\]\(([^)]+)\)',text)]
assert len(linked)==len(set(linked))==12 and set(linked)=={Path(x['path']) for x in (previous,*refs.values())}
for x in (hard,protocol,pair,trial,report,p_lower,math):
    assert x['anchor']==ledger and x['formal_native_starts']==x['protected_writes']==x['role_starts']==0
    assert x['formal_native_remaining']==1 and not x['formal_dispatch_allowed']
assert trial['ordinary_remaining']==0 and not pair['protected_published'] and len(protocol['model'])==84 and len(protocol['invalid_normalized'])==5
assert hard['relaxed_required']==1679361 and hard['relaxed_gap']==237569 and hard['current_shape_floor_excluding_contract']==1750571
for x in report['scenarios'].values():
    assert f"| {x['charged']:,} | {x['requested']:,} | {x['retained']:,} | {x['recorded_unknown']:,} |" in text
for x in p_lower['frame_content_floors']:
    assert f"| {x['prefix']} | {x['relay_depth']} | {x['outer_wire']:,} | {x['decoded']:,} |" in text
for key,n in math['selected_P_contents'].items():assert f'| {key} | {n:,} |' in text
for n in (global_cap,reservation,marginal,hard['relaxed_required'],hard['relaxed_gap'],hard['current_shape_floor_excluding_contract'],
      protocol['selected_if_order_and_width_enforced'],protocol['difference'],report['conditional_joint'],report['conditional_gap'],
      p_lower['remaining_after_relaxation'],p_lower['selected_floor'],p_lower['combined_separate_floor'],p_lower['gap']):
    assert f'{n:,}' in text,n
assert report['matrix_count']==64 and report['negative_count']==29
assert math['required_floor']['proof_gap']==p_lower['gap']==9449 and math['required_floor']['sum']==1451241
assert math['actual_formal_overrun']==report['actual_formal_overrun']==hard['actual_formal_overrun']=='UNKNOWN'
record=dict(schema='g2-v1349-admission-and-coexistence/1',anchor=ledger,refs=refs,checkers=checks,paper=source,
    verifier=ref(Path(__file__),Path(__file__).read_bytes()),links=len(linked),previous=previous,scope='Deterministic source, data and conditional arithmetic checks. Not a full qualification or observation of the formal run.',
    formal_dispatch_allowed=False,formal_native_starts=0,formal_native_remaining=1,goal_complete=False)
seal('evidence_index.json',record)
