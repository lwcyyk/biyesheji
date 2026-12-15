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

# Independent byte count: compact UTF-8 JSON with ASCII scalars and one trailing LF.
def length(value):
    if isinstance(value,dict):
        return 2+max(len(value)-1,0)+sum(length(k)+1+length(v) for k,v in value.items())
    if isinstance(value,list):
        return 2+max(len(value)-1,0)+sum(length(x) for x in value)
    if isinstance(value,str):
        assert value.isascii() and not any(ord(c)<32 or c in ('"',chr(92)) for c in value)
        return len(value)+2
    if type(value) is int:return len(str(value))
    if value is True:return 4
    raise ValueError('unsupported placeholder')
def min_row(role):
    return length(dict(api='ReadFile',sequence=1,role=role,returned=0,read_handle=0,
       cleanup=True,admitted_monotonic=0,returned_monotonic=0,last_error=0))
assert min_row('P')+1==148 and min_row('W_s')+1==150
def length_frame(role,event,body,sequence):
    x=dict(nonce='0'*64,policy_digest='0'*64,run_id=0,role=role,source_digest='0'*64,windows_build=10240,
        identity=dict(pid=0,creation_ticks=0,image=''),process_arch='AMD64',Python_version='',sequence=sequence,event=event,body={})
    return length(x)-2+body+1+4
def width_text(key,n):return 2+length(key)+1+2+n
def derive(extra):
    table=[]
    for role,event,n,hops in [('H_s','CHILD_SUSPENDED',35,0),('L_s','CHILD_SUSPENDED',35,1),
                              ('W_s','WORKER_READY',16,2),('H_s','HOST_BARRIER_LATCHED',35,0)]:
        body=2+length('native_prefix')+1+(2+n*min_row(role)+(n-1))
        if role=='W_s':body+=1+length('phase')+1+2+extra
        first=length_frame(role,event,body,1)
        seq=[first]
        for ix in range(hops):
            seq.append(length_frame('H_s' if ix==hops-1 else 'L_s','RELAY',width_text('wire_hex',2*seq[-1]),1))
        table.append(seq)
    wire=sum(r[-1] for r in table)
    decoded=sum(r[0]-4 for r in table)
    direct=35*(min_row('P')+1)
    return table,dict(zip(('stdout.raw','NATIVE_CALL_WITNESS.jsonl','PROCESS_AND_JOB_IDENTITIES.json','OWNERSHIP_LEDGER.json'),
                         (wire,wire*2+decoded+direct,decoded,wire*2+direct)))
frames,content=derive(0)
assert frames==[r['bytes_each_hop'] for r in p_lower['frame_content_floors']]
assert content==p_lower['selected_bytes']['components']
selected_min=sum(content.values())
assert selected_min==p_lower['selected_floor']==230363
for j in (1,2,16,255,4096):
    seq,grown=derive(j)
    assert seq[2][-1]-frames[2][-1]==4*j and sum(grown.values())-selected_min==22*j
# R7 grouping reconciliation, keyed by distinct producer destinations.
fixed=old['nonlocal_groups']
doc_lanes=s933['five_distinct_control_document_caps']
groups={
    'native_chain_receipts':s933['selected_receipt_caps'],
    'issuer_raw_and_trace':s933['issuer_distinct_retention_caps'],
    'keeper_raw':s933['keeper_conditional_caps'],
    'precommit_documents':{k:doc_lanes[k] for k in ('manifest.json','execution_plan.json','issuer_commit.json')},
    'independent_start_document':{'independent_start_approval.json':doc_lanes['independent_start_approval.json']},
    'authority_and_outer_records':record1100['current_caps_for_separate_group']}
