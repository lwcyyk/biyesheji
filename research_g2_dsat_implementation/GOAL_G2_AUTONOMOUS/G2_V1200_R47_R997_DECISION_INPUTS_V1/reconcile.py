"""Compare only the archived R997 budgets. No policy or authority issuance."""
import ast
from math import ceil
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
ledger=checked(ROOT/"G2_V1197_PARTIAL_LEDGER_V1.json","d400d1e86787731e532e1583802284b3a1ed89eb10b4f6af766ad2d065b48653")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1197'
assert prior['acceptance']['sha256']=='a774334d13f150f9dbc54382aa3d1ead5b37ebc0c27745a45cf796ab2221c88a'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

if not __debug__:raise RuntimeError('assertions required')
sources={}
def get(name,path,key):
    sources[name]=checked(ROOT/path,key)
    return doc(sources[name])
shape=get('R812_width','G2_V1199_R47_WIRE_BOUNDS_AND_LIMITS_V1/wire_cost.actual.json',
        '7c967b10202d2774f9f28d41398d9bf4819b132359da026a85560a0e4379db0c')
sources['R812_audit']=checked(ROOT/'G2_V1199_R47_WIRE_BOUNDS_AND_LIMITS_V1/verify.py',
 '492efa6b5be87d040485ddec52808c603265fa51a1051c7c20b49e6ada01eb84')
legacy=get('field_catalogue','G2_V858_R47_RESOURCE_EVIDENCE_DRAFT_V1/resource.evidence.unapproved.json',
           'e53d215c20e1b22bcb5364f546d798d88ceb72aa67cb794d9d3b9bfb11d85543')
timeout=get('timeout','G2_V1032_R47_R997_SAME_ATTEMPT_TIMEOUT_OWNER_BUDGET_V1.actual.json',
            '393ccbf702ef8006e2db82b755cd572e049b1effb01cb38efae709f33f6e1d36')
assert shape['anchor']==ledger and not shape['observer_probe_repeated']
prior=shape['input_refs']
sources.update(policy=prior['policy'],R997=prior['supervisor'],driver=prior['driver'],step=prior['archive'],
               fixed=prior['R1_prior'],old_unknown=shape['original_unknown'],suggested_patch=shape['proposed_correction'])
policy=doc(sources['policy'])
catalogue=doc(policy['runtime_origin_lock'])
driverlock=doc(policy['driver_execution_lock'])
source=read(sources['R997']).decode('utf8')
assert sources['R997']['sha256']==policy['supervisor_sha256']==catalogue['supervisor_sha256']
assert sources['driver']['sha256']==catalogue['driver_sha256']
assert not policy['approved'] and not policy['execution_authorized'] and not driverlock['approved']
assert all(r['approved_maximum'] is None for r in policy['resources']) and all(v is None for v in driverlock['limits'].values())
assert not catalogue['closure_verified']
inner=doc(sources['step'])
normal_pair=doc(inner['marker_pair'])
normal_info=doc(normal_pair['sources'][0])
slow=doc(timeout['sources'][1])
assert slow['local_supervisor']['sha256']==normal_info['same_local_R997']['sha256']==policy['supervisor_sha256']
assert read(slow['local_supervisor'])==read(normal_info['same_local_R997'])==read(sources['R997'])
assert 'self.samples < self.policy["observer"]["max_samples"]' in source
assert 'observer["poll_ms"] <= 1000' in source
assert 'remaining_ms = self.remaining_ticks(seconds, cleanup=cleanup) * 1000 // self.frequency' in source
def canonical(row):
    return json.dumps(row,sort_keys=True,separators=(',',':'),ensure_ascii=True,allow_nan=False).encode()
