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

s47=checked(ROOT/'G2_V1347_P14_SUCCESS_CONTENT_LOWER_BOUND_V1'/'SCOPE.md','cec3047e92657f0aba210837778ea706ea913e84ccdb642f190bb8db2376e6bf')
integrated=checked(ROOT/'G2_V1346_NATIVE_TERMINAL_RESERVE_RECONCILIATION_V1'/'independent.json','8f49e20333deb80290b03639512f278e9f81bfca65acb1edd832158221fcff15')
proposal=doc(integrated)
candidate=doc(proposal['pair'])
assert candidate['method_proof']==proposal['order_proof']==proof_ref and proposal['anchor']==ledger
for q in proposal['inventory']:read(q)
assert proposal['ordered_terminal_bytes']==C+K and not candidate['protected_published']
assert p_ref['sha256']=='7668a341d4ac3e6b716e8877342e809217a053cce5542d64848f205926529c63'
ptree=ast.parse(p)
def locate(label):
    group=ptree
    for key in label.split('.'):
        group=next(n for n in group.body if getattr(n,'name',None)==key)
    return group
def literal_ops(label):
    return [(t.lineno,ast.unparse(t.func),t.args[0].value) for t in ast.walk(locate(label)) if isinstance(t,ast.Call)
        and ast.unparse(t.func) in ('self.good','self.call','native.good','native.call','bus.send')
        and t.args and isinstance(t.args[0],ast.Constant)]
def lines(label):
    obj=locate(label)
    return [obj.lineno,obj.end_lineno]
def check_text(label,strings):
    text=ast.get_source_segment(p.decode(),locate(label))
    for s in strings:assert s in text,(label,s)
def tags(method):
    return [t[2] for t in sorted(literal_ops(method))]
def subcalls(label,key):
    return [t for t in ast.walk(locate(label)) if isinstance(t,ast.Call) and ast.unparse(t.func)==key]
api_names=literal(p,'PLATFORM_API_NAMES')
assert min(map(len,api_names))==len('ReadFile') and 'ReadFile' in api_names
assert tags('Native.primary_token_metadata')==['GetCurrentProcess','OpenProcessToken','GetTokenInformation','GetTokenInformation']
check_text('Native.primary_token_metadata',['for name, kind in (("type", 8), ("elevation", 20)):','self.close(token.value)'])
assert tags('Native.close')==['CloseHandle'] and tags('Native.working_set_metadata')==['GetCurrentProcess','GetProcessWorkingSetSizeEx']
assert tags('Native.identity')==['GetProcessId','GetProcessTimes','QueryFullProcessImageNameW']
assert tags('Native.membership')==['IsProcessInJob'] and tags('Native.job')==['CreateJobObjectW','SetInformationJobObject']
assert tags('Native.verify_job')==['QueryInformationJobObject'] and tags('Native.pipe')==['CreatePipe','SetHandleInformation']
assert tags('Native.bytes_read')==['ReadFile'] and tags('Native.bytes_write')==['WriteFile']
assert tags('spawn')==['InitializeProcThreadAttributeList','InitializeProcThreadAttributeList',
    'UpdateProcThreadAttribute','UpdateProcThreadAttribute','CreateProcessW','AssignProcessToJobObject','DeleteProcThreadAttributeList']
assert len(subcalls('spawn','native.pipe'))==3 and len(subcalls('spawn','native.identity'))==len(subcalls('spawn','native.membership'))==1
check_text('spawn',['if birth_job:', 'if not birth_job:', 'for handle in (rin, wout, werr):','native.close(handle)',
   'if initialized:', 'initialized = True','native.call("DeleteProcThreadAttributeList", storage, cleanup=True)'])
check_text('Native.__init__',['self.actual_primary_token = self.primary_token_metadata()','self.actual_working_set = self.working_set_metadata()'])
check_text('Native.call',['self.meter.take("native")','seq = self.meter.used["native"]','self._append_log_once(seq, record)',
                        'self.evidence.event({"origin": "P_NATIVE", "record": record}', 'record.update(returned=None if result is None else int(result), last_error=error)'])
