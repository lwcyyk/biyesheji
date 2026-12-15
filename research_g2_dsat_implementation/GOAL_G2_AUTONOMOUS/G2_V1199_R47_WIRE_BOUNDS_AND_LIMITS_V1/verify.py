"""R812/R997 archival calculations only. Never call the test driver, memory sampler or Runner."""
import ast
import traceback
from types import SimpleNamespace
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
ledger=checked(ROOT/"G2_V1197_PARTIAL_LEDGER_V1.json","d400d1e86787731e532e1583802284b3a1ed89eb10b4f6af766ad2d065b48653")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1197'
assert prior['acceptance']['sha256']=='a774334d13f150f9dbc54382aa3d1ead5b37ebc0c27745a45cf796ab2221c88a'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

if not __debug__:raise RuntimeError("assertions required")
failure=checked(ROOT/'G2_V1198_R47_OBSERVER_COST_AND_PHASE_WIDTH_V1/counter.actual.json',
                '248f3f2f7e3841d8af1a26e76100f650f6f1bbe8559ca6ee143f90d0b8f21c0f')
f=doc(failure)
intent=doc(f['intent'])
assert intent['anchor']==ledger and f['state']=='UNKNOWN_NO_RETRY' and f['attempts_remaining']==0
assert f['traceback'].strip().endswith('ValueError: T20_RESULT_EVENT_KINDS') and not f.get('cases')
read(intent['scope'])
read(intent['executable'])
ds=read(intent['driver']).decode('utf8')
sv=read(intent['supervisor']).decode('utf8')
driver_tree=ast.parse(ds)
super_tree=ast.parse(sv)
policy=doc(intent['policy'])
lock=doc(policy['driver_execution_lock'])
assert not lock['approved'] and not policy['approved'] and not policy['execution_authorized']
assert all(n is None for n in lock['limits'].values()) and lock['approval_response_path'] is None
def extract(tree,k):
    node,=[q for q in tree.body if isinstance(q,ast.Assign) and getattr(q.targets[0],'id',None)==k]
    return ast.literal_eval(node.value)
def definition(tree,k):
    n,=[q for q in tree.body if getattr(q,'name','')==k]
    return n
def wire(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=True,allow_nan=False).encode()+b'\n'
columns=extract(driver_tree,'T20_KIND_COLUMNS')
reader_columns=extract(super_tree,'T20_TERMINAL_COLUMNS')
assert type(columns) is tuple and type(reader_columns) is list and columns!=reader_columns
assert json.loads(wire(columns))==reader_columns
assert 'produced=emitted[leaf]' in read(intent['source']).decode('utf8')
assert 'event_kinds": list(kinds)' in ds and 'tuple(row[field] for field in T20_KIND_COLUMNS)' in ds
assert 't20_check_phase(json.loads(raw)' in sv
terminal={**{k:extract(super_tree,k) for k in ('T20_TERMINAL_TAGS','T20_TERMINAL_COLUMNS')},'AdmissionError':ValueError}
exec(compile(ast.Module(body=[definition(super_tree,k) for k in ('require','t20_check_phase','t20_phase_cap')],type_ignores=[]),
     intent['supervisor']['path'],'exec'),terminal)