def witness(name,scope,bodyref,interval):
    code=read(scope).decode('utf8')
    assert 'API_CAP = 8192' in code and 'RSS_BYTES = 256 * 1024 * 1024' in code
    assert '"max_samples": 128, "poll_ms": '+str(interval)+',' in code
    assert '"attribute_buffer_bytes": 4096, "pipe_buffer_bytes": 8192' in code
    assert '"pipe_chunk_bytes": 4096, "max_drain_chunks": 16' in code
    sources[name+'_fixture']=scope
    sources[name+'_original']=bodyref
    raw=read(bodyref)
    records=[]
    prefix='0'*64
    for i,line in enumerate(raw.splitlines(keepends=True),1):
        row=json.loads(line)
        assert line==canonical(row)+b'\n'
        assert row['seq']==i and row['previous_sha256']==prefix
        prefix=digest(canonical({k:v for k,v in row.items() if k!='sha256'}))
        assert prefix==row['sha256']
        records.append(row)
    assert records[0]['stage']=='ADMITTED' and records[-1]['stage']=='FINAL_RECEIPT'
    initial=records[0]['value']
    last=records[-1]['value']
    assert all(initial[x]==last[x] for x in ('supervisor_pid','supervisor_creation_time','QPC_start'))
    polls=sum(t['stage']=='RESOURCE_SAMPLE' for t in records)
    samples=[t['value'] for t in records if t['stage'].startswith('RESOURCE_')]
    assert len(samples)==polls+2
    measured=sum(last['parent_overhead']['api_calls'].values())
    assert last['parent_overhead']['api_calls']['WaitForSingleObject']==polls
    pre=sum(initial['PRE_QPC_COST']['preflight_clock_queries'].values())
    tail=last['accounting']['post_receipt_operations']['wrapped_QPC_calls_upper']
    projected=measured-pre+inner['conditional_explicit_R2']['preflight_clock_upper_success_under_assumptions']+tail
    first_seconds=(samples[0]['qpc']-initial['QPC_start'])/initial['QPC_frequency']
    return dict(poll_ms=interval,sample_count=len(samples),waits=polls,first_sample_seconds=first_seconds,
        last_sample_seconds=(samples[-1]['qpc']-initial['QPC_start'])/initial['QPC_frequency'],
        preflight_included=pre,observed_queries_to_final_snapshot=measured,after_snapshot_selected=tail,
        replace_only_preflight_and_add_selected_tail=projected,conditional_remaining_vs_8192=8192-projected,
        observed_memory=last['process_memory_peak'],job_peak_commit=last['job_memory_peak']['JobPeakMemoryUsage'],
        child_exit=last['child_exit_code'],termination_requested=last['termination_requested'])
normal=witness('normal',normal_info['cases']['normal']['entry'],normal_pair['sources'][9],200)
late=witness('late',slow['entry'],timeout['sources'][7],1000)
assert normal['child_exit']==0 and not normal['termination_requested']
assert late['termination_requested'] and normal['waits']==13 and late['waits']==90
assert normal['preflight_included']==late['preflight_included']==4464
# Successful clock-slice replacement only; there is no claim that two schedules are interchangeable.
assert inner['max_samples']==128 and policy['time']==dict(work_seconds=90,read_seconds=115,hard_seconds=120,
    work_cutoff_action='TERMINATE_OWNED_JOB')
time_comparison={}
for ms in (200,1000):
    counts={}
    for k,t in [('work',90),('collect',115)]:
        waits=ceil((t-late['first_sample_seconds'])*1000/ms)
        counts[k]=dict(ideal_full_waits_to_target=waits,ideal_samples_with_two_bookends=waits+2,
                       slot_margin=128-(waits+2))
    time_comparison[str(ms)]=counts
assert time_comparison['200']['work']['slot_margin']<0 and time_comparison['1000']['collect']['slot_margin']>0
assert normal['conditional_remaining_vs_8192']>0 and late['conditional_remaining_vs_8192']>0
fixed=shape['prior_fixed_counts']
cost=shape['scenario_with_one_more_file']
pre=inner['fixed_preflight_caps']
config=inner['selected_sizing']
t20=inner['proposed_T20_parent']
runtime_size=sum(x['bytes'] for x in catalogue['files'])
assert len(catalogue['files'])==152 and runtime_size==47549520
cumulative=shape['child_output_slot_sum']+config['witness_bytes']+1024
assert cumulative==1459200
cond={
 'R1':dict(callback_arms=fixed['fault_callback_arms'],virtual_clock_assignments=fixed['virtual_clock_assignments'],
           configuration_operations=fixed['named_target_namespace_install_and_restore_upper']),
 'R2':dict(model_api_calls=cost['model_api_calls'],child_native_api_calls=cost['child_native_api_calls'],
           observation_events=cost['observation_events'],pre_qpc_io_attempts=pre['io_attempts'],
           pre_qpc_read_requested_bytes=pre['read_requested'],pre_qpc_read_returned_bytes=pre['read_requested'],
           pre_qpc_runtime_files=len(catalogue['files']),pre_qpc_runtime_source_bytes=runtime_size,
           supervisor_api_calls=pre['supervisor_api_calls'],supervisor_samples=inner['max_samples'],
           t20_parent_calls=t20['file_calls_upper'],t20_parent_read_requested_bytes=t20['read_requested_ceiling']),
 'R3':dict(attribute_buffer_bytes=4096,fixture_total=55,lock_total=55,job_count=1,pipe_buffer_bytes=2*8192,
           root_child_count=1,supervisor_handles=9),
 'R4':dict(driver_directories=2,supervisor_directories=1),
 'R5':dict(child_commit_bytes=256<<20,job_commit_bytes=256<<20,child_peak_working_set_bytes=256<<20,
           supervisor_peak_working_set_bytes=256<<20),
 'R6':dict(child_payload_bytes=shape['child_output_slot_sum'],joint_payload_bytes=cumulative),
 'R7':dict(stderr_raw_bytes=config['raw_stderr'],stdout_raw_bytes=config['raw_stdout'],
           supervisor_failure_stdout_bytes=1024,supervisor_witness_bytes=config['witness_bytes']),
 'R8':dict(poll_ms=1000,wall_seconds=120)}
