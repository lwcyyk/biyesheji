"""Read the archived V1179 bytes only. Does not import any role or run the fixture."""
from copy import deepcopy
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
ledger=checked(ROOT/"G2_V1178_PARTIAL_LEDGER_V1.json","c03681416c35b545f5ebb9b0fa295d8d5439c5ece4bd11149cabcd3a6ae1cb7e")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1178'
assert prior['acceptance']['sha256']=='764d0e605f70879048bcc8c5d8327f7834b9307488db0e9b6394ad200ca19af6'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

if not __debug__:raise RuntimeError('assertions required')
d=ROOT/'G2_V1179_NATIVE_DUAL_PENDING_BODY_SAME_CLOCK_V1'
intent=checked(d/'outside.intent.json','912d6fe141832402c1a99ce1be35718da6fb7eba092f91dacf2a1065f1ecf987')
outside_ref=checked(d/'outside.actual.json','dac0a93f966b5343e3b4087bd1d860955bf03d7db46f92d916d2965557a7074e')
launch_ref=checked(d/'outside.started.json','70f314b704fa23365a4bb812bff0fac3bdff236a1d12657efccdc1706377c309')
outside=doc(outside_ref)
launch=doc(launch_ref)
offered=doc(intent)
scope=doc(offered['plan'])
assert scope['anchor']==ledger and offered['source']==scope['source']
assert scope['helper_basis']==a['native_V1107_actual_sources_and_capture_shared_clock']['checker']
assert not scope['start_formal_roles'] and scope['ordinary_children']==offered['ordinary_harness_limit']==1
assert offered['automatic_retries']==scope['automatic_retries']==outside['automatic_retries']==0
for k in ('scope','source','helper_basis'):read(scope[k])
assert outside['original_wait_exit']==0 and read(outside['stderr'])==b''
first_out,end_out=map(json.loads,read(outside['stdout']).splitlines())
receipt=doc(first_out['receipt'])
actor=doc(end_out['actor_after_close'])
assert actor['fixture']==first_out['receipt']
assert receipt['ordinary_actor']['pid']==launch['pid']==outside['ordinary_harness_pid']
first=doc(receipt['first_cutoff'])
assert first['state']=='UNKNOWN_NO_RETRY' and first['child_live'] and first['retained_packets']==2
assert receipt['state']==first_out['state']=='UNKNOWN_NO_RETRY_LATE_BODY_DUAL_EOF_ORIGINAL_RELEASED'
assert receipt['intent']==first['intent']
spec=doc(first['intent'])
assert spec['frozen']==offered['plan'] and spec['source']==offered['source']
assert receipt['source_route']==a['native_V1150_current_console_draft_and_ordinary_source_window']['source_route']
route=doc(receipt['source_route'])
assert spec['manager']==route['current_eight_role_records']['PositiveManager']
assert first['sources_still_held']==receipt['runtime_sources_rechecked']==167
assert receipt['same_manager_budget'] and not receipt['renewed_deadline'] and not receipt['independent_external_finisher']
assert receipt['original_handles_closed'] and receipt['exit']==0
born=doc(first['birth'])
assert born['birth']==receipt['birth'] and receipt['birth']['exited']==0 and born['initial_handle']>0
term=receipt['terminal']
assert term['same_original_handle'] and term['exited']>term['created']
assert all(term[k]==receipt['birth'][k] for k in ('pid','created','image','in_job'))
start,cut,hard=spec['start_ns'],spec['work_until_ns'],spec['tail_until_ns']
assert cut==receipt['work_until_ns']==start+8_000_000_000
assert hard==receipt['tail_until_ns']==actor['outer_deadline_ns']==cut+12_000_000_000
assert outside['before_ns']==launch['before']<launch['returned']<=start<born['at_ns']<cut
stamp=receipt['first_record_readback_ns']
assert cut<=first['at_ns']<=stamp<=receipt['manager_closure_ns']<=actor['after_context_ns']<=outside['after_wait_ns']<hard
assert actor['closure_in_window'] and end_out['within_window']
assert hard-receipt['manager_closure_ns']==first_out['margin']==receipt['manager_margin_ns']
prefixes={'stdout':b'out-before\n','stderr':b'err-before\n'}
expected={'stdout':bytes(range(251))*3,'stderr':bytes(range(255,-1,-1))*4+b'end'}
assert set(receipt['streams'])==set(first['lanes'])==set(expected)
for k in ('packet_address','buffer_address','thread','original_pipe','original_event'):
    assert len({r['packet'][k] for r in first['lanes'].values()})==2

def validate(lane,x,raw):
    original=first['lanes'][lane]
    before=prefixes[lane]
    result=x['result']
    assert original['observed_ns']>=cut and original['observed_ns']<=first['at_ns']
    assert original['issue']==dict(type='HostUnknown',message='CAPTURE_OVERLAPPED_DEADLINE')
    assert not original['eof'] and original['issued']==2 and original['packet']['requested']==512
    assert original['prefix_sha256']==digest(before) and original['prefix_bytes']==len(before)
    assert result['original_at_result']==original['packet'] and result['thread']==original['packet']['thread']
    width=result['original_returned']
    assert 0<width<=512 and result['original_error']==0
    assert result['initial_issue_preserved'] and result['eof']
    assert raw==before+expected[lane] and len(raw)==x['file']['bytes'] and digest(raw)==x['file']['sha256']
    assert digest(raw[len(before):len(before)+width])==result['original_body_sha256']
    reads=result['later_reads']
    assert reads and reads[-1]['returned']==0 and all(0<t['returned']<=512 for t in reads[:-1])
    assert len(before)+width+sum(t['returned'] for t in reads)==len(raw)
    instants=[stamp,result['result_ns'],*[t['at_ns'] for t in reads],result['terminal_ns'],x['archive_readback_ns'],receipt['manager_closure_ns']]
    assert instants==sorted(instants) and max(instants)<hard
    return dict(file=x['file'],issuing_thread=result['thread'],prefix=len(before),original_body=width,
                new_read_returns=[t['returned'] for t in reads],eof=True,
                would_lose_if_original_result_discarded=width,
                work_cut_to_original_result_ns=result['result_ns']-cut,
                work_cut_to_EOF_ns=result['terminal_ns']-cut,unaccounted_bytes=0)
