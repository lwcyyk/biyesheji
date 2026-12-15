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
ledger=checked(ROOT/"G2_V1264_PARTIAL_LEDGER_V1.json","2b838f9613b3212db5e900c87a4b3be43cb00fc12efa3b3a1cd23d3a8d6077f9")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1264'
assert prior['acceptance']['sha256']=='88036955cd32c9c8f6dbd490f723f3ae65722a21a1eaf763869e1ee17ea29d5e'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

import ast
if not __debug__:raise RuntimeError('assertions required')
review=a['r47_V1200_R997_resource_decision_inputs']['review']
base=doc(review)
source=base['refs']['driver']
supervisor=base['refs']['R997']
program=doc(base['refs']['R812_width'])['input_refs']['executable']
assert source['sha256']=='a22408e1a22562dea7e5aafd373e41f6a49e5d0dc90dd035b42776ecf4a25760'
assert supervisor['sha256']=='e7a4d60304e613f710bceaf03a354f0384cf0533447e6621c607dd9fdeb4dd59'
assert program['sha256']=='50f885251e42eb8cd1fbf5d4fbcc01efdbe8b9f4d4379e16664d4d0f3d4a9869'
original=read(source)
assert source['sha256'] in read(supervisor).decode()
assert all(x is None for x in base['approved'].values()) if 'approved' in base else not base['execution_authorized']
previous=checked(ROOT/'G2_V1265_R47_OUTPUT_LAST_CALL_AND_CLOSE_V1'/'actual'/'files.actual.json','86dae51297d9e5b07a8db8e5df5f9bd86e545b51a3288222d356677a21a9bbb5')
failed=doc(previous)
baseline=doc(failed['intent'])
assert failed['anchor']==ledger and baseline['program']==program and baseline['source']==source
assert failed['ordinary_remaining']==failed['driver_main_starts']==failed['runner_starts']==failed['automatic_retries']==0
assert baseline['code']['sha256']=='9efeda27fb2b12375dc1be17aaa859936f3badb15437e11c5acb7e5d00cb7c82'
read(baseline['code']);read(baseline['scope'])
for label,row in failed['cases'].items():
    x=doc(row['before'])
    expected=label not in ('exact','cannot_open')
    assert x['live_after_driver']==expected and row['fixture_only_closes']==int(expected) and row['all_closed']
    if expected:
        assert x['close_marked'] and x['branch_line']==1129 and x['source_close_line']==1130
        assert x['unclosed_file']['size']==64 and read(row['after'])==read(failed['cases']['exact']['after'])
        assert [e['op'] for e in x['events']]==['open/create','write','flush','fsync']
staging=checked(ROOT/'G2_V1266_R47_PREOPEN_COST_AND_ORIGINAL_RETURNS_V1'/'staged_pair.json','e9cd55f2c3a537db769be300441c1595e7c6a9fc39e3c5e5ea1b9ad1c0f6b142')
pair=doc(staging)
assert pair['anchor']==ledger and pair['original_control']==previous and not pair['protected_publication']
candidate=pair['pairs']['driver']['local']
updated=pair['pairs']['supervisor']['local']
assert candidate['sha256'] in read(updated).decode() and digest(read(candidate))==candidate['sha256']
for k in ('patch','build_program','frozen_runner','previous_policy','previous_runtime','previous_execution_lock'):read(pair[k])
outside=checked(ROOT/'G2_V1267_R47_FINAL_FILE_AND_TOTAL_PAYLOAD_V1'/'outside.actual.json',
    '04301e05cb804b56a5940ebc3f857cddee898b14f59605d7375ee6f5a209e3d9')
