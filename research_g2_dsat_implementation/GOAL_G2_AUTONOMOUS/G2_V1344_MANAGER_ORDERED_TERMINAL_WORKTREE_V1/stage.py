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

import difflib
def once(txt,before,after):
    assert txt.count(before)==1,before
    return txt.replace(before,after,1)
selector="# Optional protocol for this pair of sources. Older plans keep independent slots.\nORDERED_TERMINAL_PROFILE = \"g2-manager-ordered-terminal-v1\"\nORDERED_TERMINAL_CAP = 524288\nPOST_RESULT_UNKNOWN_CAP = 269\n\n\ndef ordered_terminal_mode(candidate):\n    if \"r7_manager_terminal_accounting\" not in candidate:\n        return False\n    selector = candidate[\"r7_manager_terminal_accounting\"]\n    maximum = candidate.get(\"r7_manager_unknown_reserve_bytes\")\n    require(type(selector) is str and selector == ORDERED_TERMINAL_PROFILE,\n            \"TERMINAL_ACCOUNTING_PROFILE_REQUIRED\")\n    require(type(maximum) is int and maximum == ORDERED_TERMINAL_CAP,\n            \"TERMINAL_EARLY_UNKNOWN_CAP\")\n    return True\n\n"
new_retention="class OrderedManagerRetention(ManagerRetention):\n    \"\"\"Reserve a full first terminal file and the complete post-result failure record.\"\"\"\n    def __init__(self, maximum, unknown_reserve):\n        super().__init__(maximum, unknown_reserve)\n        require(unknown_reserve == ORDERED_TERMINAL_CAP and\n                maximum >= ORDERED_TERMINAL_CAP + POST_RESULT_UNKNOWN_CAP,\n                'ORDERED_TERMINAL_RETENTION_SIZE')\n\n    def charge(self, path, width):\n        require(type(width) is int and width >= 0, 'ORDERED_TERMINAL_WIDTH')\n        name = path.name.casefold()\n        with self.lock:\n            require(name not in self.claimed, 'MANAGEMENT_R7_PATH_ONCE')\n            require('management.unknown.json' not in self.claimed, 'ORDERED_AFTER_UNKNOWN')\n            result_claimed = 'management.result.json' in self.claimed\n            if name == 'management.unknown.json':\n                bound = POST_RESULT_UNKNOWN_CAP if result_claimed else self.unknown_reserve\n                require(width <= bound, 'MANAGEMENT_R7_UNKNOWN_WIDTH')\n                require(self.normal + width <= self.maximum, 'MANAGEMENT_R7_RETENTION_LIMIT')\n                self.unknown = width\n            else:\n                require(not result_claimed, 'ORDERED_AFTER_RESULT')\n                if name == 'management.result.json':\n                    require(width <= ORDERED_TERMINAL_CAP, 'ORDERED_RESULT_WIDTH')\n                    reserve = POST_RESULT_UNKNOWN_CAP\n                else:\n                    reserve = ORDERED_TERMINAL_CAP + POST_RESULT_UNKNOWN_CAP\n                require(self.normal + width <= self.maximum - reserve, 'MANAGEMENT_R7_RETENTION_LIMIT')\n                self.normal += width\n            # The claim precedes the first file operation. It survives all later exceptions.\n            self.claimed.add(name)\n\n\ndef manager_retention_for_plan(candidate, maximum):\n    cls = OrderedManagerRetention if ordered_terminal_mode(candidate) else ManagerRetention\n    return cls(maximum, candidate.get('r7_manager_unknown_reserve_bytes'))\n\n"
m=once(manager,'manager_retention=None\n',selector+new_retention+'manager_retention=None\n')
m=once(m,"    manager_retention=ManagerRetention(api.budget.limits['R7']['retained_bytes'],\n                                       plan.get('r7_manager_unknown_reserve_bytes'))",
       "    manager_retention=manager_retention_for_plan(plan, api.budget.limits['R7']['retained_bytes'])")
manager_sha=digest(m.encode())
b=once(guard_src,'def require_manager_receipt_reservation(plan):',selector+'ORDERED_MANAGER_SHA256 = '+repr(manager_sha)+'\n'+"""
def manager_ordinary_reserve(plan):
    if ordered_terminal_mode(plan):
        require(MANAGER_TERMINAL_RECORD_CAP == ORDERED_TERMINAL_CAP, "TERMINAL_CAP_BINDING")
        require(plan.get("r7_ordered_manager_sha256") == ORDERED_MANAGER_SHA256,
                "TERMINAL_MANAGER_SOURCE_BINDING")
        return POST_RESULT_UNKNOWN_CAP
    return plan["r7_manager_unknown_reserve_bytes"]


def require_manager_receipt_reservation(plan):""")
b=once(b,'    require(retained - unknown >= ordinary_floor,',
       '    require(retained - manager_ordinary_reserve(plan) >= ordinary_floor,')
