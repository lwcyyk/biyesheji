"""R997 offline work-call and byte accounting. No live policy, role, grant or replay."""
import ast
from copy import deepcopy
from collections import Counter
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
ledger=checked(ROOT/"G2_V1173_PARTIAL_LEDGER_V1.json","c059528b3f2f016f42aacf99ed04893466ecefc5dceb3cf08ce6989bf2c07349")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1173'
assert prior['acceptance']['sha256']=='c0567c991a019e54a254a9ae55580d42b2416b0f335c380cc62c82703651b67c'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

if not __debug__:raise RuntimeError('assertions required')
source=a['r47_V1162_V1163_current_origin_policy_and_selected_reads']
binding=doc(source['policy_readback'])
policy=doc(source['current_unsigned_policy'])
catalogue=doc(source['current_catalogue'])
sample=doc(source['sample_costs'])
assert not policy['approved'] and not policy['execution_authorized'] and not catalogue['approved']
assert policy['runtime_origin_lock']==source['current_catalogue']
assert all(row['approved_maximum'] is None for row in policy['resources'])
assert sample['current_first_refusal']=='RESOURCE_LIMIT_NOT_APPROVED'
supervisor={k:binding['physical_supervisor'][k] for k in ('path','sha256','bytes')}
assert supervisor['sha256']==policy['supervisor_sha256']==catalogue['supervisor_sha256']
raw=read(supervisor)
s=raw.decode('utf8')
tree=ast.parse(s)
lock=doc(policy['driver_execution_lock'])
assert not lock['approved'] and not lock['execution_authorized']
assert policy['driver_execution_lock']==binding['original_driver_execution_lock']
prior_inputs={}
def original(n,pattern,pin):
    f,=ROOT.glob('G2_V'+str(n)+'_R47_*/'+pattern)
    x=checked(f,pin)
    prior_inputs[f.name]=x
    return x
arch=doc(original(920,'retention_controls.actual.json','01459a138d131761a342e61e917d46754636fde9bf64704770b213605fe91150'))
v919=doc(arch['inner_envelope'])
v918,v917,v916=[doc(v919['sources'][k]) for k in ('V918','V917','V916')]
v915,v914=[doc(v916[k]) for k in ('V915','V914')]
assert v918['sources']['V917']==v919['sources']['V917'] and v917['sources']['V916']==v919['sources']['V916']
prior_source=read(v919['sources']['supervisor']).decode('utf8')
# Identify the full common portion without normalizing any function body in it.
def common(text):return text[text.index('class SECURITY_ATTRIBUTES'):text.index('            output.close_file()')]
assert common(s)==common(prior_source)
assert s.count('            output.close_file()')==1 and 'if not completed_successfully:' in s
scripts={915:'c72aa528ac54dc66839f64d44e8c1a1d87dc557a54ffe67554401621b3ba2fde',
         916:'06359c1a5b258ce8c382f878f079483d5db078247936a85a3ef4d1a68a80fdce',
         917:'29660f0451d325c098415500ba836fd6e789de21df7cad2409fe00ce63a844e7',
         918:'6007cacdb7b9c53907a5ea160a48a94bf578de30081e906bf2b72c313a1ecffa',
         919:'59dd3ac278f95ef764bd5f584cb8a57a97e78bb690310f47775154820cd9392c'}
def arithmetic(n):
    info=original(n,'check*.py',scripts[n])
    mod=ast.parse(read(info))
    include=[]
    for node in mod.body:
        if isinstance(node,ast.FunctionDef) and node.name not in {'main','pin','pinned'}:include.append(node)
        elif isinstance(node,ast.Assign):
            try:ast.literal_eval(node.value)
            except (ValueError,TypeError):continue
            include.append(node)
    ns=dict(ast=ast,deepcopy=deepcopy,json=json,Path=Path,PureWindowsPath=Path,
            U128=2**128-1,U64=2**64-1,U32=2**32-1)
    exec(compile(ast.Module(body=include,type_ignores=[]),info['path'],'exec'),ns)
    return SimpleNamespace(**ns)
