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
ledger=checked(ROOT/"G2_V1249_PARTIAL_LEDGER_V1.json","c9c6c1f9361a3b7b97b2df578d45566cc3b91c7b27b37fa1d77854716b528982")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1249'
assert prior['acceptance']['sha256']=='d5757676e91322c30e471ac3a35722e2f6bb0a2ea65b06a1b923b5a378ed4400'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

import ast
if not __debug__:raise RuntimeError('assertions required')
basis=a['native_V1193_to_V1195_quiet_and_full_fragment']['readback']
state=doc(basis)
clock=doc(state['original_clock_basis'])
references=clock['references']
route=doc(references['route'])
components=route['selected_components']
names=('WindowsHostSDK','StartupPeerLane','AuthorityReferenceChannel')
sources={k:components[k] for k in names}
for k,row in sources.items():
    assert row['sha256']==clock['code_sha256'][k]
    read(row)
widths=doc(references['frames'])['measured_frame_table'][:2]
assert [x['response_body_bytes'] for x in widths]==[828,697]
lengths={'startup':4096,'observer':828,'issuer':697}
profiles={'wide':(512,256,256),'bounded':(128,128,128)}
modes=('immediate','late','fragmented','empty','one_short')
measurement=checked(ROOT/'G2_V1250_NATIVE_STARTUP_AND_REGISTRATION_READ_COST_V1'/'actual'/'readers.actual.json','93721e78e16bda8c8744ef023ae0aed0f5c589038414a5a0092e279bcf6ecd48')
obs=doc(measurement)
intent=doc(obs['intent'])
assert obs['anchor']==intent['anchor']==ledger and intent['sources']==sources and intent['basis']==basis
assert intent['frames']==references['frames'] and intent['lengths']==lengths
assert intent['profiles']=={k:list(v) for k,v in profiles.items()} and intent['modes']==list(modes)
assert intent['source']['sha256']=='f2b923bded9b6b729181dfe66e19704dd5bb168febb6f7f523bf03cdcc10dd69'
read(intent['source']);read(intent['scope'])
assert obs['state']=='OBSERVED_LOCAL_STARTUP_AND_TWO_REGISTRATION_READERS_ONLY'
assert obs['role_starts']==obs['automatic_retries']==obs['ordinary_attempts_remaining']==0
assert obs['final']['live_handles']==obs['final']['process_starts']==0 and obs['final']['peak_handles']==2
assert obs['last_close_observed']<obs['work']<obs['hard'] and len(obs['cases'])==30

import itertools
tests={}
previous=None
outputs=[measurement,obs['intent']]
prior_time=0
for group,limits in profiles.items():
    for lane,n in zip(lengths,limits,strict=True):
        width=lengths[lane]
        for mode in modes:
            case='_'.join((group,lane,mode))
            rec=obs['cases'][case]
            row=doc(rec)
            outputs.extend((rec,row['body']))
            assert row['begin']>=prior_time and row['end']>row['begin']
            prior_time=row['end']
            assert row['case']==case and row['lane']==lane and row['capacity']==width and row['limit']==n and row['mode']==mode
            pre=row['before'];post=row['after']
            delta={k:post[k]-v for k,v in pre.items() if type(v) is int and post[k]!=v}
            if previous is not None:
                gaps={k:pre[k]-v for k,v in previous.items() if type(v) is int and v!=pre[k]}
                assert gaps==dict(calls=3,tail_calls=2,tail_read_requests=1,clock_reads=5),gaps
            previous=post
            assert pre['live_handles']==post['live_handles']==2 and row['EOF'] and row['reader_closed'] and row['writer_closed']
            failed=mode in ('empty','one_short')
            code='STARTUP_TRANSPORT_POLL_LIMIT' if lane=='startup' else 'AUTHORITY_REFERENCE_POLL_BOUND'
            assert row['first_issue']==(code if failed else None)
            polls=row['polls']
            assert len(polls)==(2 if mode=='immediate' else n) and n-len(polls)==row['attempts_left']
            chunks=[v for v in polls if v>0]
            assert all(type(x) is int and x>=0 for x in polls)
            assert chunks==row['requested'] and len(chunks)==row['sender_calls']
            if mode=='empty':assert not chunks
            elif mode=='one_short':assert chunks==[4] and polls[-1]==4
            elif mode in ('immediate','late'):assert chunks==polls[-2:]==[4,width]
            else:assert chunks==[4]+[1]*(n-2)+[width-n+2]
            wire=width.to_bytes(4,'little')+b'Z'*width
            body=read(row['body'])
            assert body==wire[:sum(chunks)] and len(body)==row['sender_bytes']==row['consumed']
            expected=[]
            for p in polls:
                expected.append(dict(operation='startup_frame_peek' if lane=='startup' else 'reference_channel_peek',
                                calls=1,read=4,write=0,tail=False))
                if p:expected.append(dict(operation='ReadFile',calls=1,read=p,write=0,tail=False))
            assert expected==row['events']
            measured=3*len(polls)+int(failed)+(polls.count(0) if lane=='startup' else 0)
            assert delta==dict(calls=len(expected),read_requests=len(body)+4*len(polls),clock_reads=measured)
            tests[case]=dict(limit=n,polls=len(polls),empty=polls.count(0),positive=len(chunks),refusal=row['first_issue'],
                              elapsed_ns=row['end']-row['begin'],**delta)
