"""Reconcile V1193 and V1194, including timing counterexamples without rerunning workloads."""
import ast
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
ledger=checked(ROOT/"G2_V1187_PARTIAL_LEDGER_V1.json","dd5dada41a04ce63a1ee7cc8968957ef646924f04adbae29ab7a45f456144718")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1187'
assert prior['acceptance']['sha256']=='d7c2f22c8d815cfa0c7a445301bfd758628be4484dc3c7fbb6ebdadad254331f'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

if not __debug__:raise RuntimeError("assertions required")
ref93=checked(ROOT/'G2_V1193_NATIVE_CAPTURE_QUIET_WINDOW_V1/paired/quiet.actual.json',
              '0699b446f43a595d192118a12215a8e0b1a96a40b2da009b65c96ab2ba7b5d15')
ref94=checked(ROOT/'G2_V1194_NATIVE_SHARED_QUIET_AND_FULL_FRAGMENT_V1/fixture.actual.json',
              '9055ede10ec1e2eb81a36d02997c14892f7899baffaca63e5423c4e01724eb60')
p=doc(ref93)
f=doc(ref94)
first=doc(p['intent'])
second=doc(f['intent'])
for packet in [p,f]:
    assert not packet['formal_dispatch_allowed'] and packet['formal_native_starts']==packet['automatic_retries']==0
assert p['remaining']==f['ordinary_attempts_remaining']==0
assert p['state']=='MEASURED_LOCAL_QUIET_INTERVAL' and f['state']=='PASS_WORKTREE_QUIET_AND_DUAL_FRAGMENT_SOURCE_WINDOW_ONLY'
assert first['source']['sha256']=='b9e4ef7d6e7964f04a4660b49d6fd5ccebfda91be63ebc8fc931f218e077cbeb'
assert second['source']['sha256']=='e7f0682f74ad686d89d062a98ee1a418957ee3f7a3b5ef8b70f73ad7051ff7df'
read(first['source']);read(second['source'])
assert first['anchor']==second['evidence']['ledger']==ledger and first['frozen']==second['evidence']['binding']
assert first['timer_evidence']==second['evidence']['timer']==a['native_V1172_in_person_comparison_and_R8']['readback']
requested=doc(doc(first['timer_evidence'])['result'])['elapsed_ns']
assert requested==19_249_198_100
prev=a['native_V1181_to_V1186_worktree_timed_read_and_retention']
binding=doc(first['frozen'])
assert binding['existing']==prev['worktree'] and binding['revised']==f['worktree_input']==f['actual_reader']['reference']
read(binding['scope'])
old=read(binding['existing'])
new=read(binding['revised'])
lhs=b'ms = min(1000,max(1,remaining // 1_000_000))'
rhs=b'ms = min(0xFFFFFFFE,max(1,remaining // 1_000_000))'
assert old.count(lhs)==1 and new==old.replace(lhs,rhs,1)
assert p['woke_ns']-p['start_ns']==p['elapsed_ns']>=requested
assert p['final_same_window_ns']<int(first['shared']['--work-until'])
quiet={}
body={}
handles=set()
for label,group in p['groups'].items():
    current={}
    for key,lane in group['lanes'].items():
        raw=read(lane['body'])
        assert raw==body.setdefault(key,raw) and lane['eof'] and lane['thread_joined']
        trace=lane['all_timed_result_calls']
        handles.add(trace[0]['handle'])
        assert len({(row['handle'],row['packet'],row['thread']) for row in trace})==1
        assert trace[0]['before']<=p['start_ns'] and trace[-1]['after']>=lane['send_begin_ns']>=p['woke_ns']
        assert all(not row['ok'] and row['status']==258 and not row['returned'] for row in trace[:-1])
        assert trace[-1]['ok'] and trace[-1]['status']==0 and trace[-1]['returned']==len(raw)
        ticks=[v for row in trace for v in (row['before'],row['after'])]
        assert ticks==sorted(ticks)
        assert all(0<row['requested_wait_ms']<35000 for row in trace)
        assert len(trace)-1==lane['first_original_timeout_count']
        current[key]=dict(queries=len(trace),timeouts=len(trace)-1,first_ms=trace[0]['requested_wait_ms'],
                         bytes=len(raw),eof=lane['eof'],same_packet=True)
    total=sum(t['timeouts'] for t in current.values())
    assert total==group['first_packet_timeouts']
    charge,=[row for row in group['charges']['rows'] if row[0]=='GetOverlappedResultEx_capture']
    assert charge[2:]==[total+2,4*(total+2),0,total+2]
    snap=group['snapshot']
    assert snap['live_handles']==snap['process_starts']==0
    quiet[label]=dict(lanes=current,queries=charge[2],timeouts=total,charged_result_bytes=charge[3],
                      extra_SDK_clocks_from_timeouts=2*total,tail_calls=snap['tail_calls'],tail_reads=snap['tail_read_requests'])