from types import SimpleNamespace
samples,loop,terminal,admit,final=map(arithmetic,range(915,920))
assert samples.verify_call_account(s,tree)==v915['work_call_bounds']
loop.verify_flow(raw)
terminal.source_check(raw)
const=lambda key:terminal.constant(tree,key)
assert const('EVIDENCE_BYTES')==2097152 and const('FAILURE_STDOUT_CAP')==1024
sizing=v914['fixture_parameters']
caps=v918['selected_preflight_caps']
limit=v915['fixed_model_max_samples']
assert sizing['supervisor_native_calls']==caps['supervisor_api_calls']==8192
assert sizing['reserved_cleanup_calls']==const('CLEANUP_API_RESERVE')==32
controls,names,columns,system_upper=admit.path_and_read_shape(raw)
assert (controls,system_upper)==(20,22)
runtime=catalogue['files']
assert len(runtime)==len({Path(t['path']) for t in runtime})==len({t['identity'] for t in runtime})==152
actual=sample['runtime']['source_rows']
for f,r in zip(runtime,actual,strict=True):
    assert r['sha256']==f['sha256'] and r['file_size_before']==f['bytes']
    if 'system_metadata_buffer_requests' in r:assert r['file_identity']==f['identity']
assert sum('system_metadata_buffer_requests' in t for t in actual)==system_upper
paths={digest(str(Path(name)).encode()):Path(name) for name in
       [*[f['path'] for f in runtime],*lock['input_pins'],supervisor['path'],policy['driver_execution_lock']['path']]}
def cost(rows):
    total=Counter()
    for row in rows:
        path=paths[row['path_sha256']]
        meta=row.get('system_metadata_buffer_requests',0)
        if row['kind']=='pe':
            assert row['read_calls']==2 and row['read_requested']==row['read_returned']==70
            attempts=5
        else:
            size=row['file_size_before']
            assert row['eof'] and row['read_returned']==row['hashed_bytes']==size
            assert row['read_calls']==(size+65535)//65536+1
            assert row['read_requested']==size+1+int(size%65536!=0) and meta in (0,96)
            attempts=3*len(path.parts)+6+row['read_calls']+4*int(meta>0)
        assert row['close_status']=='RETURNED_SUCCESS'
        total.update(attempts=attempts,files_opened=1,read_requested=row['read_requested']+meta,read_returned=row['read_returned']+meta)
    return total
other=sample['other_control_read_calls']['source_rows']
for kind,rows in (('runtime',actual),('other_control_read_calls',other)):
    assert all(sample[kind]['explicit_IO'][k]==n for k,n in cost(rows).items())
locked_path=Path(policy['driver_execution_lock']['path'])
unchanged=[r for r in other if paths[r['path_sha256']]!=locked_path]
assert len(unchanged)==14 and sum(r['kind']=='control' for r in unchanged)==13
for row in unchanged:
    if row['kind']!='pe':
        name=str(paths[row['path_sha256']])
        assert row['sha256']==(supervisor['sha256'] if name==supervisor['path'] else lock['input_pins'][name])
fixed=cost(actual+unchanged)
varying=['policy','approval_record','resource_bound_certificate','runtime_origin_lock',
         'driver_execution_lock','child_approval_response','evidence_bound_certificate']
assert controls-13==len(varying)==7
# Successful unchanged paths, including all components. Extra checks only increase clock use.
# Each non-close ExplicitIO call invokes one deadline check. Initial QPF and QPC cost two.
min_clock=2+fixed['attempts']-fixed['files_opened']
assert 'ExplicitIO(preflight_deadline.admit' in s and 'self.preflight_admit(WORK_SECONDS)' in s
assert 'api.counts.update(preflight_clock_counts)' in s and 'if operation == "close" else 1' in s
# Control files may each reach 2 MiB. Count path checks with <=10 parts including drive.
# The largest aligned body consumes 32 full reads + 1 EOF byte. All shorter bodies fit.
depth=10
variable_read=const('EVIDENCE_BYTES')
for f in (source['current_unsigned_policy'],source['current_catalogue'],policy['driver_execution_lock']):
    assert len(Path(f['path']).parts)<=depth