v1174=doc(intent['archive'])
assert v1174['source']==intent['supervisor']
sample=doc(intent['ordinary_model'])
models=doc(v1174['marker_pair'])
fixture=doc(models['sources'][0])['cases']['normal']['model']
assert 'def measure_rss(self)' in read(fixture).decode() and 'return None' in read(fixture).decode()
rows_ref=v1174['observed']['normal']['T20_originals']
rows={Path(z['path']).name:doc(z) for z in rows_ref}
length={Path(z['path']).name:z['bytes'] for z in rows_ref}
assert all(wire(rows[Path(z['path']).name])==read(z) for z in rows_ref)
required=doc(intent['R1_prior'])
assert required['source_sha256'][intent['driver']['path']]==intent['driver']['sha256']
assert sample['model_fault_arms']==required['selected_bounds']['fault_callback_arms']==23
assert sample['setup_fixtures']==required['selected_bounds']['fixture_and_lock_count_upper_each']==55
assert sample['variant_count']==54 and sample['exact_ordered_tests']==policy['test_ids']
live_model_count=sample['total_events']-sum(sample['native_emitter_counts'].values())
assert live_model_count==2938
caps=extract(driver_tree,'EVIDENCE_CAPS')
state_cap=extract(super_tree,'T20_TERMINAL_STATE_CAP')
assert state_cap==caps['STATE_WITNESS.json']==131072
tags=extract(driver_tree,'T20_IDS')
phases=extract(driver_tree,'T20_PHASES')
assert tags=={val:key for key,val in terminal['T20_TERMINAL_TAGS'].items()}
# First archived packet with the exact tuple representation created by R812.
raw_setup=rows['T20_V01_SETUP.json']
in_core=deepcopy(raw_setup)
in_core.update(event_kind_columns=columns,event_kinds=[tuple(k) for k in in_core['event_kinds']])
assert wire(in_core)==wire(raw_setup)
try:terminal['t20_check_phase'](in_core,'V01','SETUP',None,0)
except ValueError as exc:assert str(exc)=='T20_RESULT_EVENT_KINDS'
else:raise AssertionError('expected list/tuple mismatch')
assert terminal['t20_check_phase'](json.loads(wire(in_core)),'V01','SETUP',None,0)[1]==0
for kind in ('PRIMARY','RECOVERY'):
    test=deepcopy(rows['T20_V01_'+kind+'.json'])
    test['event_kinds']=[tuple(row) for row in test['event_kinds']]
    args=('V01',kind,test['previous_phase_file_sha256'],0)
    try:terminal['t20_check_phase'](test,*args)
    except ValueError as exc:assert str(exc)=='T20_RESULT_EVENT_KINDS'
    else:raise AssertionError('expected event kind tuple rejection')
    assert terminal['t20_check_phase'](json.loads(wire(test)),*args)[1]==test['admitted']
assert len([n for n in ast.walk(driver_tree) if isinstance(n,ast.Call) and getattr(n.func,'attr','')=='check'])==2
assert 'self.check()' in ds and 'audit.check()' in ds
assert 'for operation in ("GetCurrentProcess", "K32GetProcessMemoryInfo")' in ds
assert ds.index('packet = json.loads(read(packet_path))')<ds.index('audit.limits = limits')<ds.index('read(response_path)')
assert len(lock['input_pins'])==8
for path,checksum in lock['input_pins'].items():checked(Path(path),checksum)
accounting_inputs=sum(len(Path(k).parts)+4 for k in lock['input_pins'])
precharge=len(Path(policy['driver_execution_lock']['path']).parts)+4
assert (accounting_inputs,precharge)==(71,9)
def account(parts,artifacts):
    read_events=precharge+accounting_inputs+parts+4
    native=read_events+2+artifacts*5
    events=live_model_count+native
    rss_checks=events-precharge+artifacts
    native_total=native+2*rss_checks
    return dict(approval_path_depth=parts,control_events=read_events,
       evidence_writes=artifacts,model_api_calls=live_model_count,native_events=native,observation_events=events,
       rss_checks=rss_checks,win32_queries=2*rss_checks,child_native_api_calls=native_total)
def shape(parts):
    fees=account(parts,15)
    shift=fees['control_events']
    state=deepcopy(rows['STATE_WITNESS.json'])
    for cell in state['variants']:cell['state']['event_index']+=shift
    out={}
    for tag,v in tags.items():
        previous=None
        last=0
        for phase in phases:
            leaf='T20_'+v+'_'+phase+'.json'
            row=deepcopy(rows[leaf])
            assert row['phase']==phase and row['model_variant_tag']==tag
            row['event_index_before']+=shift
            row['event_index_after']+=shift
            row['previous_phase_file_sha256']=previous
            counts=Counter()
            for kind,n,m,extra in row['event_rows']:
                owner,realm,phase_tag,op,status=row['event_kinds'][kind]
                assert realm=='MODEL' and phase_tag==phase
                counts['/'.join((owner,realm,phase_tag,op))]+=1
                if 'parent_event_index' in extra:extra['parent_event_index']+=shift
            assert counts==row['observed_api_delta']
            for op in ('GetCurrentProcess','K32GetProcessMemoryInfo'):
                if row['admitted']:counts['HARNESS_IO/NATIVE/'+phase+'/'+op]+=row['admitted']
            row.update(observed_api_delta=dict(counts),event_kind_columns=columns,
                       event_kinds=[tuple(k) for k in row['event_kinds']])
            data=wire(row)
            decoded=json.loads(data)
            last,count=terminal['t20_check_phase'](decoded,v,phase,previous,last)
            assert count==row['admitted']
            previous=digest(data)
            bound=terminal['t20_phase_cap'](v,phase)
            old=len(wire(rows[leaf]))
            out[leaf]=dict(old_bytes=old,conditional_bytes=len(data),delta=len(data)-old,
                           events=count,cap=bound,margin=bound-len(data))
            assert len(data)<=bound
            state['T20_phase_seals']['files'][leaf].update(bytes=len(data),sha256=previous)
    state_bytes=len(wire(state))
    shared=state_bytes+sum(item['conditional_bytes'] for item in out.values())
    assert shared<=state_cap
    return dict(named_cost=fees,phase_files=out,state_width=state_bytes,joint_state_width=shared,
        remaining=state_cap-shared,readback_bytes_with_eofs=shared+9)