for item in legacy['records']:
    group=item['resource']
    assert set(cond[group])==set(item['known_required_policy_limit_fields'])
    assert all(k in source or k.startswith('pre_qpc_') or k.startswith('t20_parent_') for k in cond[group])
    assert all(type(x) is int and x>0 for x in cond[group].values())
assert '["supervisor_handles"] >= 9' in source
assert 'len(self.events) >=' in read(sources['driver']).decode('utf8')
mapping,=[n.value for n in ast.walk(ast.parse(source)) if isinstance(n,ast.Assign)
          and any(getattr(t,'id',None)=='mappings' for t in n.targets)]
mapped={k:cond['R'+str(i+1)][field] for k,(i,field) in ast.literal_eval(mapping).items()}
assert set(mapped)==set(driverlock['limits']) and len(mapped)==9
assert mapped['cumulative_native_payload_bytes']==933888
limits={
 'R1':'V874 fixed callbacks, clock assignments and namespace operations only; the configuration count is limited to 8 attributes installed and restored over 55 contexts.',
 'R2':'Driver projections hold only for the V1070 event shape, one additional evidence file and approval path depth <=10. Preflight limits are conditional on V1174. Additional failures and complete post-launch timing remain open.',
 'R3':'9 is a minimum gate for the supervisor only; it does not include the source holder, archive process or all concurrent memory.',
 'R4':'Three named Driver and supervisor directory creations only. Count the outer directories independently.',
 'R5':'The four equal numerical thresholds come from the two fixtures. Job commit limits apply to the child. The supervisor and child working-set thresholds are sampled. They do not establish enforcement or a simultaneous whole-tree bound.',
 'R6':'Inner slot sum, including the fallback once. Full outer, repeated or failed writes remain outside this subtotal.',
 'R7':'Historical per-lane and inner reservations. Complete tracebacks and all new outer archives must fit. See the conditional encoding counterexample.',
 'R8':'1000 ms was observed in the V997 timeout fixture. Ideal wait counts omit overhead, near-zero final waits and asynchronous failure. The original timeout archive remains UNKNOWN_NO_RETRY.'}
for k in cond:assert k in limits
summary=dict(schema='g2-v1200-r997-nonexecutable-review/1',state='CONDITIONAL_NUMBERS_ONLY_NOT_READY_FOR_GRANT',
    anchor=ledger,refs=sources,case_limits_and_observations=dict(normal=normal,timeout=late),
    same_timeout_first_sample_ideal_sensitivity=time_comparison,fields=sum(len(q) for q in cond.values()),
    candidate_numbers=cond,driver_mappings=mapped,scope_limits=limits,formal_approved_resources=a['formal_approved_resources'],
    undecided={k:None for k in cond},approval_record=None,execution_authorized=False,
    full_envelope_closed=False,historical_timeout=timeout['V997_R8_observed']['archive_disposition'],
    actual_formal_overrun='UNKNOWN',formal_native_starts=0,formal_native_remaining=1,formal_R47_starts=0,formal_R56='NOT_RUN',
    formal_dispatch_allowed=False,new_process_starts=0,protected_writes=0)

target=HERE/'resources.review-only.json'
body=encode(summary)
if target.exists():assert target.read_bytes()==body
else:create(target,body)
print(json.dumps([ref(target,body),ref(Path(__file__),Path(__file__).read_bytes()),summary['fields'],len(mapped)]))
