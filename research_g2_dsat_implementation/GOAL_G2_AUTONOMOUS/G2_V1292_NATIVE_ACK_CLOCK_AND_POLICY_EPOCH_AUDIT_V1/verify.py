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
ledger=checked(ROOT/"G2_V1290_PARTIAL_LEDGER_V1.json","b6c437890fe59f45dec69853e42538738a96029d173ca2aa19686f62955a304c")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1290'
assert prior['acceptance']['sha256']=='e24c631bd36aecad099ee328c6e40684be5d54e49ff505da9077b9be619da0f7'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

import ast
if not __debug__:raise RuntimeError('assertions required')
selection=a['native_V1150_current_console_draft_and_ordinary_source_window']
units=doc(selection['source_route'])['selected_components']
driver=units['PositiveDriver'];sdk_ref=units['WindowsHostSDK']
assert driver['sha256']=='0f301c8030bdd4d016d97abdbcaf33bfdb645887749d3f576339cf26ad10a9c6'
assert sdk_ref['sha256']=='1a8397bec67994ad92746c8de3f56b64e7fd80e1538203f107ba3c1e041a973d'
raw=read(driver)
tree=ast.parse(raw)
ack_fn,=[n for n in tree.body if getattr(n,'name',None)=='wait_management_ack']
require_fn,=[n for n in tree.body if getattr(n,'name',None)=='require']
assert 'range(64)' in ast.unparse(ack_fn) and 'time.sleep(0.01)' in ast.unparse(ack_fn)
timing=a['native_V1172_in_person_comparison_and_R8']['readback']
prior_time=doc(timing)
assert prior_time['observation']['duration_ns']==19249198100 and prior_time['post_commit_decision'] is None
assert units['Observer']['sha256']==prior_time['components']['Observer']['sha256']
candidate_ref=a['native_V1286_to_V1288_common_barrier_reservation']['candidate']
candidate=doc(candidate_ref)
assert not candidate['protected_published']
mgr=candidate['components']['manager']['local']
binder=candidate['components']['binder']['local']
earlier=a['native_V1252_to_V1254_joint_clock_and_control_width']['independent']
joint=doc(earlier)
assert joint['measurements']['issuer']['clock_reads']==384
measured=checked(ROOT/'G2_V1291_NATIVE_ADOPTION_POLL_BOUNDARY_V1'/'actual.json','23d7417a026bf764c44693a507e18a326e588695e3ff0bb2ff872cb54b2bff81')
control=doc(measured)
intent=doc(control['intent'])
assert intent['anchor']==control['anchor']==ledger and intent['source']==driver and intent['sdk']==sdk_ref
read(intent['scope']);read(intent['program']);read(sdk_ref)
assert control['state']=='OBSERVED_LAST_QUERY_AND_POST_QUERY_REFUSAL'
assert control['ordinary_remaining']==control['role_starts']==control['formal_native_starts']==control['protected_writes']==control['automatic_retries']==0
assert control['meter']['live_handles']==control['meter']['process_starts']==0

from types import SimpleNamespace as NS
import copy
build=a['native_issuer_trace_guard_successor']['native_same_build']
native=doc(build)
original=a['native_V1283_to_V1285_simultaneous_P14_source_views']['inputs']
P=doc(original)['P14']
p_body=read(P).decode()
s=read(native['builds']['S']['source']).decode()
source=read(mgr).decode()
obs=read(units['Observer']).decode()
late=read(binder).decode()
assert P['sha256'] in s and 'capture_policy_clock()' in s and 'GetTickCount64()' in s
assert 'policy_monotonic_epoch' in s and 'external_start_monotonic' in s
assert 'self.start = policy["external_start_monotonic"]' in p_body and 'bound = 30 if cleanup else 25 if collection else 20' in p_body
assert 'if not wait_tail(p,60000)' in source and 'adapter.work_fence = api.budget.work_until_ns' in source
assert 'def remaining_seconds(maximum,tail=False,reserve=5):' in source
assert 'started + 640_000_000' in raw.decode()
assert 'capture.done.wait(5)' in obs and 'for capture in self.captures' in obs
assert 'EventCapture(self.api,pout,16384,events=True),EventCapture(self.api,perr,8192)' in obs
def extract(item,names,constants=(),ctx=None):
    code=ast.parse(read(item))
    nodes=[node for node in code.body if getattr(node,'name',None) in names or
           isinstance(node,ast.Assign) and getattr(node.targets[0],'id',None) in constants]
    assert len(nodes)==len(names)+len(constants)
    ctx={'json':json} if ctx is None else ctx
    exec(compile(ast.Module(body=nodes,type_ignores=[]),item['path'],'exec'),ctx)
    return NS(**{k:ctx[k] for k in names})