ranges={str(n):shape(n) for n in range(4,11)}

# Compute serialized widths without invoking any output sink.
main=definition(driver_tree,'main')
emits={n.args[2].value:n.args[3] for n in ast.walk(main) if isinstance(n,ast.Call)
       and getattr(n.func,'id',None)=='emit_owned_evidence'}
assert set(emits)==set(caps)-{'physical_journal.jsonl'} and 'physical_journal.jsonl' not in ast.get_source_segment(ds,main)
assert sum(caps[n] for n in emits)==extract(super_tree,'CHILD_ARTIFACT_CAP_SUM')==933888
assert len(phases)*len(tags)==8 and len(emits)==8
def size_expr(node,env):
    assert all(not isinstance(n,ast.Call) or getattr(n.func,'id',None) in ('dict','list','sum','len') for n in ast.walk(node))
    return len(wire(eval(compile(ast.Expression(node),'_archival_width_only','eval'),env)))
ledger_node,=[n.value for n in main.body if isinstance(n,ast.Assign) and getattr(n.targets[0],'id',None)=='ledger']
# Over-approximate the finite key set with every observed owner, phase, operation and realm.
ops={'GetCurrentProcess','K32GetProcessMemoryInfo'}
owners={'HARNESS_IO'}
for node in ast.walk(driver_tree):
    if not isinstance(node,ast.Call):continue
    kind=getattr(node.func,'attr',None)
    if kind=='event':
        owners.add(ast.literal_eval(node.args[0]))
        suffix=node.args[1]
        if isinstance(suffix,ast.Name):assert suffix.id=='op'
        else:ops.update(x.value for x in ast.walk(suffix) if isinstance(x,ast.Constant) and isinstance(x.value,str))
    elif kind=='_observe':ops.add(ast.literal_eval(node.args[0]))
assert owners=={'SUT_IO','EVIDENCE_IO','HARNESS_IO'}
all_phases=set(phases)|{'INITIALIZATION','T20_WITNESS','EVIDENCE_OUTPUT'}
tally={'/'.join((owner,realm,phase,op)):99999 for owner in owners for phase in all_phases
       for op in ops for realm in ('MODEL','NATIVE') if
       (owner=='SUT_IO' and realm=='MODEL') or (owner!='SUT_IO' and realm=='NATIVE')}
# Use actual allowed API operation sets per owner, removing impossible owner-operation combinations.
allowed={'HARNESS_IO':{'GetCurrentProcess','K32GetProcessMemoryInfo'},
         'EVIDENCE_IO':set(),'SUT_IO':set()}
for node in ast.walk(driver_tree):
    if not isinstance(node,ast.Call):continue
    fn=getattr(node.func,'attr',None)
    if fn=='event':
        owner=ast.literal_eval(node.args[0])
        allowed[owner].update(t.value for t in ast.walk(node.args[1]) if isinstance(t,ast.Constant) and isinstance(t.value,str))
    if fn=='_observe':allowed['SUT_IO'].add(ast.literal_eval(node.args[0]))
tally={k:n for k,n in tally.items() if k.split('/',3)[3] in allowed[k.split('/')[0]]}
bound=required['selected_bounds']
sized=SimpleNamespace(arms=[0]*23,fired=[0]*23,fixtures=55,locks=55,counts=tally,rss_peak=2**64-1)
all_claims={k:v for k,v in caps.items() if k in emits}
for variant in ('V01','V02'):
    for phase in phases:
        all_claims['T20_'+variant+'_'+phase+'.json']=terminal['t20_phase_cap'](variant,phase)
scope=dict(audit=sized,inputs=dict(output_charged=all_claims,input_pins=lock['input_pins'],
         approved_packet_path=policy['driver_execution_lock']['path']),TEST_IDS=tuple(policy['test_ids']),
         MANIFEST_SHA256=extract(driver_tree,'MANIFEST_SHA256'),SUT_SHA256=extract(driver_tree,'SUT_SHA256'),
         failure=None,passed=True,results=[dict(test_id=k,status='PASS') for k in policy['test_ids']])