check_text('Native._append_log_once',['existing["sequence"] == sequence','self.log.append(record)'])
check_text('Native.good',['self.call(name, *args, **kwargs)'])
check_text('Bus.reader',['prefix = exact(4)','raw = exact(size)','self.capture_raw(name, item)','prefix + raw','self.native.bytes_read(handle, n - total)'])
check_text('Bus.send',['raw = canonical(value)','len(raw).to_bytes(4, "little") + raw'])
check_text('Bus.receive',['value["nonce"] == self.nonce','value["source_digest"] == self.policy["source"]["sha256"]','value["policy_digest"] == self.policy["_sha"]'])
check_text('child_role',['native = Native(policy, meter)','me = native.identity(native.good("GetCurrentProcess"))',
        '_, packet, _ = bus.receive()', 'native.membership(native.good("GetCurrentProcess"), None)',
        'job = native.job(label, active)','descendant = spawn(', 'bus.send(handles[1], "CHILD_SUSPENDED"',
        'bus.send(handles[1], "WORKER_READY"','bus.send(handles[1], "HOST_BARRIER_LATCHED"',
        'bus.send(handles[1], "RELAY", {"wire_hex": wire.hex()', 'native.log[:]'])
check_text('controller',['native = Native(policy, meter, writer)','current = native.good("GetCurrentProcess")','me = native.identity(current)',
    'nonce = os.urandom(32).hex()','root = native.job("R", 3)','native.verify_job(root, 3)',
    'native.membership(current, root, expected=False)','hs = spawn(native, policy, "H_s", root, True)',
    'channel, original, wire = bus.receive()', 'event, chain = unwrap(original, policy)',
    'reports.append({"provenance": "CHILD_PROTOCOL_STATEMENT", "relay_chain": chain, "record": event})',
    'writer.event({"origin": "P_RECEIVED_CHILD_FRAME", "wire_hex": wire.hex(), "record": event})',
    'writer.write("stdout.raw", bytes(bus.raw_out))','"child_reports": reports','"Native_P": native.log',
    '"explicit_IO_P": native.io_results','"HOST_BARRIER_LATCHED"','"WORKER_READY"','ws is not None and source_role == "W_s"'])
check_text('Native.bytes_read',['self.io_results.append(record)','payload_hex=data.raw[:min(n.value, count)].hex() if result else "UNKNOWN"'])
check_text('Evidence.write',['value = json.loads(data)','data = canonical(dict(self.context, **value))'])
check_text('Evidence.event',['data = canonical(dict(self.context, record=value,'])
check_text('admit',['_sha=hashlib.sha256(raw).hexdigest()','platform["windows_build"] >= 10240','pinned(policy["source"], "source")'])
check_text('pinned',['hashlib.sha256(raw).hexdigest()'])
assert set(literal(p,'ROLES'))=={'P','H_s','L_s','W_s'}
# Each count omits all later calls, additional reads, retries and evidence wrapper fields.
basic=dict(primary=6,working_set=2,own_identity=4)
child_core=sum(basic.values())+2
spawn_ops=dict(pipe_calls=3*2,attribute_initializations=2,inherited_array=1,job_attribute_or_assignment=1,
                create=1,identity=3,membership=1,closes=3,delete_attribute_array=1)
spawn_min=sum(spawn_ops.values())
assert spawn_min==19
first_child=child_core+2+spawn_min
worker_min=child_core+2
controller_min=sum(basic.values())+2+1+1+spawn_min
prefix_floor=dict(H_CHILD=first_child,L_CHILD=first_child,W_READY=worker_min,H_BARRIER=first_child)
assert list(prefix_floor.values())==[35,35,16,35] and controller_min==35