b=once(b,'    ordinary = local_retention(plan["manager_limits"]) - plan["r7_manager_unknown_reserve_bytes"]',
       '    ordinary = local_retention(plan["manager_limits"]) - manager_ordinary_reserve(plan)')
new_names={'PositiveManager':'management_host.positive_candidate_v1344.py','LateManagerPlan':'late_bound_manager_plan_v1344.py'}
spec={'PositiveManager':(manager_ref,manager,m),'LateManagerPlan':(binder_ref,guard_src,b)}
for key,(original,before,after) in spec.items():
    compile(after,new_names[key],'exec',dont_inherit=True)
    def definitions(s):
        return {u.name:ast.dump(u) for u in ast.parse(s).body if isinstance(u,(ast.FunctionDef,ast.ClassDef))}
    prior_methods,fresh_methods=definitions(before),definitions(after)
    assert set(prior_methods)<=set(fresh_methods)
    actual={k for k in prior_methods if prior_methods[k]!=fresh_methods[k]}
    assert actual==({'run_positive_manager'} if key=='PositiveManager' else
                    {'require_manager_receipt_reservation','require_manager_precreate_receipt_reservation'})
    assert literal(after,'ORDERED_TERMINAL_CAP')==C and literal(after,'POST_RESULT_UNKNOWN_CAP')==K
    assert not (Path(original['path']).parent/new_names[key]).exists()
assert ast.dump(node(m,'ordered_terminal_mode'))==ast.dump(node(b,'ordered_terminal_mode'))
assert ast.dump(node(manager,'ManagerRetention'))==ast.dump(node(m,'ManagerRetention'))
assert ast.dump(node(manager,'retained_report'))==ast.dump(node(m,'retained_report'))
assert ast.dump(node(manager,'record'))==ast.dump(node(m,'record'))
assert ast.dump(node(guard_src,'bind_manager_plan'))==ast.dump(node(b,'bind_manager_plan'))
for k in ('require_native_joint_bh','require_manager_transport_reservation','require_observer_reservation','require_current_native_named_reservation','terminal_window_bound','require_issuer_tail_room'):
    assert ast.dump(node(guard_src,k))==ast.dump(node(b,k))
post_nodes,new_sites=check_routes(m)
assert [ast.dump(h) for h in post_nodes]==[ast.dump(h) for h in body_nodes]
assert 'r7_manager_terminal_accounting' not in plan
assert len(m.encode())<=131072 and len(b.encode())<=32768
patch=''.join(''.join(difflib.unified_diff(x.splitlines(True),y.splitlines(True),Path(original['path']).name,new_names[k],n=2))
               for k,(original,x,y) in spec.items())
def seal(name,obj):
    output=HERE/name
    raw=encode(obj)
    if output.exists():assert output.read_bytes()==raw
    else:create(output,raw)
    print(json.dumps(ref(output,raw)))

result={}
for key,(pre,before,after) in spec.items():
    target=Path(pre['path']).parent/new_names[key]
    result[key]=dict(previous=pre,local=write_once(HERE/new_names[key],after.encode()),
        future_path=str(target),future_identity=None,additional_source_bytes=len(after.encode())-len(before.encode()))
candidate=plain(result['LateManagerPlan']['local'])
assert candidate.ORDERED_MANAGER_SHA256==result['PositiveManager']['local']['sha256']==manager_sha
assert not candidate.ordered_terminal_mode(plan)
no=refusal_unapproved(candidate,plan_ref)
witness=dict(schema='g2-v1344-manager-ordered-terminal-worktree/1',anchor=ledger,scope=separation,
    method_proof=proof_ref,floor=hard_ref,previous_route=current['native_route'],components=result,
    builder=ref(Path(__file__),Path(__file__).read_bytes()),diff=write_once(HERE/'ordered.patch',patch.encode()),
    state='WORKSPACE_ONLY_NO_SELECTED_PROFILE_NO_PUBLICATION',original_draft_refusal=no,
    unchanged_main_finish=new_sites,current_plan_selects_ordered=False,optional_profile=candidate.ORDERED_TERMINAL_PROFILE,
    mandatory_manager_sha=manager_sha,independent_each=C,after_result=K,
    limits=['Only the compiler and isolated gates ran. Previous plan absent the explicit field retains independent reserves.',
            'The ordered case needs an explicit future authenticated plan selection, exact source digest, real manager load qualification and matching protected originals.',
            'No official resource or CC01 value has changed. Readback, full branch coverage and actual outside release remain necessary.'],
    formal_native_starts=0,formal_native_remaining=1,protected_writes=0,formal_dispatch_allowed=False,
    formal_approved_resources=a['formal_approved_resources'],role_starts=0,protected_published=False,actual_formal_overrun='UNKNOWN')
seal('candidate.json',witness)