owner=doc(outside)
new_result=doc(owner['receipt'])
setup=doc(owner['intent'])
assert new_result['anchor']==owner['anchor']==setup['anchor']==ledger
assert owner['state']=='ORDINARY_PAYLOAD_BOUNDARY_FILES_CLOSED' and owner['ordinary_remaining']==0 and owner['exit']==0
assert new_result['state']=='RECORDED_SINGLE_AND_CUMULATIVE_OUTPUT_BOUNDARIES'
assert setup['staging']==staging and setup['program']==program and setup['ordinary_test_count']==1
assert new_result['supervisor_starts']==new_result['driver_main_starts']==new_result['runner_starts']==0
assert new_result['ordinary_remaining']==new_result['automatic_retries']==new_result['formal_native_starts']==0
for k in ('scope','helper','source','experiment'):read(setup[k])
checked_files=checked(ROOT/'G2_V1268_R47_OUTPUT_CUSTODY_AND_COST_READBACK_V1'/'files_and_returns.json','d492059fc68a2baf16c7d24d25fa1b5ecfb03c09542000a67813a041b959ee99')
closure=doc(checked_files)
assert closure['anchor']==ledger and closure['actual']==outside and closure['pair']==staging
assert closure['inspected_files']==50 and closure['ordinary_remaining']==0
for f in closure['verified_files']:read(f)

from copy import deepcopy
from collections import Counter
prior_policy=doc(base['refs']['policy'])
parent_origin=doc(prior_policy['runtime_origin_lock'])
parent_lock=doc(prior_policy['driver_execution_lock'])
prior_cost=doc(base['refs']['step'])
assert prior_cost['draft']==base['refs']['policy'] and prior_cost['catalogue']==prior_policy['runtime_origin_lock']
assert len(parent_origin['files'])==152 and not parent_origin['approved']
assert not parent_lock['approved'] and not prior_policy['approved']
future_paths={k:z['proposed_path'] for k,z in pair['pairs'].items()}
for k,old in [('driver',source),('supervisor',supervisor)]:
    assert pair['pairs'][k]['predecessor']==old and pair['pairs'][k]['future_identity'] is None
    assert Path(future_paths[k]).parent==Path(old['path']).parent
    assert len(Path(future_paths[k]).parts)==len(Path(old['path']).parts)
working=ROOT.parent/'2026-12-12_r1266'
intake=checked(ROOT/'G2_V1269_R47_SOURCE_IDENTITY_AND_UNSIGNED_INTAKE_V1'/'intake.actual.json','e29dc680a75b245da43efdd7f29de1ed5d09e9fd45735441346b744735a2d6ef')
window=doc(intake)
opening=doc(window['claim'])
assert opening['anchor']==window['anchor']==ledger and window['state']=='CURRENT_ORIGINALS_AND_WORKSPACE_PAIR_HELD'
assert window['elapsed_start']<=window['all_open_at']<=window['terminal_check']<=window['all_close_returned_at']
observed=window['records']
assert window['ordinary_remaining']==window['formal_R47_starts']==window['formal_native_starts']==0
assert len(observed)==len({r['identity'] for r in observed})==160
assert Counter(r['kind'] for r in observed)==dict(runtime=152,other=5,historical_supervisor=1,local_pair=2)
for row,expected in zip(observed[:152],parent_origin['files'],strict=True):
    assert all(row[k]==expected[k] for k in ('path','bytes','identity','links','sha256'))
for item in observed[152:157]:assert item['sha256']==parent_lock['input_pins'][item['path']]
for item,row in zip(observed[-3:],(supervisor,candidate,updated),strict=True):
    assert all(item[k]==row[k] for k in ('path','bytes','sha256')) and item['links']==1
assert all(z['body_and_EOF_requested']==z['bytes']+1 for z in observed)

from math import ceil
doc_path=working/'driver.execution_lock.unapproved.json'
runtime_path=working/'runtime.origin.r1266.unapproved.json'
policy_path=working/'supervisor.policy.r1266.unapproved.json'
test=deepcopy(parent_lock)
pins=test['input_pins']
assert len(pins)==8 and pins.pop(source['path'])==source['sha256']
pins[future_paths['driver']]=candidate['sha256']
test['output_root']=str(working/'verification_runs'/'poison28_001')
assert not test['approved'] and not test['execution_authorized'] and test['approval_response_sha256'] is None and test['approval_response_path'] is None
assert test['automatic_reruns']==0 and test['max_suite_runs']==1 and len(test['test_IDs'])==28
assert not test['eight_resource_budgets_closed'] and not test['external_wall_supervision_approved'] and all(v is None for v in test['limits'].values())
# Keep all archive entries including the prior driver as a conservative sizing sensitivity.
# Never attribute a staged file identity to a future installed path.
runtime={k:deepcopy(parent_origin[k]) for k in ('schema','approved','closure_verified','G4_resolution_approved','execution_authorized',
                                             'windows_build','runner_sha256','files')}