measure=extract(mgr,('require_clock','clock_json','manager_clock_window'),('NANOSECONDS','ROLE_FIELDS'))
project=extract(units['Observer'],('require','observer_clock_work_deadline'))
coverage=extract(binder,('require','require_native_receive_horizon'))
T=prior_time['clock_model']
ns=1000000
origin=T['epoch_ns']
budget=NS(limits={'R8':dict(work_seconds=T['work_s'],tail_seconds=T['tail_s'])},
          work_until_ns=origin+T['work_s']*1000*ns,tail_until_ns=origin+(T['work_s']+T['tail_s'])*1000*ns)
def project_deadlines(offsets,bounds):
    encoded=measure.manager_clock_window(budget,T['frequency'],offsets,T['sample_ns'])
    data=json.loads(encoded)
    observed=project.observer_clock_work_deadline(data,T['frequency'],budget,T['sample_ns'])
    assert observed==tuple(origin+offsets[key]*ns for key in ('issuer_work_ms','commit_until_ms','approval_until_ms'))
    result=coverage.require_native_receive_horizon(offsets,{'receive_ready_ms':bounds})
    return dict(controls=data,body_bytes=len(encoded),windows=result)
def old_wait(start):
    waits=[]
    clock=NS(moment_ns=lambda:origin+start*ns)
    api=NS(budget=budget,wait=lambda process,timeout,tail:waits.append((timeout,tail)) or False)
    selected=extract(mgr,('require','remaining_seconds','wait_tail'),ctx={'sdk':clock,'api':api})
    assert not selected.wait_tail(None,60000)
    assert len(waits)==1 and waits[0][1] is True
    return waits[0][0]

reads={}
for name,index,after in intent['cases']:
    item=control['cases'][name]
    obs0=doc(item['first'])
    rows=obs0['polls'];send=obs0['sent']
    assert len(rows)==index and all(x['index']==i+1 for i,x in enumerate(rows))
    assert all(x['available']==0 for x in rows[:-1]) and rows[-1]['available']==int(not after)
    assert all(x['query']<=x['returned'] for x in rows)
    assert all(x['returned']<y['query'] for x,y in zip(rows,rows[1:]))
    assert obs0['start']<=send['begin']<=send['end']<=obs0['returned']
    assert (send['begin']>=rows[-1]['returned'] if after else send['end']<=rows[-1]['query'])
    assert obs0['reader_closed']==(not after) and item['both_closed'] and read(item['raw'])==b'A'
    assert obs0['received']==int(not after) and item['residual_bytes']==int(after)
    assert obs0['first_issue']==('MANAGEMENT_ACK_WINDOW_EXPIRED' if after else None)
    diff={k:obs0['after_reader'][k]-obs0['before'][k] for k in ('calls','tail_calls','read_requests','clock_reads')}
    assert diff==dict(calls=index+int(not after),tail_calls=int(not after),read_requests=4*index+int(not after),
                      clock_reads=index+2*int(not after))
    reads[name]=dict(input=item['first'],raw=item['raw'],polls=index,available=rows[-1]['available'],remaining=item['residual_bytes'],
      first_issue=obs0['first_issue'],final_peek_ns=rows[-1]['query']-obs0['start'],
      last_query_return_to_exit_ns=obs0['returned']-rows[-1]['returned'],elapsed_ns=obs0['returned']-obs0['start'],fees=diff)
