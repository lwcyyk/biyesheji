"""Exercise the original memory counter on archived T20 event shapes only."""
import ast
import ctypes
import sys
import time
from types import SimpleNamespace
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
ledger=checked(ROOT/"G2_V1197_PARTIAL_LEDGER_V1.json","d400d1e86787731e532e1583802284b3a1ed89eb10b4f6af766ad2d065b48653")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1197'
assert prior['acceptance']['sha256']=='a774334d13f150f9dbc54382aa3d1ead5b37ebc0c27745a45cf796ab2221c88a'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

if not __debug__:raise RuntimeError('assertions required')
link=a['r47_V1162_V1163_current_origin_policy_and_selected_reads']
policy=doc(link['current_unsigned_policy'])
lock=doc(policy['driver_execution_lock'])
assert not policy['approved'] and not lock['execution_authorized'] and lock['approval_response_path'] is None
assert all(t is None for t in lock['limits'].values())
site=doc(link['policy_readback'])
driver=checked(Path(policy['driver_path']),lock['input_pins'][policy['driver_path']])
driver_bytes=read(driver)
supervisor={k:site['physical_supervisor'][k] for k in ('path','bytes','sha256')}
assert supervisor['sha256']==policy['supervisor_sha256']
ref1174=a['r47_V1174_current_read_and_conditional_retention']['receipt']
originals=doc(ref1174)
assert originals['source']==supervisor
rows_ref=originals['observed']['normal']['T20_originals']
rows={Path(row['path']).name:doc(row) for row in rows_ref}
length={Path(row['path']).name:row['bytes'] for row in rows_ref}
marker=doc(originals['marker_pair'])
pair_manifest=doc(marker['sources'][0])
sample_ref,=[r for r in marker['sources'] if Path(r['path']).name=='fixture.actual.json' and Path(r['path']).parent.name=='normal']
sample=doc(sample_ref)
fixture=read(pair_manifest['cases']['normal']['model']).decode('utf8')
assert 'class ScopedAudit' in fixture and 'def measure_rss(self)' in fixture
assert sample['total_events']==2985 and sample['variant_count']==54 and sample['original_R47_starts']==0
arm_ref=checked(ROOT/'G2_V874_R47_DRIVER_R1_FIXED_SCOPE_V1/fixed_driver_r1.actual.json',
                'f3836c8edd16a3116a8e60c89d203a46126383c636febc5f1434585de6578df9')
arms=doc(arm_ref)
assert arms['source_sha256'][driver['path']]==driver['sha256']
assert arms['selected_bounds']['fault_callback_arms']==sample['model_fault_arms']==23
assert arms['selected_bounds']['fixture_and_lock_count_upper_each']==sample['setup_fixtures']==55
def serialize(row):
    return json.dumps(row,sort_keys=True,ensure_ascii=True,separators=(',',':'),allow_nan=False).encode()+b'\n'
for r in rows_ref:assert serialize(rows[Path(r['path']).name])==read(r)
tree=ast.parse(driver_bytes)
body=[]
for n in tree.body:
    if isinstance(n,ast.Assign) and any(getattr(t,'id','').startswith('T20_') or getattr(t,'id','') in
            ('EVIDENCE_CAPS','SUT_SHA256','TEST_IDS') for t in n.targets):body.append(n)
    if getattr(n,'name',None) in ('FaultSchedule','t20_seal_index','assert_case_invariants'):body.append(n)
    if getattr(n,'name',None)=='PoisonClassification28':
        body.extend(m for m in n.body if getattr(m,'name',None) in ('seal_t20','t20_snapshot'))