# Derive the fields of completed calls without invoking the adapter.
fields=next(t.value for t in ast.walk(locate('Native.call')) if isinstance(t,ast.Assign) and
            isinstance(t.targets[0],ast.Name) and t.targets[0].id=='record')
assert {k.value for k in fields.keys}=={'api','sequence','role','returned','read_handle','cleanup','admitted_monotonic','returned_monotonic'}
assert 'last_error=error' in ast.unparse(locate('Native.call'))
def small_record(role):
    # One digit is safe even for an absent handle, a monotonic timestamp or an unknown result.
    return dict(api='ReadFile',sequence=1,role=role,returned=0,read_handle=0,cleanup=True,
            admitted_monotonic=0,returned_monotonic=0,last_error=0)
assert all(len(canonical(small_record(k)))==(148 if k=='P' else 150) for k in literal(p,'ROLES'))
assert len(canonical([small_record('H_s')]*35))>=35*150
class DummyMeter:
    def __init__(self,r):self.role=r
    def take(self,*_):pass
class Sink:
    def __init__(self,r):self.meter=DummyMeter(r);self.last=None
    def bytes_write(self,_h,body):self.last=body
def need(bit,message):
    if not bit:raise ValueError(message)
environment={'sys':NS(version=''),'json':json,'need':need}
exec(compile(ast.Module([locate('canonical'),locate('Bus.send'),locate('unwrap')],type_ignores=[]),
             '<pinned serialization methods>','exec',dont_inherit=True),environment)
def smallest_frames(increment=''):
    # A non-executable length relaxation, with shorter scalar fields and no unused payload keys.
    sample=dict(run_id=0,source=dict(sha256='0'*64),_sha='0'*64,platform=dict(windows_build=10240),
                resources=[None]*6+[dict(approved_limit=dict(frame_bytes=65536))])
    buses={role:NS(native=Sink(role),sequence={},lock=threading.RLock(),identity=dict(pid=0,creation_ticks=0,image=''),
                   policy=sample,nonce='0'*64) for role in ('H_s','L_s','W_s')}
    def build(role,event,body):
        actor=buses[role]
        environment['send'](actor,'local',event,body)
        wire=actor.native.last
        assert int.from_bytes(wire[:4],'little')==len(wire)-4
        return wire
    reports=[]
    for label,role,kind,parents in [
        ('H_CHILD','H_s','CHILD_SUSPENDED',()),('L_CHILD','L_s','CHILD_SUSPENDED',('H_s',)),
        ('W_READY','W_s','WORKER_READY',('L_s','H_s')),('H_BARRIER','H_s','HOST_BARRIER_LATCHED',())]:
        payload={'native_prefix':[small_record(role)]*prefix_floor[label]}
        # READY_WAITING is a longer nonempty value in the real worker.
        if label=='W_READY':payload['phase']=increment
        wire=build(role,kind,payload)
        first=wire
        seq=[len(first)]
        for parent in parents:
            wire=build(parent,'RELAY',{'wire_hex':wire.hex()})
            seq.append(len(wire))
        decoded,chain=environment['unwrap'](json.loads(wire[4:]),sample)
        assert tuple(chain)==tuple(reversed(parents)) and decoded==json.loads(first[4:])
        assert len(canonical(decoded))==len(first)-4
        reports.append(dict(event=label,prefix=prefix_floor[label],prefix_bytes=150*prefix_floor[label],
             relay_depth=len(parents),bytes_each_hop=seq,outer_wire=len(wire),decoded=len(canonical(decoded))))
    return reports
check_text('child_role',['"phase": "READY_WAITING"'])
frames=smallest_frames()
def account(events):
    # Compact lists contribute one separating byte per row counting the array brackets.
    wire=sum(f['outer_wire'] for f in events)
    decoded=sum(f['decoded'] for f in events)
    direct_native=controller_min*len(canonical(small_record('P')))
    return dict(raw=wire,event_payload=decoded,controller_records=direct_native,components={
        'stdout.raw':wire,
        'NATIVE_CALL_WITNESS.jsonl':wire*2+decoded+direct_native,
        'PROCESS_AND_JOB_IDENTITIES.json':decoded,
        'OWNERSHIP_LEDGER.json':wire*2+direct_native})