assert len(handles)==4
oldq,newq=quiet['existing'],quiet['revised']
assert oldq['tail_calls']-newq['tail_calls']==oldq['timeouts']-newq['timeouts']==38
assert oldq['tail_reads']-newq['tail_reads']==38*4
assert oldq['extra_SDK_clocks_from_timeouts']-newq['extra_SDK_clocks_from_timeouts']==76
s=f['silence']
assert s['end']-s['start']==s['elapsed_ns']>=requested
assert s['same_tuple_in_both_lanes'] and len(set(s['packet_addresses']))==len(set(s['buffer_addresses']))==2
assert s['bytes_per_lane']==247 and f['event_order']==['FIXTURE_OFFER','FIXTURE_TERMINAL']
base=doc(prev['ordinary_evidence']['V1184'])
for label in ('stdout','stderr'):
    lane=f['lanes'][label]
    assert read(lane)==read(base['lanes'][label]) and lane['EOF'] and lane['thread_joined'] and not lane['issue']
    assert lane['bytes']==f['fixture_write_calls_outside_sdk'][label]
assert f['reader_guard_through_end'] and f['all_capture_handles_closed'] and f['actual_reader']['identity']['bytes']==len(new)
assert f['source_window']['live_handles']==196 and f['manager']['peak_handles']==203
assert f['manager']['live_handles']==f['transport']['live_handles']==f['manager']['process_starts']==0
assert f['manager']['clock_reads']==f['transport']['clock_reads']==38040
assert f['remaining_clock_reads']==40000-f['manager']['clock_reads']
charges={row[0]:row[2:] for row in f['manager_charges']['rows'] if row[1]}
issued=charges['ReadFile_capture_overlapped'][0]
immediate=charges['GetOverlappedResult_capture'][0]
timed=charges['GetOverlappedResultEx_capture'][0]
assert issued==sum(f['fixture_write_calls_outside_sdk'].values())+2==timed+immediate==8639
assert timed==8629 and immediate==10
# A timed timeout charges two clocks. Immediate broken pipe can skip the result call.
# Keep the actual charged calls distinct from the number of completed queries.
clk=f['capture_end']['clock_reads']-f['capture_start']['clock_reads']-2
assert clk==timed*2+immediate+2*issued==34546
assert f['capture_end']['tail_read_requests']-f['capture_start']['tail_read_requests']==issued*512+4*(immediate+timed)
# An EOF can bypass GetOverlappedResult. Aggregate counts therefore only bound
# the number of timeouts on the two silent lanes, unlike the V1193 per-call trace.
during={k:s['after'][k]-s['before'][k] for k in ('tail_calls','tail_read_requests','clock_reads')}
assert during==dict(tail_calls=1,tail_read_requests=4,clock_reads=2)
extra=f['actual_reader']['meter_after']
scope_diff={k:extra[k]-f['source_window'][k] for k in ('clock_reads','calls','read_requests','live_handles')}
assert scope_diff==dict(clock_reads=10,calls=10,read_requests=89119,live_handles=1)
assert f['extra_tail_check_clocks']==2
supplementary=scope_diff['clock_reads']+f['extra_tail_check_clocks']+1
clock_basis=a['native_V1160_selected_manager_registration_and_activation_clock']['receipt']
final_basis=a['native_V1169_V1170_conditional_finalization_cost']['result_readback']
oldcost=doc(clock_basis)
route=doc(second['evidence']['route'])['selected_components']
for key in ('StartupPeerLane','AuthorityReferenceChannel','AuthorityRegistration','WindowsHostSDK'):
    assert route[key]['sha256']==oldcost['code_sha256'][key]
    read(route[key])