selected=dict(Path=Path,ctypes=ctypes,os=os,time=time,__file__=driver['path'])
exec(compile(ast.Module(body=body,type_ignores=[]),driver['path'],'exec'),selected)
assert set(('main','load_frozen_target','execute','build_ordered_suite','verify_source_and_approval_inputs')).isdisjoint(selected)
assert selected['SUT_SHA256']==lock['input_pins'][policy['runner_path']]
assert list(selected['TEST_IDS'])==sample['exact_ordered_tests']==policy['test_ids']
source=driver_bytes.decode('utf8')
reader=next(n for n in tree.body if getattr(n,'name','')=='verify_source_and_approval_inputs')
read_func=next(n for n in reader.body if getattr(n,'name','')=='read')
read_ops=[call.args[1].value for call in ast.walk(read_func) if isinstance(call,ast.Call) and getattr(call.func,'attr',None)=='event']
assert sorted(read_ops)==sorted(['lstat','stat','open/read','read','close'])
assert len([n for n in ast.walk(tree) if isinstance(n,ast.Call) and getattr(n.func,'attr','')=='check'])==2
assert 'audit.check()' in source and 'self.check()' in source
assert len(lock['input_pins'])==8
packet_events=len(Path(policy['driver_execution_lock']['path']).parts)+4
pin_events=sum(len(Path(p).parts)+4 for p in lock['input_pins'])
assert packet_events==9 and pin_events==71
body_events=sample['total_events']-sum(sample['native_emitter_counts'].values())
assert body_events==2938
before_measure=packet_events
def projection(depth,output_files):
    pre=packet_events+pin_events+depth+4
    native_events=pre+2+output_files*5
    events=body_events+native_events
    # check() is called once per event and once again before each observed close.
    checks=events-before_measure+output_files
    return dict(path_parts=depth,file_count=output_files,initial_read_events=pre,
        event_total=events,model_events=body_events,native_events=native_events,
        rss_checks=checks,RSS_API_counts=2*checks,native_total=native_events+2*checks)
driver_max=selected['EVIDENCE_CAPS']
control_caps={k:v for k,v in driver_max.items() if k!='physical_journal.jsonl'}
assert sum(control_caps.values())==933888
assert 'physical_journal.jsonl' not in source[source.index('def main():'):]
# The ordinary output list is distinct from the upper reservation with one failure artifact.
emit_sites=[n for n in ast.walk(next(n for n in tree.body if getattr(n,'name',None)=='main'))
            if isinstance(n,ast.Call) and getattr(n.func,'id','')=='emit_owned_evidence']
assert {n.args[2].value for n in emit_sites}==set(control_caps)
assert len(selected['T20_CAPS'])==8
nominal=8+len(control_caps)-1
assert nominal==15
super_tree=ast.parse(read(supervisor))
sv=[n for n in super_tree.body if getattr(n,'name',None) in ('require','t20_check_phase','t20_phase_cap') or
     isinstance(n,ast.Assign) and any(getattr(t,'id',None) in ('T20_TERMINAL_TAGS','T20_TERMINAL_COLUMNS') for t in n.targets)]