assert set(reads)=={'first','last','after_last'}
coordinated=prior_time['coordinated_unapproved_example']
offsets=coordinated['offsets_ms_and_poll_controls']
readiness={k:dict(earliest=row['ready_earliest_ms'],latest=row['ready_latest_ms']) for k,row in coordinated['receiver'].items()}
projected=project_deadlines(offsets,readiness)
assert projected['controls']==coordinated['control'] and projected['windows']==coordinated['receiver']
# Pick a possible relative wait origin, not an observation or approved duration.
wait_origins=(0,5500,6000,9500,10000)
clamps={str(start):dict(timeout_ms=old_wait(start),relative_end_ms=start+old_wait(start)) for start in wait_origins}
assert all(r['timeout_ms']==60000 for r in clamps.values())
approval=offsets['approval_until_ms']
s_bound=offsets['supervisor_work_ms']
allowance=dict(work=20000,read=25000,hard=30000)
# An optimistic zero-latency P clock sample at the approval cutoff is used to stress the full envelope.
gaps={k:approval+v-s_bound for k,v in allowance.items()}
assert gaps==dict(work=15000,read=20000,hard=25000)
chosen=clamps['5500']['relative_end_ms']
assert approval+allowance['hard']-chosen==6500
actual_review=prior_time['observation']['duration_ns']
review_at_latest=readiness['approval']['latest']*ns+actual_review
room=approval*ns-review_at_latest
assert room==3000801900
# Independent check at 126 empty startup reads and 126 registration reads.
previous_loops=doc(joint['actual'])['control']
issuer=previous_loops['issuer']
assert issuer['polls']==[0]*126+[4,697]
intervals={str(step):dict(nominal_empty_wait_ns=126*step,until_last_observer_check_ns=630000000-126*step)
           for step in (100000,1000000,5000000,10000000)}
assert intervals['5000000']['until_last_observer_check_ns']==0
report=dict(schema='g2-v1292-ack-poll-and-epoch-readback/1',state='TERMINAL_WAIT_AND_SUBJECT_COVERAGE_GAPS_IN_PRIOR_EXAMPLE',
    anchor=ledger,measured=measured,basis=timing,manager=mgr,binder=binder,observer=units['Observer'],P=P,S=native['builds']['S']['source'],
    actual_reader=reads,first_ack_last_nominal_check_ns=630000000,other_ack_cutoff_ns=640000000,
    nominal_registration_cases=intervals,earlier_read_loop_only_ns=issuer['end']-issuer['begin'],earlier_measurement=earlier,
    old_example=projected,wait_cases=clamps,approval_cutoff_ms=approval,supervisor_work_ms=s_bound,
    P_relative_ms=allowance,conditional_gap_vs_S_ms=gaps,
    selected_manager_example_ms=dict(ack_wait_start=5500,wait_cap=60000,manager_wait_end=chosen,
        optimistic_P_full_end=approval+30000,gap_even_before_ancestor_finalization=approval+30000-chosen,
        issuer_hard_ms=offsets['issuer_hard_ms'],gap_to_issuer_hard_ms=offsets['issuer_hard_ms']-chosen),
    review_duration_ns=actual_review,remaining_before_late_approval_ns=room,
    scope=['This is a counterexample to complete reserved timing coverage. It does not predict actual deadline failure. Earlier arrival or earlier successful completion is possible.',
       'The anonymous pipe measurement concerns one byte only. Poll cadence and QPC elapsed observations are distinct. No live grant, controller or operator step occurred.',
       'The C++ event wait starts later and cannot extend the already-spent first ACK loop.',
       'The P clock is sampled locally in S. The optimistic calculation allows zero delay from the approval edge to S and ignores clock uncertainty. A real proof must price that interval.',
       'The 5500 ms relative wait start and old receive-ready ranges are parameter examples. The earlier in-person time is a single observation on public material.'],
    acceptance='REVIEW_ONLY',formal_native_starts=0,formal_native_remaining=1,formal_dispatch_allowed=False,
    formal_R8_approved=None,formal_actual_overrun='UNKNOWN',post_commit_decision=None,role_starts=0,protected_writes=0,automatic_retries=0)
target=HERE/'timing_gaps.json'
body=encode(report)
if target.exists():assert target.read_bytes()==body
else:create(target,body)
print(json.dumps([ref(target,body),ref(Path(__file__),Path(__file__).read_bytes()),gaps,clamps]))