runtime.update(state='UNAPPROVED_PENDING_PAIRED_PHYSICAL_ORIGINALS',driver_sha256=candidate['sha256'],
    supervisor_sha256=updated['sha256'],published_supervisor_checked_sha256=None,receipt_selected_supervisor=None,
    scope='Conservative input proposal. Earlier 152 paths retained for comparison. Two additional protected identities and complete same-run mapping unresolved.')
for name,item in [('driver',candidate),('supervisor',updated)]:
    runtime['files'].append(dict(path=future_paths[name],bytes=item['bytes'],sha256=item['sha256'],links=None,identity=None))
assert not runtime['approved'] and not runtime['closure_verified'] and not runtime['G4_resolution_approved'] and not runtime['execution_authorized']
assert len(runtime['files'])==len({Path(x['path']) for x in runtime['files']})==154
policy=deepcopy(prior_policy)
policy.update(driver_path=future_paths['driver'],supervisor_sha256=updated['sha256'],
    output_root=str(working/'observer_run_001'),runtime_origin_lock=ref(runtime_path,encode(runtime)),
    driver_execution_lock=ref(doc_path,encode(test)))
assert policy['child_argv'][-3:]==[source['path'],'--execution-lock',prior_policy['driver_execution_lock']['path']]
policy['child_argv'][-3:]=[future_paths['driver'],'--execution-lock',str(doc_path)]
assert policy['approved']==policy['execution_authorized']==policy['parent_and_child_resource_scope_approved']==False
assert all(policy[t] is None for t in ('approval_record','resource_bound_certificate','evidence_bound_certificate','observer'))
assert all(r['approved_maximum'] is None and r['approval_status']=='PENDING' for r in policy['resources'])
assert policy['max_launches']==1 and policy['automatic_reruns']==0 and policy['test_ids']==test['test_IDs']
assert Path(policy['driver_path']).name==Path(candidate['path']).name
assert policy['runner_path']==pair['frozen_runner']['path']
def declarations(raw):
    return {node.targets[0].id:node.value for node in ast.parse(raw).body if isinstance(node,ast.Assign) and isinstance(node.targets[0],ast.Name)}
constants=declarations(read(updated))
for key,label in [('DRIVER','driver'),('SUPERVISOR','supervisor')]:
    assert ast.literal_eval(constants[key].args[0])==future_paths[label]
assert ast.literal_eval(constants['DRIVER_SHA'])==candidate['sha256']
scope=prior_cost['conditional_explicit_R2']
sample=doc(prior_cost['sample'])
originals=sample['runtime']['source_rows']+sample['other_control_read_calls']['source_rows']
def sites(path):
    path_id=digest(str(Path(path)).encode('utf8'))
    return [row for row in originals if row['path_sha256']==path_id]
for old,retained,control in [(source,1,2),(supervisor,0,1)]:
    counts=sites(old['path'])
    assert sum(r['kind']=='runtime' for r in counts)==retained and sum(r['kind']=='control' for r in counts)==control
    for r in counts:
        assert r['sha256']==old['sha256'] and r['file_size_before']==old['bytes']
def cost(path,size):
    n=ceil(size/65536)+1
    return Counter(attempts=3*len(Path(path).parts)+6+n,files_opened=1,
        read_requested=size+1+int(size%65536!=0),read_returned=size)
fixed=Counter(scope['fixed_rows'])
moves={}
for name,old,item,multiplicity in [('driver',source,candidate,2),('supervisor',supervisor,updated,1)]:
    physical=future_paths[name]
    before=cost(old['path'],old['bytes'])
    after=cost(physical,item['bytes'])
    delta=Counter({k:(after[k]-before[k])*multiplicity for k in after})
    fixed.update(delta)
    fixed.update(after)
    moves[name]=dict(control_substitutions=multiplicity,control_change=delta,new_catalogue_read=after)
