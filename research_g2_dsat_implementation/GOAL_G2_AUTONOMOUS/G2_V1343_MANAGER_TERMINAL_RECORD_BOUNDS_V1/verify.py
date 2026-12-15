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
serializer_src='\n'.join(ast.get_source_segment(manager,node(manager,name)) for name in ('require','record','retained_report'))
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
    subset(serializer_src if src==manager else src,('require','record','retained_report'),env)
    exec(compile(ast.fix_missing_locations(ast.Module([wrapper],type_ignores=[])),'<active-final-handler>','exec'),env)
    try:env['finish'](dict(formal_native_starts=formal),True,NS(close=close))
    except Captured:pass
    else:raise AssertionError('missing controlled retention')
    assert [x for x,_ in writes]==[F,U] and len(notices)==1
    saved=json.loads(writes[1][1]);assert saved['reason']==reasons[int(branch=='guard')]
    assert json.loads(notices[0])['archive']['record_returned'] is True
    return saved,writes[1][1]

def os_case(code):
    issue=OSError(1,'control')
    issue.winerror=code
    return issue
domains=(None,0,1)
def sample_errors():
    return [ValueError('control'),RuntimeError('control'),OSError(),os_case(0),
            *[os_case(10**i) for i in range(1,10)],os_case(2**32-1)]
def analyze(src):
    rows=[]
    for branch,start,err in itertools.product(('record','guard'),domains,sample_errors()):
        value,raw=serializer(src,branch,start,err)
        inner=value['extra'];kind=inner['error_kind'];number=inner['native_error']
        assert inner['formal_native_starts']==value['formal_native_starts']==start
        assert kind==('OSError' if isinstance(err,OSError) else 'ValueError' if isinstance(err,ValueError) else 'Exception')
        assert number is None or type(number) is int and 0<=number<=2**32-1 and kind=='OSError'
        assert value==dict(state='UNKNOWN_RETAINED_NO_RETRY',reason=reasons[int(branch=='guard')],
            extra=dict(formal_native_starts=start,error_kind=kind,native_error=number),formal_native_starts=start,automatic_retries=0)
        rows.append(dict(branch=branch,starts=start,kind=kind,number=number,width=len(raw),sha256=digest(raw)))
    for branch in ('record','guard'):
        sub=[x for x in rows if x['branch']==branch and x['kind']=='OSError' and x['starts'] is None]
        assert {len(str(x['number'])) for x in sub if x['number'] is not None}==set(range(1,11))
        assert any(x['number'] is None for x in sub)
    return rows
rows=analyze(manager)
invalid=[]
for title,value in [('negative',-1),('over',2**32),('bool',True),('text','x'*140),('float',1.5)]:
    saved,raw=serializer(manager,'guard',value,os_case(value))
    assert saved['extra']['formal_native_starts'] is saved['extra']['native_error'] is None
    invalid.append(dict(test=title,width=len(raw)))
K=max(x['width'] for x in rows)
branches={k:max(x['width'] for x in rows if x['branch']==k) for k in ('record','guard')}
assert branches=={'record':264,'guard':269} and K==previous_shape['compact_guard_error_upper_bytes']==269
assert all(t['width']<=K for t in invalid)
# The old public producer accepts two independent full-width input objects.
def pad(width):
    x={'public_width_only':''}
    x['public_width_only']='x'*(width-len(compact(x)))
    assert len(compact(x))==width
    return x
def cap_sample(maximum):
    payloads=[]
    def save_file(path,raw,report_identity=False):
        limit.charge(path,len(raw));payloads.append(len(raw));return dict(identity='a'*48)
    env=dict(threading=threading,json=json,DIRECTORY=Path('LOCAL_CONTROL'),sha256=sha256,persist_manager_file=save_file)
    funcs=subset(manager,('ManagerRetention','require','record'),env)
    limit=funcs.ManagerRetention(maximum,C)
    issue=None
    for leaf in (F,U):
        try:funcs.record(env['DIRECTORY']/leaf,pad(C))
        except ValueError as exc:issue=str(exc);break
    return dict(claims=payloads,snapshot=limit.snapshot(),issue=issue)
both=cap_sample(2*C)
short=cap_sample(2*C-1)
assert both['claims']==[C,C] and both['issue'] is None and short['issue']=='MANAGEMENT_R7_RETENTION_LIMIT'
assert not short['claims']
def seal(name,obj):
    output=HERE/name
    raw=encode(obj)
    if output.exists():assert output.read_bytes()==raw
    else:create(output,raw)
    print(json.dumps(ref(output,raw)))

actual_max=max(x['width'] for x in rows)
assert C+actual_max==524557 and 2*C-(C+actual_max)==524019
evidence=dict(schema='g2-v1343-manager-finalization-width/1',anchor=ledger,scope=separation,prior=hard_ref,
    program=ref(Path(__file__),Path(__file__).read_bytes()),producer=manager_ref,serializer_reference=legacy_ref,
    state='CURRENT_PRODUCER_SUFFIX_BOUND_REPRODUCED_BY_BRANCH',
    calls=source_map,model=rows,invalid_normalized=invalid,maxima=branches,post_result_bound=K,one_file_cap=C,
    independent_cap_exact=both,independent_cap_one_short=short,old_selected=2*C,
    selected_if_order_and_width_enforced=C+K,difference=C-K,
    limitations=['No OS writes. Extracted handler, actual serializer and the same two result paths. A sentinel substitutes for the deliberate retained wait.',
      'The two independent full-width objects are an API input, not a claim that both can arise from the main handler in one attempt.',
      'Only the post-result error is limited to 269. Any earlier UNKNOWN or final result still needs the original 524288-byte slot.',
      'No change to public qualification, CC01 or any actual quota. The bound requires explicit order enforcement and all remaining producers still count.'],
    role_starts=0,formal_dispatch_allowed=False,formal_native_starts=0,formal_native_remaining=1,protected_writes=0,actual_formal_overrun='UNKNOWN')
seal('finalization.json',evidence)