assert len(outputs)==62 and {Path(x['path']) for x in outputs}==set(Path(measurement['path']).parent.iterdir())
assert obs['last_close_observed']>=prior_time
# Each startup poll costs one extra clock when empty, registrations charge three regardless.
# Remove the historical two successful startup polls before substituting full traces.
def clocks(group,steps):return sum(tests['_'.join((group,lane,step))]['clock_reads'] for lane,step in zip(lengths,steps,strict=True))
def branches(group):
    stage=[]
    for i,lane in enumerate(lengths):
        for mode in ('empty','one_short'):
            cost=clocks(group,['late']*i+[mode]+['immediate']*(2-i))
            stage.append([lane,mode,cost-6*(2-i)])
    return stage
schedules={}
for g,(start,obs_limit,issuer_limit) in profiles.items():
    ok=clocks(g,['late']*3)
    prefix=branches(g)
    assert ok==4*start-2+3*(obs_limit+issuer_limit)
    assert max(x[2] for x in prefix)==ok+1
    schedules[g]=dict(three_successful_maximum=ok,first_refusal=prefix,
        maximum_including_first_refusal=max(x[2] for x in prefix),
        max_calls=2*(start+obs_limit+issuer_limit),
        requests_if_exact_and_all_polls=sum(lengths.values())+12+4*(start+obs_limit+issuer_limit),
        requests_with_two_maximum_response_budgets=4100+2*832+4*(start+obs_limit+issuer_limit))
original=clock['source_derived_and_measured_clock_rows']
assert sum(original.values())==38400 and original['startup_minimum_two_positive_polls']==6
assert original['capture_reads_results_and_waits']==34532
final=doc(state['original_final_basis'])
old_normal=final['clock_scenarios']['positive']['fixed_before_registration_polls']
old_tail=final['clock_scenarios']['positive_then_guard_close_failure']['fixed_before_registration_polls']
old_caps=clock['cases']['guard_close_failure_and_full_unknown_cap']['fixed_clock_sum_before_polls']
assert old_caps==38400+64+8+72 and old_tail-old_normal==9
assert a['native_V1242_V1243_dual_late_and_return']['charge_delta']['clock_reads']==9
actual=a['native_V1237_to_V1239_return_notice']['worktree']
assert actual==doc(a['native_V1242_V1243_dual_late_and_return']['audit'])['program']
reader=read(actual)
old_reader=read(state['reader'])
def reader_path(body):
    tree=ast.parse(body)
    return [ast.dump(x) for x in tree.body if getattr(x,'name',None) not in (None,'retained_report')]