assert {k:sum(v.values()) for k,v in groups.items()}==fixed
observer_slots=record1307['scoped_files']
assert observer_slots['issuer_birth_receipt.json']==doc_lanes['issuer_birth_receipt.json']
all_groups={**groups,'observer':observer_slots,'manager_first':parts}
distinct=[x.casefold() for slot in all_groups.values() for x in slot]
assert len(distinct)==len(set(distinct)) and not {k.casefold() for k in content}&set(distinct)
assert not {F,U}.intersection(distinct)
assert old['manager_file_envelope']==sum(parts.values())+2*C
assert report['conditional_local']==sum(parts.values())+C+K
assert sum(sum(row.values()) for row in all_groups.values())+C+K==report['conditional_joint']
assert sum(sum(row.values()) for row in all_groups.values())+C*2==old['joint']['capacity_bytes']
groups_at_floor=dict.fromkeys(fixed.keys(),0)
groups_at_floor['authority_and_outer_records']=hard['authority_minimum']
groups_at_floor['native_chain_receipts']=selected_min
# The group key is a numeric carrier only. The four P items remain separate in the physical inventory.
manager_min=bound.MANAGER_RAW_STREAM_RESERVE+C+K
obs_min=hard['observer_failure_minimum']
manager_limits=dict(R7=dict(retained_bytes=manager_min),R2=dict(owners=dict(manager=dict(write_bytes=manager_min+1))))
base_plan={**config,'manager_limits':manager_limits}
bound.require_manager_receipt_reservation(base_plan)
def test(value):
    return bound.require_native_joint_bh(dict(joint_retained_bytes=value,nonlocal_retained_bytes=groups_at_floor),
          manager_limits,dict(R7=dict(retained_bytes=obs_min)))
minimum=manager_min+obs_min+sum(groups_at_floor.values())
assert minimum==p_lower['combined_separate_floor']==1451241
assert test(minimum)['remaining_bytes']==0
tests={str(q):refuse(lambda:test(q),'NATIVE_BH_JOINT_CAPACITY') for q in (minimum-1,marginal)}
assert not (marginal>=minimum) and minimum-marginal==9449
# A sensitivity figure, not the actual cost or a valid upper certificate.
combined=report['conditional_joint']+selected_min
assert combined==3075411
def seal(name,obj):
    output=HERE/name
    raw=encode(obj)
    if output.exists():assert output.read_bytes()==raw
    else:create(output,raw)
    print(json.dumps(ref(output,raw)))

record=dict(schema='g2-v1348-conditional-ordered-joint-floor/1',anchor=ledger,
    verifier=ref(Path(__file__),Path(__file__).read_bytes()),installed_floor=hard_ref,order_proof=proof_ref,
    worktree=pair_ref,controls=report_ref,P14=p_lower_ref,baseline_groups=basis933,baseline_outer=source1100,
    baseline_observer=source1307,current_groups_ref=old_ref,rate_card=groups,
    state='ORDERED_RESERVE_ALONE_INSUFFICIENT_WITH_ADDITIVE_P14_FLOOR',
    minimum_frame_bytes=frames,selected_P_contents=content,selected_P_minimum=selected_min,verified_extra_sizes=[1,2,16,255,4096],
    required_floor=dict(ordered_manager_without_controls=manager_min,observer_failures=obs_min,
            authority_and_outer_minimum=hard['authority_minimum'],four_distinct_P_files=selected_min,
            sum=minimum,reference=marginal,proof_gap=minimum-marginal),
    checks=tests,previous_reservations_and_P_floor_only=combined,comparison_gap=combined-marginal,
    extra_condition='Separate reservations must cover the four P14 files in addition to the mandatory Manager, Observer and outer slots. Global allowance applies to this additive B-H scope.',
    limits=['A relaxation: drops every precreate file, other nonlocal receipts, all remaining P files and valid runtime approval inputs.',
         'Numerical group carrier for the four files only. The P14 files are absent from the previous 36 named non-terminal and external slots. None is the source lock.',
         'This is not a universal minimum over alternative lossless encodings or a claim about bytes emitted by a formal run.',
         'The mixed selected-value total is for comparison only. It is neither a lower nor an upper bound for a real execution.',
         'No selected plan change, protected publication, approval or role launch.'],
    formal_native_starts=0,formal_native_remaining=1,formal_dispatch_allowed=False,formal_R56='NOT_RUN',formal_28_54='NOT_RUN',
    formal_approved_resources=a['formal_approved_resources'],role_starts=0,protected_writes=0,actual_formal_overrun='UNKNOWN')
seal('joined_floor.json',record)
