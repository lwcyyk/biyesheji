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
gap_ref=checked(ROOT/'G2_V1292_NATIVE_ACK_CLOCK_AND_POLICY_EPOCH_AUDIT_V1'/'timing_gaps.json','8fc3aed26ecdd28438ed2c1091822d8091742faee73ad69dc653ad0a9f4e7eaf')
observed=doc(gap_ref)
assert observed['anchor']==ledger and observed['measured']==measured and observed['basis']==timing and observed['manager']==mgr
assert observed['conditional_gap_vs_S_ms']=={'work':15000,'read':20000,'hard':25000}
assert observed['selected_manager_example_ms']['gap_even_before_ancestor_finalization']==6500
for rec in observed['actual_reader'].values():read(rec['input']);read(rec['raw'])
pair_ref=checked(ROOT/'G2_V1293_NATIVE_BOUNDED_TERMINAL_REVIEW_V1'/'pair.json','bc378f8b8a5e7f0469d0ef9507ae34883f4a0c52e3e3af20ac46c386d7409bbf')
proposal=doc(pair_ref)
assert proposal['anchor']==ledger and proposal['earlier_pair']==candidate_ref and proposal['case']==gap_ref and not proposal['protected_published']
for k in ('builder','diff','scope'):read(proposal[k])
new_mgr=proposal['components']['manager']['local']
new_binder=proposal['components']['binder']['local']
assert all(r['future_identity'] is None for r in proposal['components'].values())

import math
selected_mgr=extract(new_mgr,('require','terminal_window_bound'))
selected_bind=extract(new_binder,('require','terminal_window_bound'))
def shape(src,key):
    return ast.dump(next(x for x in ast.parse(read(src)).body if getattr(x,'name',None)==key))
for key in ('terminal_window_bound','require_active_named_window','require_positive_named_capacity'):
    assert shape(new_mgr,key)==shape(new_binder,key)
assert shape(mgr,'manager_clock_window')==shape(new_mgr,'manager_clock_window')
assert shape(binder,'require_native_receive_horizon')==shape(new_binder,'require_native_receive_horizon')
assert shape(mgr,'require_active_named_window')==shape(new_mgr,'require_active_named_window')
assert shape(binder,'require_native_joint_bh')==shape(new_binder,'require_native_joint_bh')
original=prior_time['coordinated_unapproved_example']
old_offsets=original['offsets_ms_and_poll_controls']
bounds={key:dict(earliest=v['ready_earliest_ms'],latest=v['ready_latest_ms']) for key,v in original['receiver'].items()}
offsets={**old_offsets,'supervisor_work_ms':74000,'supervisor_hard_ms':74500,
    'root_work_ms':75000,'root_hard_ms':75500,'entry_work_ms':76000,'entry_hard_ms':76500,
    'issuer_work_ms':77000,'issuer_hard_ms':78000}
projection=project_deadlines(offsets,bounds)
assert projection['windows']==original['receiver']
assert project_deadlines(old_offsets,bounds)['controls']==original['control']
owner=dict(R8=dict(work_seconds=90,tail_seconds=30))
observer=dict(observer_limits=copy.deepcopy(owner),terminal_timeout_ms=72500)
margins=dict(approval_to_subject_epoch=1000,clock_bridge=100,observer_report=1000,
    earliest_finalize=6000,last_approval_to_finalize=100)
conditional=dict(terminal_reserve_ms=margins,manager_observer_wait_ms=90000)
def evaluate(point,fields,local=owner,obs_shape=observer):
    def check(fn):
        try:return fn(point,fields,local,obs_shape)
        except ValueError as exc:return str(exc)
    returned=check(selected_mgr.terminal_window_bound)
    assert returned==check(selected_bind.terminal_window_bound)
    return returned
assumed=evaluate(offsets,conditional)
assert assumed=={'wait_ms':90000,'P_cleanup_edge_ms':73100,'issuer_wait_earliest_end_ms':78500,
    'issuer_wait_latest_end_ms':114600,'observer_data_edge_ms':89000,'manager_fence_ms':90000,'manager_slack_ms':1000}
failures={}
def refusal(label,why,values):
    result=evaluate(*values)
    assert result==why,(label,result)
    failures[label]=result
refusal('prior_example','TERMINAL_SUBJECT_CLEANUP_WINDOW',(old_offsets,conditional))
refusal('default_60','TERMINAL_OBSERVER_STREAM_COVERAGE',(offsets,{'terminal_reserve_ms':margins}))
refusal('unsigned_empty','TERMINAL_COST_INPUTS',(offsets,{}))
refusal('owner_mismatch','TERMINAL_CLOCK_OWNERS',(offsets,conditional,{'R8':dict(work_seconds=90,tail_seconds=29)}))
refusal('P_equals_deadline','TERMINAL_SUBJECT_CLEANUP_WINDOW',({**offsets,'supervisor_work_ms':73100},conditional))
refusal('roles_equal','TERMINAL_ROLE_ORDER',({**offsets,'entry_work_ms':75500},conditional))
refusal('short_finalization','TERMINAL_OBSERVER_STREAM_COVERAGE',(offsets,{**conditional,'manager_observer_wait_ms':89000}))
refusal('no_first_margin','TERMINAL_OBSERVER_WAIT_RANGE',(offsets,conditional,owner,{**observer,'terminal_timeout_ms':72000}))
refusal('no_last_margin','TERMINAL_OBSERVER_WAIT_RANGE',(offsets,conditional,owner,{**observer,'terminal_timeout_ms':72900}))
refusal('deadline_raised','TERMINAL_ENVELOPE',(offsets,conditional,{'R8':dict(work_seconds=90,tail_seconds=31)},
    {**observer,'observer_limits':{'R8':dict(work_seconds=90,tail_seconds=31)}}))