verify=dict(AdmissionError=ValueError)
exec(compile(ast.Module(body=sv,type_ignores=[]),supervisor['path'],'exec'),verify)
assert verify['t20_phase_cap']('V01','RECOVERY')==49152
assert verify['t20_phase_cap']('V02','RECOVERY')==24576
def simulate(depth,short=False):
    projected=projection(depth,nominal)
    pre=projected['initial_read_events']
    limits=dict(observation_events=projected['event_total'],native_api_calls=projected['native_total']-int(short),
                model_api_calls=body_events,whole_process_rss_bytes=256*1024*1024)
    audit=selected['FaultSchedule']()
    def add(owner,op,realm):
        return audit.event(owner,op,realm)
    def source_events(parts):
        for _ in range(parts):add('HARNESS_IO','lstat','NATIVE')
        for op in ('stat','open/read','read','close'):add('HARNESS_IO',op,'NATIVE')
    source_events(packet_events-4)
    assert audit.rss_peak is None
    audit.limits=limits
    source_events(depth)
    for path in lock['input_pins']:source_events(len(Path(path).parts))
    assert len(audit.events)==pre
    for _ in range(2):add('EVIDENCE_IO','mkdir','NATIVE')
    def emit_cost():
        for op in ('open/create','write','flush','fsync','close'):
            if op=='close':audit.check()
            add('EVIDENCE_IO',op,'NATIVE')
    inputs={'input_pins':lock['input_pins'],'output_charged':{}}
    case=SimpleNamespace(audit=audit,t20_heads={},t20_sealed_files={},inputs=inputs)
    emitted={}
    def memory_only(context,meter,leaf,value):
        assert meter is audit and context is inputs and leaf not in emitted
        data=serialize(value)
        assert len(data)<=selected['T20_CAPS'][leaf]
        inputs['output_charged'][leaf]=len(data)
        emitted[leaf]=value
        emit_cost()
        return digest(data)
    selected['emit_owned_evidence']=memory_only
    def fill_to(pos):
        assert pos>=len(audit.events)
        audit.phase='COUNT_ONLY';audit.test_id=audit.variant=None
        while len(audit.events)<pos:add('MODEL_PLACEHOLDER','prior_event','MODEL')
    detail={}
    for tag,variant in selected['T20_IDS'].items():
        prior_digest=None
        prev_end=0
        for phase in selected['T20_PHASES']:
            leaf=f'T20_{variant}_{phase}.json'
            row=rows[leaf]
            assert row['variant_id']==f'R40-PC-T20/{variant}' and row['model_variant_tag']==tag
            fill_to(pre+row['event_index_before'])
            audit.phase=phase
            audit.test_id=selected['T20_CASE']
            audit.variant=tag
            snapshot=selected['t20_snapshot'](case)
            for kind,requested,accepted,extra in row['event_rows']:
                owner,realm,event_phase,op,outcome=row['event_kinds'][kind]
                assert realm=='MODEL' and 'parent_event_index' not in extra
                audit.phase=event_phase
                slot=audit.event(owner,op,realm,requested)
                slot.update(outcome=outcome,accepted=accepted,**extra)
            assert len(audit.events)==row['event_index_after']+pre
            selected['seal_t20'](case,tag,phase,snapshot,deepcopy(row['facts']))
            produced=emitted[leaf]
            prev_end,count=verify['t20_check_phase'](produced,variant,phase,prior_digest,prev_end)
            prior_digest=digest(serialize(produced))
            assert produced['event_rows']==row['event_rows'] and produced['facts']==row['facts']
            counters=produced['observed_api_delta']
            actual_rss={k:t for k,t in counters.items() if '/NATIVE/' in k}
            assert sum(actual_rss.values())==2*count
            assert {k:t for k,t in counters.items() if k not in actual_rss}==row['observed_api_delta']
            detail[leaf]=dict(original_bytes=length[leaf],reencoded_bytes=len(serialize(produced)),events=count,
                  additional_counters=actual_rss,capacity=verify['t20_phase_cap'](variant,phase),same_event_rows=True)
    fill_to(pre+sample['total_events']-5)
    phase_index=selected['t20_seal_index'](case.t20_sealed_files)
    assert phase_index['state']=='ALL_EIGHT_PHASE_SEALS'
    state=deepcopy(rows['STATE_WITNESS.json'])
    state['T20_phase_seals']=phase_index
    for cell in state['variants']:
        cell['state']['event_index']+=pre
    state_size=len(serialize(state))
    shared=sum(d['reencoded_bytes'] for d in detail.values())+state_size
    assert shared<=driver_max['STATE_WITNESS.json']
    audit.phase='EVIDENCE_OUTPUT'
    try:
        for _ in range(nominal-8):emit_cost()
    except RuntimeError as error:
        assert short and str(error)=='API_BUDGET_EXCEEDED'
        assert len(audit.events)==projected['event_total']-1
        return dict(limit=limits['native_api_calls'],issue=str(error),last_observed_events=len(audit.events),
                    outstanding_observation='last synthetic close event',synthetic_only=True)
    assert not short
    native=sum(t for key,t in audit.counts.items() if '/NATIVE/' in key)
    memory=sum(t for key,t in audit.counts.items() if key.endswith(('/GetCurrentProcess','/K32GetProcessMemoryInfo')))
    assert memory==projected['RSS_API_counts'] and native==projected['native_total']
    assert len(audit.events)==projected['event_total'] and 0<audit.rss_peak<=limits['whole_process_rss_bytes']
    assert sum(t for k,t in audit.counts.items() if '/MODEL/' in k)==body_events
    return dict(conditional_counts=projected,actual_native_counter=native,actual_memory_API_counts=memory,
        actual_harness_peak_working_set=audit.rss_peak,events=len(audit.events),
        T20_shapes=detail,all_phases_checked=True,projected_state_bytes=state_size,projected_joint_state_bytes=shared,
        shared_remaining=driver_max['STATE_WITNESS.json']-shared,
        named_state_file_reads_including_EOF=shared+9)