for path in (Path(policy['output_root']),Path(lock['output_root']).parent):assert len(path.parts)<=depth
extra_path_checks=3*(3*depth+2)+2*(3*depth+1)
pre_requests=fixed['read_requested']+len(varying)*(variable_read+1)
pre_attempts=fixed['attempts']+len(varying)*(3*depth+6+33)+extra_path_checks
byte_slack=caps['read_requested']-pre_requests
extra_reads=min(byte_slack//65536,caps['io_attempts']-pre_attempts)
assert extra_reads>=0
pre_upper=pre_attempts+extra_reads
clock_upper=2+pre_upper-(len(varying)+fixed['files_opened'])
assert min_clock<=clock_upper<sizing['supervisor_native_calls']-sizing['reserved_cleanup_calls']
assert pre_requests+extra_reads*65536<=caps['read_requested']<pre_requests+(extra_reads+1)*65536
# A one-byte data return at the start of a long file adds at most one 64 KiB accounting unit.
# The threshold is a sufficient allowance for additional data calls, not a predicted failure.
read_scope=dict(fixed_rows=fixed,varying_document_names=varying,max_path_parts_including_drive=depth,
    extra_path_attempts_upper=extra_path_checks,variable_document_cap_each=variable_read,
    request_upper_before_extra_data_reads=pre_requests,attempt_upper_before_extra_data_reads=pre_attempts,
    preflight_request_slack_bytes=byte_slack,extra_body_read_calls_covered=extra_reads,
    with_extra_reads_request_upper=pre_requests+extra_reads*65536,with_extra_reads_attempt_upper=pre_upper,
    preflight_clock_floor_from_fixed_items=min_clock,preflight_clock_upper_success_under_assumptions=clock_upper,
    remaining_work_API_after_preflight_lower=8192-32-clock_upper,
    remaining_work_API_after_preflight_upper=8192-32-min_clock)

# Read both V1070 original witness streams, restricting the short write to its confirmed prefix.
evidence=a['r47_V1070_V1071_r997_same_clock_original_marker_closure']['raw_evidence']['V1071']
pair=doc(evidence)
assert pair['supervisor_sha256']==supervisor['sha256']
chain={}
for case in ('normal','first_failure'):
    info,=[j for j in pair['sources'] if Path(j['path']).name=='archive.summary.actual.json' and Path(j['path']).parent.name==case]
    archive=doc(info)
    rec=archive['receipt']
    assert archive['formal_starts']==0
    file=Path(info['path']).parent/'supervisor_writes'/'SUPERVISOR_WITNESS.jsonl'
    witness=checked(file,rec['witness_sha256'])
    kept=read(witness)
    if case=='normal':
        prefix=len(kept)
        assert prefix==rec['witness_bytes']
        suffix=0
    else:
        prefix=rec['confirmed_prefix_bytes']
        suffix=rec['uncertain_requested_bytes']
        assert rec['disposition']=='UNKNOWN_NO_RETRY' and len(kept)-prefix==512
        assert prefix+suffix==rec['charged_bytes'] and suffix==18061
    head='0'*64
    lines=kept[:prefix].splitlines(keepends=True)
    parsed=[]
    for j,line in enumerate(lines,1):
        row=json.loads(line)
        assert terminal.canonical(row)+b'\n'==line
        assert row['previous_sha256']==head and row['seq']==j
        head=digest(terminal.canonical({k:v for k,v in row.items() if k!='sha256'}))
        assert head==row['sha256']
        parsed.append(row)
    assert parsed[0]['stage']=='ADMITTED' and parsed[0]['value']['supervisor_pid']==rec['original_terminal']['pid']
    qpc=parsed[0]['value']['PRE_QPC_COST']['preflight_clock_queries']
    phase,=[r['value'] for r in parsed if r['stage']=='T20_PHASE_READBACK']
    assert len(phase['files'])==8
    state_file,=list(file.parents[1].rglob('STATE_WITNESS.json'))
    state_data=read(checked(state_file,phase['state_witness_sha256']))
    original_t20=[ref(state_file,state_data)]
    event_rows={}
    for leaf,entry in phase['files'].items():
        assert Path(leaf).name==leaf
        info_row=checked(state_file.parent/leaf,entry['sha256'])
        assert info_row['bytes']==entry['bytes']
        original_t20.append(info_row)
        event_rows[leaf]=entry['events']
    assert sum(v['bytes']+1 for v in original_t20)==phase['read_requested_bytes']
    assert terminal.model_path(str(state_file),9)['file_calls_upper']==phase['file_io_calls']
    if case=='normal':
        assert parsed[-1]['stage']=='FINAL_RECEIPT'
        opening=parsed[0]
        closing=parsed[-1]
        normal_final_bytes=len(lines[-1])
        nonfinal=prefix-normal_final_bytes
    else:
        assert parsed[-1]['stage']=='T20_PHASE_READBACK'
        nonfinal=prefix
    chain[case]=dict(summary=info,witness=witness,original=rec['original_terminal'],confirmed_records=len(parsed),
        last_confirmed_digest=head,confirmed_prefix_bytes=prefix,retained_unconfirmed=len(kept)-prefix,
        charged_unconfirmed=suffix,charged_unretained=prefix+suffix-len(kept),
        conditional_comparator_nonfinal_bytes=nonfinal,historical_state=archive['state'],
        T20_originals=original_t20,T20_event_counts=event_rows,T20_request=phase['read_requested_bytes'],
        T20_calls=phase['file_io_calls'],T20_observed_depth=len(state_file.parts),observed_preflight_clocks=sum(qpc.values()))
assert chain['first_failure']['charged_unretained']==17549
assert chain['normal']['T20_event_counts']==chain['first_failure']['T20_event_counts']
params=terminal.model_path(str(Path(lock['output_root'])/'STATE_WITNESS.json'),9)
assert params['file_calls_upper']==270
params['shared_file_bytes']=const('T20_TERMINAL_STATE_CAP')
params['read_requested_ceiling']=params['shared_file_bytes']+9
assert params['read_requested_ceiling']==131081
# Widths on current R997 source and current draft command. No approved packet is built.
shape=admit.byte_envelope(opening,caps,controls,len(runtime),system_upper,names,columns)
assert shape['admitted_record_upper_bytes']==89521
fees=samples.sample_caps(s,tree,sizing['witness_bytes'],limit)
assert fees==(1862,8265)
maxima=deepcopy(v917['fixed_draft_nonfinal_record_widths_upper'])
maxima['LAUNCH_INTENT']=terminal.witness_width('LAUNCH_INTENT',dict(executable=policy['python_path'],
    argv=policy['child_argv'],launches=1),const('EVIDENCE_BYTES')+1)
assert const('T20_TERMINAL_STATE_CAP')==131072 and tuple(const('T20_TERMINAL_PHASES'))==('SETUP','PRIMARY','RECOVERY','CLEANUP')
maxima['ADMITTED']=shape['admitted_record_upper_bytes']
facts=final.audited_source(raw,closing['value'])
branches={k:final.final_bound(closing,policy,*facts,t20_possible=k.startswith('T20')) for k in v919['branch_upper_bytes']}
reserve=sizing['failure_reserve_bytes']
nonfinal_room=sizing['witness_bytes']-reserve
def bound(work):
    outcomes={}
    for name in v916['branches']:
        row=loop.branch(work,sizing,limit,fees[0],fees[0]+3,fees[1],maxima,name)
        outcomes[name]={k:v for k,v in row.items() if k!='other_nonfinal_records_fixed_to_observed_bytes'}
        outcomes[name]['fixed_current_record_bytes']=row['other_nonfinal_records_fixed_to_observed_bytes']
    return outcomes
summary=bound(read_scope['remaining_work_API_after_preflight_upper'])
wider=bound(8192-32)
def peak(data):return max(r['conditional_nonfinal_upper_bytes'] for r in data.values())
max_final=max(branches.values())
max_inner=peak(summary)+max_final
assert peak(summary)<nonfinal_room<peak(wider)
assert max_final<=reserve and max(maxima.values())<=reserve
assert normal_final_bytes<max_final and chain['first_failure']['charged_unconfirmed']<max_final
assert all(v['conditional_comparator_nonfinal_bytes']<=peak(summary) for v in chain.values())
joint={'child':const('CHILD_ARTIFACT_CAP_SUM'),'witness':sizing['witness_bytes'],
       'failure_stdout':const('FAILURE_STDOUT_CAP'),'historical_outer_13_slots':sum(arch['fixed_archive_slots'].values())}
assert len(arch['fixed_archive_slots'])==13 and sum(joint.values())==arch['conditional_total_joint_R7_bytes']
# Fixed historical workload inputs help determine available R2 room, not formal approvals.
out=dict(schema='g2-v1174-r47-r997-preflight-witness-crosscheck/1',
    state='R997_TWO_ORIGINAL_PREFIXES_VERIFIED_CONDITIONAL_R2_R7_ONLY',
    anchor=ledger,source=supervisor,shared_source_sha256=digest(common(s).encode()),
    draft=source['current_unsigned_policy'],catalogue=source['current_catalogue'],sample=source['sample_costs'],
    basis=prior_inputs,marker_pair=evidence,observed=chain,conditional_explicit_R2=read_scope,
    fixed_preflight_caps=caps,selected_sizing=sizing,max_samples=limit,proposed_T20_parent=params,
    admitted=shape,fixed_witness_widths=maxima,branch_nonfinal=summary,conditional_nonfinal_peak=peak(summary),
    nonfinal_room=nonfinal_room,conditional_nonfinal_margin=nonfinal_room-peak(summary),
    without_preflight_subtraction_peak=peak(wider),without_subtraction_proof_gap=peak(wider)-nonfinal_room,
    conditional_final=branches,conditional_final_peak=max_final,conditional_final_margin=reserve-max_final,
    conditional_inner_bytes=max_inner,conditional_inner_margin=sizing['witness_bytes']-max_inner,
    selected_slot_reservations=joint,selected_reservation_sum=sum(joint.values()),
    unallocated_before_other_terms=const('EVIDENCE_BYTES')-sum(joint.values()),
    limits=['Normal and short-write original receipts belong to ordinary models. They are separate attempts.',
       'R2 assumes the current fixed read multiset, stable existing parent paths and ordinary single-link controls. Seven variable controls are each <=2 MiB and <=10 path parts. The ceiling covers only successful explicit preflight under the extra-read allowance. Further fragmentation can still be refused.',
       'The API floor assumes an unchanged full preflight before a witness; its upper estimate does not show enough calls for later work. Initialization and unwrapped native I/O are separate.',
       'T20 uses the R997 draft output path and 9 distinct files. Current paths or signed command lengths must be rechecked after final approval.',
       'Conditional inner shapes inherit V914-V919 assumptions including fixed samples, stable unique runtime files, bounded error shapes and scalar widths. Formal raw output demand, all first failures, actual peak enforcement and same-clock close remain open.',
       'V920 outer slots are a historical reservation only. Actual marker, late archive and all owners must be reconciled before R7 approval.'],
    formal_limits=None,formal_dispatch_allowed=False,actual_formal_overrun='UNKNOWN',formal_native_starts=0,
    formal_native_remaining=1,formal_R47_starts=0,formal_R56='NOT_RUN',protected_writes=0,role_starts=0)

# Re-validate the phase predicates on the archived bytes, including the negative control.
pure={'T20_TERMINAL_TAGS':const('T20_TERMINAL_TAGS'),'T20_TERMINAL_COLUMNS':const('T20_TERMINAL_COLUMNS'),
      'AdmissionError':ValueError}
functions=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ('require','t20_check_phase','t20_phase_cap')]
assert len(functions)==3
exec(compile(ast.Module(body=functions,type_ignores=[]),supervisor['path'],'exec'),pure)
for name,case in chain.items():
    indexed=doc(case['T20_originals'][0])
    records={Path(x['path']).name:x for x in case['T20_originals'][1:]}
    assert len(indexed['variants'])==len({(t['test_id'],t['variant']) for t in indexed['variants']})==54
    assert {r['test_id'] for r in indexed['variants']}==set(policy['test_ids']) and len(policy['test_ids'])==28
    seals=indexed['T20_phase_seals']['files']
    assert set(records)==set(seals) and indexed['T20_phase_seals']['state']=='ALL_EIGHT_PHASE_SEALS'
    controls=[]
    for variant in ('V01','V02'):
        prev,end=None,0
        for phase in const('T20_TERMINAL_PHASES'):
            leaf=f'T20_{variant}_{phase}.json'
            record=records[leaf]
            row=doc(record)
            assert row['driver_sha256']==catalogue['driver_sha256']
            assert record['bytes']<=pure['t20_phase_cap'](variant,phase)
            assert seals[leaf]==dict(bytes=record['bytes'],sha256=record['sha256'],observer_complete=True)
            if phase=='RECOVERY':
                try:pure['t20_check_phase'](row,variant,phase,'0'*64,end)
                except ValueError as exc:
                    assert str(exc)=='T20_RESULT_PHASE_CHAIN'
                    controls.append(variant)
                else:raise AssertionError(leaf)
            end,n=pure['t20_check_phase'](row,variant,phase,prev,end)
            assert n==case['T20_event_counts'][leaf]
            prev=record['sha256']
    case['recovery_wrong_predecessor_refusals']=controls
    case['T20_chain_verified']=True
    case['ordinary_variant_rows']=54
    # Count every retained receipt in the V1071 reference set once, then each T20 file once.
    items=[r for r in pair['sources'] if Path(r['path']).is_relative_to(Path(case['summary']['path']).parent)]
    assert case['witness'] in items
    for item in items:read(item)
    mapped={Path(record['path']).name:record['bytes'] for record in items if record!=case['witness']}
    assert len(mapped)==len(items)-1
    covered={k:n for k,n in mapped.items() if k in arch['fixed_archive_slots']}
    unmapped={k:n for k,n in mapped.items() if k not in covered}
    assert all(n<=arch['fixed_archive_slots'][k] for k,n in covered.items())
    case['measured_archive_subset']=dict(known_slot_bytes=covered,outside_historical_slot_names=unmapped,
        outside_names_total=sum(unmapped.values()),counted_bytes_with_inner_and_nine_T20_files=sum(mapped.values())+
        case['witness']['bytes']+sum(f['bytes'] for f in case['T20_originals']),
        scope='Files referenced per case in V1071 plus original T20 files. Different names alone cannot establish additional formal costs.')
out['observed']=chain
target=HERE/'R997_envelope.actual.json'
body=encode(out)
if target.exists():assert target.read_bytes()==body
else:create(target,body)
print(json.dumps([ref(target,body),ref(Path(__file__),Path(__file__).read_bytes()),read_scope,peak(summary),max_final,peak(wider),
                 {k:(r['T20_event_counts'],r['measured_archive_subset']) for k,r in chain.items()}]))