widths={'RESOURCE_LEDGER.json':size_expr(ledger_node,scope)}
for file in ('stdout.log','stderr.log','TEST_MANIFEST.json','SOURCE_LOCK.json','RESULTS.json'):
    widths[file]=size_expr(emits[file],scope)
assert all(n<=caps[k] for k,n in widths.items())
normal=sum(widths.values())+max(v['joint_state_width'] for v in ranges.values())
assert normal<sum(caps[k] for k in emits)
# A serializer-domain boundary. It does not establish reachability from the frozen tests.
failure_fn=definition(driver_tree,'record_bounded_failure')
assert 'TracebackException.from_exception' in ast.get_source_segment(ds,failure_fn)
formatting={'traceback':traceback}
exec(compile(ast.Module(body=[failure_fn],type_ignores=[]),'_error_format_only','exec'),formatting)
def diagnostic(n):return len(wire(formatting['record_bounded_failure'](ValueError(chr(0x1f9ea)*n))))
threshold=(caps['EARLY_FAILURE.json']-diagnostic(1))//12+1
assert diagnostic(threshold)<=caps['EARLY_FAILURE.json']<diagnostic(threshold+1)
failure_shape=dict(message='repeated U+1F9EA, ValueError without stack or chaining',maximum_fitting_codepoints=threshold,
                   at_maximum=diagnostic(threshold),one_more=diagnostic(threshold+1),cap=caps['EARLY_FAILURE.json'],
                   reachability_from_frozen_test='UNKNOWN')
# Preserve the original failure; the correction below is a reviewable, unexecuted source diff.
import difflib
original_counter=read(intent['source']).decode()
assert original_counter.count("produced=emitted[leaf]")==1
corrected=original_counter.replace("produced=emitted[leaf]","produced=json.loads(serialize(emitted[leaf]))")
compile(corrected,'_proposed_corrected_verifier','exec')
patch=''.join(difflib.unified_diff(original_counter.splitlines(True),corrected.splitlines(True),
                 fromfile='archived/counter.py',tofile='proposed/counter.py')).encode()
patchfile=HERE/'counter_roundtrip.patch'
if patchfile.exists():assert patchfile.read_bytes()==patch
else:create(patchfile,patch)
result=dict(schema='g2-v1199-archived-r47-json-counter-limits/1',anchor=ledger,
    state='R812_R997_BYTE_BOUNDARY_CONFIRMED_CONDITIONAL_COST_ONLY',original_unknown=failure,
    original_failure_cause='The V1198 test checked the Python tuple representation before the JSON round trip used by the R997 reader.',
    proposed_correction=ref(patchfile,patch),V1198_attempts_remaining=0,observer_probe_repeated=False,
    input_refs=intent,ordinary_only_code=fixture,original_model_events=live_model_count,projected_by_depth=ranges,
    scenario_with_one_more_file=account(10,16),prior_fixed_counts=bound,child_shared_prior_bytes=sum(length.values()),
    driver_artifact_caps=caps,conditional_widths_normal=widths,
    count_key_projection=dict(keys=len(tally),max_count_assumed=99999,phases=sorted(all_phases),
                    operations={k:sorted(v) for k,v in allowed.items()}),
    conditional_normal_body_bytes=normal,failure_shape=failure_shape,child_output_slot_sum=sum(caps[k] for k in emits),
    total_including_unused_journal_slot=sum(caps.values()),first_failure_empirical_cap_proved=False,
    limits=['The cost projections do not establish a completed V1198 RSS measurement. The failed witness remains UNKNOWN_NO_RETRY.',
            'Per-event monitoring assumes the archived fixed model path. The single extra file only changes output-event counts.',
            'The seven depths assume unchanged control roots, executable and 8 input pins. Actual approval path and granted widths remain unknown.',
            'Success width includes a conservative count-key cross product and current path widths only. Failure string feasibility requires evidence for reachable exceptions.',
            'No real approval record, physical phase seal or formal execution was produced. The 56 packet checks use 8 archived phases under 7 numeric assumptions.'],
    formal_native_starts=0,formal_native_remaining=1,formal_dispatch_allowed=False,formal_R47_starts=0,
    official_values_issued=False,actual_formal_overrun='UNKNOWN')

target=HERE/'wire_cost.actual.json'
data=encode(result)
if target.exists():assert target.read_bytes()==data
else:create(target,data)
print(json.dumps([ref(target,data),ref(Path(__file__),Path(__file__).read_bytes()),normal,widths,failure_shape]))