def run():
    assert Path(sys.executable)==Path(policy['python_path']) and sys.version_info[:2]==(3,12)
    assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and sys.flags.utf8_mode
    executable=checked(Path(policy['python_path']),policy['python_sha256'])
    scope=checked(HERE/'SCOPE.md','db4d49fe8c9efbbaa244f43b8e6778093a08534b9c98cdddeb218cc8f3aca925')
    inp=dict(anchor=ledger,scope=scope,source=ref(Path(__file__),Path(__file__).read_bytes()),
         executable=executable,driver=driver,supervisor=supervisor,archive=ref1174,ordinary_model=sample_ref,
         policy=link['current_unsigned_policy'],R1_prior=arm_ref,ordinary_count_test_groups=1,
         fixed_depth_controls=[4,10],one_short_control_depth=10,automatic_retries=0,
         runner_starts=0,formal_driver_main_starts=0,formal_native_starts=0,formal_dispatch_allowed=False)
    dest=HERE/'counter.intent.json'
    create(dest,encode(inp))
    result=dict(schema='g2-v1198-r47-actual-memory-counter-with-archived-shapes/1',intent=ref(dest,dest.read_bytes()),
      state='UNKNOWN_NO_RETRY',attempts_remaining=0,actual_formal_overrun='UNKNOWN',
      formal_native_starts=0,formal_native_remaining=1,formal_R47_starts=0,formal_R56='NOT_RUN',formal_dispatch_allowed=False,
      protected_writes=0,credentials=0,automatic_retries=0,original_approvals=lock['limits'])
    try:
        result['cases']={str(n):simulate(n) for n in (4,10)}
        result['one_short']=simulate(10,True)
        result['fixed_projection']=arms['selected_bounds']
        result['if_one_more_artifact_same_model_and_no_other_changes']=projection(10,16)
        result['selected_total_file_reservation']=sum(control_caps.values())
        result['selected_joint_reservation']=originals['selected_reservation_sum']
        result['model_shared_bytes']=sum(length.values())
        result['state']='PASS_PID_LOCAL_MEMORY_OBSERVER_AND_T20_WIDTH_CONTROLS_ONLY'
        result['limits']=['Real protected Python interpreter and unmodified driver memory counter. The isolated harness peak is not the Driver peak.',
            'V1070 archived T20 rows replayed into the real counter and encoded in memory. Outside T20 only comparable event counts are synthesized.',
            'No Runner, SUT, formal Driver entry, approval or physical phase files issued. Path depth 4 to 10 is a sensitivity range, not a signed limit.',
            'The extra file projection does not bound arbitrary error chains, late cleanup, implicit operations or all-owner memory and writes.']
    except BaseException as exc:
        result.update(issue=str(exc)[:256],exception=type(exc).__name__)
        import traceback
        result['traceback']=traceback.format_exc()[-1600:]
    f=HERE/'counter.actual.json'
    create(f,encode(result))
    print(json.dumps([ref(f,f.read_bytes()),result['intent'],result['state'],result.get('one_short'),result.get('traceback'),
      {k:(m['actual_native_counter'],m['projected_joint_state_bytes'],m['actual_harness_peak_working_set']) for k,m in result.get('cases',{}).items()}]))
    return 0 if result['state'].startswith('PASS') else 2
if __name__=='__main__':
    if sys.argv[1:]!=['--in-memory-observer-only']:raise SystemExit('LIMITED_CONTROL_ONLY')
    raise SystemExit(run())
