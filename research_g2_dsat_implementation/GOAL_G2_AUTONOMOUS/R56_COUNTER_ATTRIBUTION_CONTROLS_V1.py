"""Pure accounting controls and read-only replay of an already pinned ABI archive."""
import ast,copy,hashlib,importlib.util,json
from pathlib import Path
R=Path(__file__).resolve().parent
D=R/'R56_COUNTER_ATTRIBUTION_CONTROLS_V1';assert not D.exists()
module_path=R/'r56_counter_attribution_candidate_v1.py'
spec=importlib.util.spec_from_file_location('_r56_counter_attribution',module_path)
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
actor={'owner':'MODEL_GUARD','pid':77,'created':'134405991988182502','code_sha256':'a'*64}
def event(seq=1,phase='SOURCE',state='RETURNED',request=512,views=None,operation='GetKernelObjectSecurity'):
    return {'actor':dict(actor),'phase':phase,'sequence':seq,'operation':operation,'state':state,
            'requested_bytes':request,'views':['fs_calls','security_calls'] if views is None else views}
cases=[]
def check(name,events,tariffs=(),expected_error=None,predicate=None):
    error=None;result=None
    try:result=m.reconcile(events,tariffs,evidence_mode='MODEL')
    except ValueError as e:error=str(e)
    assert error==expected_error,(name,error,expected_error)
    if result:
        assert not result['formal_admission'] and not result['whole_R1_R8_complete'] and result['automatic_quota_credit']==0
        if predicate:assert predicate(result),(name,result)
    cases.append({'name':name,'error':error,'result':result,'Windows_calls':0})
check('same_call_two_views',[event()],predicate=lambda r:r['native_calls_interval']=={'lower':1,'upper':1}
      and sum(v['native_upper'] for v in r['views'].values())==2 and r['views_are_additive'] is False)
check('two_calls_same_operation_stay_two',[event(),event(2)],predicate=lambda r:r['native_calls_interval']['upper']==2)
check('same_ordinal_cross_phase_stays_two',[event(),event(phase='TAIL')],predicate=lambda r:r['native_calls_interval']['upper']==2)
reuse=event(2);reuse['actor']['created']='134405991988182503'
check('same_pid_new_birth_is_new_actor',[event(),reuse],predicate=lambda r:r['distinct_event_identities']==2)
check('unresolved_call_zero_to_one',[event(state='UNKNOWN_INTENT')],predicate=lambda r:r['native_calls_interval']=={'lower':0,'upper':1} and r['known_requested_capacity_upper_component']==512)
check('intent_then_return_count_once',[event(state='UNKNOWN_INTENT'),event()],predicate=lambda r:r['distinct_event_identities']==1 and r['ordered_intent_refinements']==1)
check('before_native_rejection_zero_without_quota_credit',[event(state='REJECTED_BEFORE_NATIVE')],predicate=lambda r:r['native_calls_interval']=={'lower':0,'upper':0} and r['automatic_quota_credit']==0)
check('missing_request_keeps_total_unknown',[event(request=None)],predicate=lambda r:r['total_requested_capacity_upper'] is None and r['missing_request_event_count']==1)
check('unknown_request_refined_by_return',[event(state='UNKNOWN_INTENT',request=None),event()],predicate=lambda r:r['total_requested_capacity_upper']==512)
key=list((actor['owner'],actor['pid'],actor['created'],'SOURCE',1))
tariff={'reservation_id':'DESCRIPTOR_TARIFF','units':5,'covered_event_keys':[key]}
check('tariff_five_distinct_from_one_API',[event()],(tariff,),predicate=lambda r:r['tariff_units_separate_column']==5 and r['native_calls_interval']['upper']==1 and r['tariff_plus_native_total'] is None)
check('duplicate_return_rejected',[event(),event()],expected_error='DUPLICATE_OR_INVALID_EVENT_TRANSITION')
check('return_then_intent_rejected',[event(),event(state='UNKNOWN_INTENT')],expected_error='DUPLICATE_OR_INVALID_EVENT_TRANSITION')
check('intent_then_stage_zero_does_not_restore_history',[event(state='UNKNOWN_INTENT'),event(state='REJECTED_BEFORE_NATIVE')],expected_error='DUPLICATE_OR_INVALID_EVENT_TRANSITION')
conflict=event(operation='AccessCheck')
check('one_identity_two_operations_rejected',[event(),conflict],expected_error='EVENT_OPERATION_CONFLICT')
check('changed_request_on_one_invocation',[event(state='UNKNOWN_INTENT'),event(request=1024)],expected_error='EVENT_REQUEST_CONFLICT')
code=event(2);code['actor']['code_sha256']='b'*64
check('code_epoch_conflict',[event(),code],expected_error='ACTOR_CODE_EPOCH_CONFLICT')
check('duplicate_view',[event(views=['fs_calls','fs_calls'])],expected_error='DUPLICATE_VIEW')
check('bool_request',[event(request=True)],expected_error='REQUEST_BYTES')
check('negative_request',[event(request=-1)],expected_error='REQUEST_BYTES')
check('oversize_request',[event(request=33554433)],expected_error='REQUEST_BYTES')
check('bool_sequence',[event(seq=True)],expected_error='SEQUENCE')
check('zero_sequence',[event(seq=0)],expected_error='SEQUENCE')
bad=event();bad['actor']['pid']=True
check('bool_pid',[bad],expected_error='ACTOR_PID')
bad=event();bad['actor']['created']='0134405991988182502'
check('noncanonical_birth',[bad],expected_error='ACTOR_CREATED')
bad=event();bad['actor']['code_sha256']='Z'*64
check('bad_code_hash',[bad],expected_error='ACTOR_CODE')
bad=event();bad['unexpected']=1
check('uncontracted_field',[bad],expected_error='OBSERVATION_FIELDS')
check('duplicate_tariff',[event()],(tariff,tariff),expected_error='DUPLICATE_TARIFF')
bad_tariff=copy.deepcopy(tariff);bad_tariff['covered_event_keys'][0][-1]=999
check('tariff_unknown_event',[event()],(bad_tariff,),expected_error='TARIFF_COVERAGE')
legacy=m.classify_scalar_views({'fs_calls':1546,'security_calls':788,'crypto_calls':1217})
assert legacy['sum_as_native_calls'] is None and legacy['automatic_quota_credit']==0