charges=account(frames);floor=sum(charges['components'].values())
one_more=account(smallest_frames('x'))
assert one_more['raw']-charges['raw']==4 and one_more['event_payload']-charges['event_payload']==1
assert sum(one_more['components'].values())-floor==22
assert floor==charges['raw']*5+charges['event_payload']*2+2*charges['controller_records']
assert set(charges['components']).issubset(literal(p,'FILES')) and 'SOURCE_AND_PLATFORM_LOCK.json' not in charges['components']
assert len(literal(p,'FILES'))==8
# Disjoint local manager, authority stdout/seal and Observer failure obligations. All additional groups at zero.
ordered=proposal['ordered_terminal_bytes']+hard['manager']['raw']
baseline=ordered+hard['authority_minimum']+hard['observer_failure_minimum']
assert marginal-baseline==220914
minimum_charge=baseline+floor
assert minimum_charge>marginal
def seal(name,obj):
    output=HERE/name
    raw=encode(obj)
    if output.exists():assert output.read_bytes()==raw
    else:create(output,raw)
    print(json.dumps(ref(output,raw)))

anchors={label:lines(label) for label in ('admit','Native.__init__','Native.primary_token_metadata',
    'Native.working_set_metadata','Native.pipe','Native.job','Native.verify_job','Native.membership','Native.identity',
    'Native.call','Native.good','Native.close','Native._append_log_once','Native.bytes_read','Native.bytes_write',
    'Bus.capture_raw','Bus.reader','Bus.receive','Bus.send','Evidence.write','Evidence.event',
    'controller','unwrap','child_role','spawn')}
record=dict(schema='g2-v1347-p14-minimum-repeated-content/1',anchor=ledger,scope=s47,source=p_ref,
    verifier=ref(Path(__file__),Path(__file__).read_bytes()),terms=hard_ref,ordered_evidence=integrated,
    state='P14_SELECTED_SUCCESS_LOWER_BOUND_EXCEEDS_REMAINING_ORDERED_RESERVE',
    source_ranges=anchors,initial_calls_per_role=basic,spawn_minima=spawn_ops,child_minima=prefix_floor,
    minimum_record_widths=dict(child=150,P=148),P_native_minimum_calls=controller_min,
    frame_content_floors=frames,selected_bytes=charges,selected_floor=floor,counterexample_delta=22,
    ordered_without_precreate=ordered,other_required_floor=baseline,reference=marginal,
    remaining_after_relaxation=marginal-baseline,combined_separate_floor=minimum_charge,
    gap=minimum_charge-marginal,
    limits=['Successful prescribed P14 barrier and complete output path, actual pinned source. Synthetic shorter scalar widths and discarded fields. No execution or claim of reachability of the short input.',
       'Counts first 35 own completed controller records. Each child minimum includes just two completed bootstrap reads. The later H barrier retains at least its earlier prefix.',
       'A separate reservation for four P files is combined with Manager, Observer and Authority minimums under the current additive owner contract. The binder has no hardcoded numeric CC01 cap.',
       'Remaining P files, extra wrappers, further protocol input and all other control, receipt, storage and failure costs are not covered. A lower bound is not a sufficient allowance.',
       'No change to the input profile, full-hex representation, evidence ranking or authorization. Actual overrun remains unknown.'],
    formal_native_starts=0,formal_native_remaining=1,formal_dispatch_allowed=False,actual_formal_overrun='UNKNOWN',
    role_starts=0,protected_writes=0,formal_approved_resources=a['formal_approved_resources'])
seal('lower.json',record)