assert fixed['files_opened']==168
limits=prior_cost['fixed_preflight_caps']
delta=Counter({k:fixed[k]-scope['fixed_rows'][k] for k in fixed})
ceiling=scope['request_upper_before_extra_data_reads']+delta['read_requested']
attempts=scope['attempt_upper_before_extra_data_reads']+delta['attempts']
extra=min((limits['read_requested']-ceiling)//65536,limits['io_attempts']-attempts)
assert extra>=0
upper=ceiling+65536*extra
trials=attempts+extra
clock_upper=2+trials-(7+fixed['files_opened'])
expected_bytes=sum(r['bytes'] for r in runtime['files'])
assert expected_bytes==47549520+candidate['bytes']+updated['bytes']
assumptions={'runtime_rows':154,'runtime_source_bytes':expected_bytes,'fixed':fixed,'difference':delta,
   'changes':moves,'seven_variable_inputs_at_two_MiB_each':scope['varying_document_names'],
   'max_parts_including_drive':scope['max_path_parts_including_drive'],'before_extra_requests':ceiling,'before_extra_attempts':attempts,
   'extra_64K_reads_covered':extra,'request_upper':upper,'attempt_upper':trials,'QPC_upper':clock_upper,
   'remaining_requests':limits['read_requested']-upper,'remaining_ordinary_API_if_assumptions_hold':8192-32-clock_upper}
assert 0<=assumptions['remaining_requests']<65536
assert all(len(p.parts)<=10 for p in (doc_path,runtime_path,policy_path,Path(test['output_root']),Path(policy['output_root'])))
destinations=[(doc_path,encode(test)),(runtime_path,encode(runtime)),(policy_path,encode(policy))]
files=[ref(path,raw) for path,raw in destinations]
assert len(working.parts)==4 and working.resolve().parent==ROOT.parent.resolve() and working.name=='2026-12-12_r1266'
assert all(path.parent==working and path.name.endswith('.unapproved.json') for path,_ in destinations)
assert not Path(test['output_root']).exists() and not Path(policy['output_root']).exists()
if not working.exists():
    working.mkdir()
    for path,raw in destinations:create(path,raw)
for file in files:read(file)
assert all(not path.stat().st_file_attributes&0x400 and path.stat().st_nlink==1 for path,_ in destinations)
assert doc(policy['driver_execution_lock'])==test and doc(policy['runtime_origin_lock'])==runtime
summary=dict(schema='g2-v1270-r1266-unsigned-candidate-and-read-budget/1',anchor=ledger,original_window=intake,pair=staging,
  checker=ref(Path(__file__),Path(__file__).read_bytes()),files=files,prior_reconciliation=base['refs']['step'],
  state='DRAFT_LINKS_AND_SIZING_ONLY',provisional_controls=assumptions,
  input_readback=dict(count=len(observed),runtime_bytes=sum(i['bytes'] for i in observed[:152]),
     single_intake_requests=sum(i['body_and_EOF_requested'] for i in observed),
     original_end_checks=160,staged_identities_not_copied=True),
  protected_identity_pending=future_paths,unapproved_flags=[k for k in ('approved','execution_authorized','eight_resource_budgets_closed',
    'normal_and_failure_evidence_bound_proved','runtime_closure_approved','external_wall_supervision_approved') if not test[k]],
  scope=['Three unsigned files only. The policy cannot dispatch. Proposed paths have no receipt, link count or file ID. Earlier physical identities identify recorded inputs only.',
     'The sizing scenario keeps all 152 archived slots plus both intended new originals. The supervisor control read is separate. Two Driver control reads account for a 2248-byte increase.',
     'Same per-file behavior, 7 variable documents each up to 2 MiB with at most ten components, and 50 extra data reads. The QPC estimate covers only this successful preparation model. Post-launch API and cleanup remain to be proved.',
     'Earlier response widths do not establish every trace, conflict, timeout or outer owner. No approval, actual Native run, regression run or protected publication.'],
  formal_native_starts=0,formal_native_remaining=1,formal_R47_starts=0,formal_R56='NOT_RUN',protected_writes=0,
  formal_dispatch_allowed=False,formal_approved_resources=a['formal_approved_resources'],formal_actual_overrun='UNKNOWN')
path=HERE/'provisional_read_budget.json'
data=encode(summary)
if path.exists():assert path.read_bytes()==data
else:create(path,data)
print(json.dumps([ref(path,data),summary['checker'],summary['input_readback'],files]))