# Read and verify the original archived bytes; do not import its receiver or dispatch APIs.
archive=R/'R56_ABI_PIPE_PEER_ID_CONTROLS_V1'/'actual.json'
lock=json.loads((R/'SOURCE_LOCK.json').read_bytes())
pins=lock['r56_pipe_peer_abi_v20_protected_package_actual_v1']['items']
pin=next(x for x in pins if x['path']==str(archive));raw=archive.read_bytes()
assert len(raw)==pin['bytes'] and hashlib.sha256(raw).hexdigest()==pin['sha256']
a=json.loads(raw);assert a['state']=='PASS_SCOPED_CONTROL' and a['same_original_child'] and a['original_child_handle_closed']
assert a['initial']['created']==a['terminal']['created'] and int(a['terminal']['exited'])>int(a['initial']['created'])
program=R/'R56_ABI_PIPE_PEER_ID_CONTROLS_V1'/'supervisor.py'
program_pin=next(x for x in pins if x['path']==str(program));program_raw=program.read_bytes()
assert hashlib.sha256(program_raw).hexdigest()==program_pin['sha256']
payload=ast.literal_eval(next(n.value for n in ast.parse(program_raw).body if isinstance(n,ast.Assign)
       and isinstance(n.targets[0],ast.Name) and n.targets[0].id=='CHILD'))
arch_actor={'owner':'ARCHIVED_PIPE_ABI_CHILD','pid':a['pid'],'created':a['initial']['created'],
            'code_sha256':hashlib.sha256(payload.encode()).hexdigest()}
widths={38:4,4:0,53:4,54:4,20:0,13:32,19:0}
archive_events=[]
for i,item in enumerate(a['child']['events'],1):
    assert item['stage']==2 and item['opcode'] in widths
    views=['receiver_native_calls']
    if item['opcode'] in (53,54):views.append('peer_query_calls')
    archive_events.append({'actor':arch_actor,'phase':'ARCHIVED_COMPONENT','sequence':i,
       'operation':'ABI_OPCODE_'+str(item['opcode']),'state':'RETURNED',
       'requested_bytes':widths[item['opcode']],'views':views})
for i,item in enumerate(a['child']['rejected_buffers'],1):
    assert item['stage']==0
    archive_events.append({'actor':arch_actor,'phase':'BEFORE_NATIVE_VALIDATION','sequence':i,
       'operation':'ABI_OPCODE_'+str(item['opcode']),'state':'REJECTED_BEFORE_NATIVE',
       'requested_bytes':0,'views':['validation_observations']})
arch_result=m.reconcile(archive_events,evidence_mode='PINNED_ARCHIVED_SUBSET')
returned=len(a['child']['events']);rejected=len(a['child']['rejected_buffers'])
assert arch_result['native_calls_interval']=={'lower':returned,'upper':returned}
assert arch_result['views']['validation_observations']['native_upper']==0
assert arch_result['views']['peer_query_calls']['native_upper']==6
assert arch_result['total_requested_capacity_upper']==64
assert a['child']['formal_authority'] is False and not arch_result['formal_admission']
result={'schema':'r56-counter-attribution-controls/1','state':'PASS_PURE_ATTRIBUTION_AND_PINNED_ARCHIVE_REPLAY',
 'controls':cases,'control_count':len(cases),'legacy_scalar_case':legacy,
 'archive':pin,'archive_actor_binding':arch_actor,'archived_return_records':returned,'archived_pre_native_rejections':rejected,
 'archive_attribution':arch_result,'original_archive_scope':a['child']['scope'],
 'archive_scope_upgrade':False,'new_Windows_calls':0,'new_experimental_processes':0,
 'actual_event_ids_are_reconstructed_from_pinned_serialized_order':True,
 'scope_exclusions':['all non-ABI operations and imports','parent API/I/O','formal issuer eligibility','current V3 runtime','complete R1-R8'],
 'formal_native_starts':0,'formal_quota_remaining':1,'historical_unknown_quota_restored':0}
D.mkdir()
with (D/'actual.json').open('x') as f:json.dump(result,f,indent=2);f.write('\n')
print(json.dumps({'state':result['state'],'pure_cases':len(cases),'archived_native_returns':returned,
 'archived_rejections_before_native':rejected,'archive_request_capacity':64,'new_Windows_calls':0,'runtime_starts':0}))