assert reader_path(old_reader)==reader_path(reader)
assert b'len(line)+2<=1024' in reader
assert 'need(_CLOCK_READS <= 40000,' in read(sources['WindowsHostSDK']).decode()
pending=4*state['full_fragment_results']['reads']
assert pending==34556
extra=state['additional_worktree_guard_clocks']
assert extra==13
outcomes={}
for key,fixed in [('V1170_positive',old_normal),('V1170_positive_plus_guard_failure',old_tail),('V1160_two_full_reserves',old_caps)]:
    rest=fixed-original['capture_reads_results_and_waits']-original['startup_minimum_two_positive_polls']+extra
    rows={}
    for cost_name,capture in [('V1194_observed',state['integrated_reader_clock']),('all_pending_no_intermediate_timeout',pending)]:
        subtotal=rest+capture
        left=40000-subtotal
        branch={}
        for group,cost in schedules.items():
            combo=subtotal+cost['three_successful_maximum']
            branch[group]=dict(selected_with_success=combo,signed_room=40000-combo,
                conservative_shared_reserve_including_one_refusal_check=40000-subtotal-cost['maximum_including_first_refusal'])
        # Common cap n, max(4*n-2+3*n+3*n, first refusal) = 10*n-1.
        equal=(left+1)//10
        assert 2<=equal<512 and 10*equal-1<=left<10*(equal+1)-1
        rows[cost_name]=dict(before_three_read_loops=subtotal,available_for_three=left,
            max_equal_polls_including_refusal_delta=equal,scenarios=branch)
    outcomes[key]=rows
for name,previous in state['conditional_selected_rows'].items():
    k='V1170_positive' if name=='positive' else 'V1170_positive_plus_guard_failure'
    assert outcomes[k]['all_pending_no_intermediate_timeout']['scenarios']['bounded']['signed_room']==previous['no_intermediate_timeout_all_pending']['remaining_if_128_startup_and_128_each_registration']
archived=doc(a['native_V1242_V1243_dual_late_and_return']['audit'])
assert archived['first']=='UNKNOWN_NO_RETRY' and archived['report_delta']['clock_reads']==9
summary=dict(schema='g2-v1251-ordinary-read-loops-and-manager-clock/1',state='POLL_MEASUREMENTS_AND_BRANCH_PROJECTIONS_ONLY',
    anchor=ledger,measurement=measurement,scope=intent['scope'],sources=sources,reader=actual,
    inputs=dict(clock=state['original_clock_basis'],last_report=state['original_final_basis'],capture=basis,registration=references['frames'],
       two_lane_report=a['native_V1242_V1243_dual_late_and_return']['audit']),
    measured=tests,ordinary_meter=obs['final'],read_schedule=schedules,clock_scenarios=outcomes,
    comparison='Equal startup and registration limit n >= 2. Worst successful loop sum 10*n-2. Including a final pre-refusal check gives 10*n-1 for these poll exhaustion shapes.',
    scope_limits=['The 30 observations are explicit read loops over anonymous pipes only, with separately injected fixed bytes. No privilege, live endpoints, registration or active roles are inferred.',
     'Full clock figures substitute the three poll loops into the earlier declared model once. Minimum two startup reads are subtracted. Positive manager widths and close failure after result use V1170, the two 512 KiB reserves are a separate sensitivity only.',
     'The one-refusal accounting conservatively retains the full remainder of each old model. Successful work, failure evidence and refused control may be exclusive in a real execution. Extra capture timeouts, source updates, outer work and every adverse duration are not jointly bounded.',
     'Request ceilings assume registration response budgets of 828+4 apiece, the observed startup frame cap of 4096+4 and no extra pin rechecks. A short registration read can spend request room before returning all bytes.',
     'The candidate poll caps are numeric comparisons only, with no claim of sufficient readiness, delivery or timeout coverage.'],
    formal_approved_resources=a['formal_approved_resources'],formal_native_starts=0,formal_native_remaining=1,
    formal_dispatch_allowed=False,formal_issuer_qualified=False,role_starts=0,automatic_retries=0,ordinary_remaining=0,
    protected_writes=0,actual_formal_overrun='UNKNOWN')
target=HERE/'three_read_loops.json'
out=encode(summary)
if target.exists():assert target.read_bytes()==out
else:create(target,out)
print(json.dumps([ref(target,out),ref(Path(__file__),Path(__file__).read_bytes()),[v['all_pending_no_intermediate_timeout'] for v in outcomes.values()]]))