for key in ('AuthorityReferenceChannel','StartupPeerLane'):
    raw=read(route[key]).decode('utf8')
    block,=[ast.get_source_segment(raw,node) for node in ast.walk(ast.parse(raw))
            if isinstance(node,ast.FunctionDef) and node.name=='read_exact']
    assert 'self.polls_left -= 1' in block and 'self.api.read(' in block and 'read=4' in block
    assert block.count('self.check_time(deadline)')==(2 if key=='StartupPeerLane' else 1)
    assert block.count('self.sdk.moment_ns()')==1
assert 'READ_POLL_CAP = 512' in read(route['StartupPeerLane']).decode('utf8')
assert doc(final_basis)['evidence']['clock']==clock_basis
old_capture=oldcost['measured_capture_only']['clock_reads']
assert old_capture==34532 and supplementary==13
projections={}
for name,case in doc(final_basis)['clock_scenarios'].items():
    other=case['fixed_before_registration_polls']-old_capture
    def estimate(capture,extra_source,quiet_clocks=0):
        selected=other+capture+extra_source+quiet_clocks+6*256
        margin=40000-selected
        before_registration=selected-6*256
        left_if_full_startup=40000-before_registration-4*510
        return dict(conditional_clocks=selected,margin=margin,
                    extra_empty_startup_polls_fitting=max(0,margin//4),
                    max_equal_registration_polls_if_510_empty_startup_polls=(left_if_full_startup//6 if left_if_full_startup>=12 else None),
                    gap_if_510_empty_and_min_two_per_registration=max(0,12-left_if_full_startup),
                    remaining_if_128_startup_and_128_each_registration=40000-before_registration-4*126-6*128)
    projections[name]=dict(observed_1194_substitution=estimate(clk,supplementary),
        no_intermediate_timeout_all_pending=estimate(4*issued,supplementary),
        old_periodic_wait_with_38_timeouts_same_other_terms=estimate(clk,supplementary,76))
assert projections['positive']['observed_1194_substitution']['margin']==23
assert projections['positive_then_guard_close_failure']['no_intermediate_timeout_all_pending']['margin']==4
out=dict(schema='g2-v1195-two-quiet-window-budget-audit/1',state='PAIRED_TIMEOUT_FEES_AND_FULL_FRAGMENTED_PAUSE_RECONCILED',
    anchor=ledger,paired=ref93,integrated=ref94,reader=binding['revised'],prior_reader=binding['existing'],
    reference_duration_ns=requested,paired_duration_ns=p['elapsed_ns'],quiet_groups=quiet,
    instrument_observations_outside_SDK=p['extra_QPC_observations_outside_sdk'],
    integrated_duration_ns=s['elapsed_ns'],integrated_silence_counter_change=during,
    integrated_reader_clock=clk,additional_worktree_guard_clocks=supplementary,
    manager=f['manager'],transport=f['transport'],clock_remaining=f['remaining_clock_reads'],
    full_fragment_results=dict(per_byte_returns=issued-2,reads=issued,timed_queries=timed,immediate_queries=immediate,
                               max_timed_timeouts_ambiguous_from_aggregate=2),
    original_clock_basis=clock_basis,original_final_basis=final_basis,conditional_selected_rows=projections,
    limitations=['V1193 timeout counts are individually recorded. V1194 records aggregate charges, not each wait status.',
       'The 76-clock difference is derived from 38 measured duplicate waits and the two charges per timeout, not from subtracting shared global snapshots.',
       'Both projected registration limits and supplementary source charges are conditional. The runtime still includes V1058 alongside V1193.',
       'One observed quiet interval does not bound the duration of future human review. No official registration, source issuance or terminal handoff.',
       'Fixed prior registration, startup and serialization shape only; additional positive startup reads cost 3, empty polls cost 4 each. No sign-off is inferred.'],
    formal_dispatch_allowed=False,formal_native_starts=0,formal_native_remaining=1,role_starts=0,
    protected_writes=0,attempts_remaining=0,actual_formal_overrun='UNKNOWN',formal_approved_resources=a['formal_approved_resources'])

target=HERE/'clock_reconciliation.actual.json'
body=encode(out)
if target.exists():assert target.read_bytes()==body
else:create(target,body)
print(json.dumps([ref(target,body),ref(Path(__file__),Path(__file__).read_bytes()),projections['positive_then_guard_close_failure']]))