for key in margins:
    m=copy.deepcopy(conditional)
    m['terminal_reserve_ms'][key]=False
    refusal('bool_'+key,'TERMINAL_COST_INPUTS',(offsets,m))
for invalid in (0,None,False,90001,1.5):
    refusal('invalid_wait_'+repr(invalid),'TERMINAL_MANAGER_WAIT_LIMIT',(offsets,{**conditional,'manager_observer_wait_ms':invalid}))
assert evaluate(offsets,{**conditional,'manager_observer_wait_ms':89001})['manager_slack_ms']==1
assert evaluate({**offsets,'supervisor_work_ms':73101},conditional)['P_cleanup_edge_ms']==73100
interval=[u for u in range(71000,74001) if isinstance(evaluate(offsets,conditional,owner,{**observer,'terminal_timeout_ms':u}),dict)]
assert interval==list(range(72001,72900))
# Run the exact single-wait function using controlled timestamps, without creating a role.
def controlled_wait(start_ns,end_ns,config,returns=True):
    calls=[];readings=[]
    placeholder=object()
    def tick():
        now=start_ns if not readings else end_ns
        readings.append(now)
        return now
    def wait(process,ms,tail):
        assert process is placeholder and type(ms) is int and tail is True and not calls
        calls.append(ms)
        return returns
    context={'sdk':NS(moment_ns=tick),'api':NS(budget=budget,wait=wait)}
    fn=extract(new_mgr,('require','wait_observer_original'),('NANOSECONDS',),context)
    reported=fn.wait_observer_original(placeholder,config)
    return dict(calls=calls,result=reported,clocks=len(readings))
window=budget.work_until_ns
at=origin+5500*ns
waits={'default':controlled_wait(at,at+59999*ns,{}),
       'late_on_default':controlled_wait(at,at+60000*ns,{}),
       'on_time_opt_in':controlled_wait(at,window-1,conditional),
       'exact_cutoff':controlled_wait(at,window,conditional),
       'one_ns_over':controlled_wait(at,window+1,conditional),
       'no_full_millisecond':controlled_wait(window-999999,window,conditional),
       'negative_wait_result':controlled_wait(at,at+10,conditional,False)}
assert waits['default']==dict(calls=[60000],clocks=2,result=True)
assert waits['late_on_default']==dict(calls=[60000],clocks=2,result=False)
assert waits['on_time_opt_in']==dict(calls=[84500],clocks=2,result=True)
assert waits['exact_cutoff']==waits['one_ns_over']==dict(calls=[84500],clocks=2,result=False)
assert waits['no_full_millisecond']==dict(calls=[],clocks=1,result=False)
assert waits['negative_wait_result']==dict(calls=[84500],clocks=1,result=False)
# Independently enumerate the complete millisecond interval; no approved row is written.
for t in range(0,90001):
    ask=min(90000,115000,90000-t)
    actual=selected_mgr.terminal_window_bound(offsets,conditional,owner,observer)['manager_fence_ms']-t
    assert actual==ask
known=joint['selected_clock_projection']
remaining=known['conditional_room_after_one_refusal_check']-1
assert remaining==121
existing={'manager':units['PositiveManager'],'binder':units['LateManagerPlan']}
amounts={}
for k,t in proposal['components'].items():
    old=existing[k];older=t['prior'];local=t['local']
    assert read(old) and read(older) and read(local)
    assert old['bytes']<=131072 and local['bytes']<=131072
    amounts[k]=dict(local=local['bytes'],published=old['bytes'],prior=older['bytes'],
                    delta_vs_v1287=t['delta'],blocks=(local['bytes']+65535)//65536)
assert [amounts[k]['blocks'] for k in ('manager','binder')]==[2,1]
summary=dict(schema='g2-v1294-time-envelope-conditional-checks/1',anchor=ledger,worktree=pair_ref,old=gap_ref,
   state='SYNTHETIC_RELATIVE_TIME_CONTROLS_ONLY',specific_issuer_windows=projection,control_offsets_ms=offsets,
   proposed_intervals_only=margins,manager_default_ms=60000,manager_test_only_ms=90000,
   terminal_timeout_interval_test_only={'first':interval[0],'last':interval[-1],'count':len(interval),'tested':observer['terminal_timeout_ms']},
   arithmetic=assumed,rejections=failures,wait_stubs=waits,observed_previous_clock_model=earlier,
   candidate_one_more_return_clock_if_signaled=1,previous_conditional_room_minus_one=remaining,
   inputs_widths=amounts,additional_bytes_against_v1287_if_once_each=sum(r['delta_vs_v1287'] for r in amounts.values()),
   limits=['No argument in these tests is a decision, request for credit, protected issuance or evidence that a real activation or user response arrives on time.',
     'The assumed 1 second for obtaining the local P epoch, 100 ms clock bridge, 1 second for observer reporting, two 5 second joins and 6 to 42.1 second finalize interval are conditional allowances only.',
     'The 122 to 121 clock sensitivity accounts only for the new successful wait return check. Other clocks, exceptional waits, original custody and new image widths must be charged before any formal release.',
     'The code checks a single wait at whole-millisecond resolution. The exact original still needs a live return, retained sources, dual EOF, failure record and external monitor.'],
   decision=None,formal_R8_approval=None,formal_native_starts=0,formal_native_remaining=1,formal_dispatch_allowed=False,
   formal_actual_overrun='UNKNOWN',role_starts=0,protected_writes=0)
target=HERE/'conditional.json'
data=encode(summary)
if target.exists():assert target.read_bytes()==data
else:create(target,data)
print(json.dumps([ref(target,data),ref(Path(__file__),Path(__file__).read_bytes()),len(failures),assumed,summary['terminal_timeout_interval_test_only']]))