streams={}
controls={}
for lane,x in receipt['streams'].items():
    raw=read(x['file'])
    streams[lane]=validate(lane,x,raw)
    rejected=[]
    for flag in ('wrong_packet','changed_thread','lost_first_completion','EOF_missing','late_archive','absent_prefix'):
        bad=deepcopy(x)
        data=raw
        result=bad['result']
        if flag=='wrong_packet':result['original_at_result']['packet_address']+=1
        if flag=='changed_thread':result['thread']+=1
        if flag=='lost_first_completion':data=raw[:11]+raw[523:]
        if flag=='EOF_missing':result['later_reads'].pop()
        if flag=='late_archive':bad['archive_readback_ns']=hard
        if flag=='absent_prefix':data=raw[11:]
        try:validate(lane,bad,data)
        except AssertionError:rejected.append(flag)
        else:raise AssertionError(flag)
    controls[lane]=rejected
begin=first['meter']
end=receipt['manager_budget']
other=actor['transport_after_context']
assert end['live_handles']==other['live_handles']==other['process_starts']==0
assert begin['live_handles']==202 and begin['process_starts']==end['process_starts']==1
assert begin['clock_reads']<end['clock_reads']<other['clock_reads']<=40000
cost={k:end[k]-begin[k] for k in ('calls','tail_calls','read_requests','tail_read_requests','write_requests','tail_write_requests')}
assert cost==dict(calls=0,tail_calls=717,read_requests=0,tail_read_requests=80860,write_requests=0,tail_write_requests=1)
assert spec['formal_native_starts']==first['formal_native_starts']==receipt['formal_native_starts']==0
# Different ledgers: disjoint SDK operation counts may be added; global clock reads are shared.
selected={k:end[k]+other[k] for k in cost}
selected['clock_reads_at_actor_close']=other['clock_reads']
evidence=[intent,launch_ref,outside_ref,outside['stdout'],outside['stderr'],first_out['receipt'],end_out['actor_after_close'],
          first['birth'],first['intent'],receipt['first_cutoff'],*[x['file'] for x in receipt['streams'].values()]]
assert len(evidence)==len({k['path'] for k in evidence})==12
summary=dict(schema='g2-v1180-late-original-independent-archive-readback/1',
    state='PRESERVED_FIRST_UNKNOWN_BOTH_ORIGINAL_BODY_RETURNS_AND_EOF_VERIFIED',anchor=ledger,
    scope=scope['scope'],source=scope['source'],frozen=offered['plan'],archive=evidence,
    original_cutoff=receipt['first_cutoff'],first_verdict=first['state'],late_result=first_out['receipt'],
    actor_close=end_out['actor_after_close'],ordinary_child=term,ordinary_exit=receipt['exit'],
    streams=streams,offline_rejections=controls,issuer_harness_wait_exit=outside['original_wait_exit'],
    manager_after_cutoff_delta=cost,selected_sdk=selected,first_live_handles=begin['live_handles'],
    final_manager_handles=end['live_handles'],final_actor_handles=other['live_handles'],
    first_seal_readback_after_work_ns=stamp-cut,manager_closed_after_work_ns=receipt['manager_closure_ns']-cut,
    actor_closed_after_work_ns=actor['after_context_ns']-cut,outer_observed_after_work_ns=outside['after_wait_ns']-cut,
    outer_wait_return_margin_ns=hard-outside['after_wait_ns'],same_sdk_tail_ns=hard-cut,
    retained_artifacts_bytes=sum(x['bytes'] for x in evidence),ordinary_remaining=0,
    limits=['First UNKNOWN is immutable. One ordinary in-Job writer, fixed prefixes, two outstanding packets, then a cooperative exit.',
            'The standard reader was called in the work window by the fixture. The published Manager defaults to tail reads and still lacks this recovery binding.',
            'No separate live custodian. The outer wait is timestamped after return, not independently enforced. The 12 artifacts are an inventory, not a formal R7 limit.',
            'The issuer controller, formal observer and independent approval were not started. The archival reads, launch preparation and child I/O are outside the SDK totals.'],
    new_role_starts=0,formal_native_starts=0,formal_native_remaining=1,formal_dispatch_allowed=False,
    formal_R56='NOT_RUN',formal_28_54='NOT_RUN',goal_complete=False)

target=HERE/'late_body_readback.actual.json'
raw=encode(summary)
if target.exists():assert target.read_bytes()==raw
else:create(target,raw)
print(json.dumps([ref(target,raw),ref(Path(__file__),Path(__file__).read_bytes()),summary['outer_wait_return_margin_ns']]))
