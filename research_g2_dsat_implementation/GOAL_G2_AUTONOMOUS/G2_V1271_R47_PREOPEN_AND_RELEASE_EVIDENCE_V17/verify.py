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
draft=checked(ROOT/'G2_V1270_R47_PAIR_UNAPPROVED_LOCK_AND_R2_REBASE_V1'/'provisional_read_budget.json','60c704bd553a577d254e000c36f582d5126aefc91705485bbb0c76d22e9fc380')
estimate=doc(draft)
assert estimate['anchor']==ledger and estimate['original_window']==intake and estimate['pair']==staging
packet,catalogue,policy=[doc(row) for row in estimate['files']]
assert all(not t['approved'] and not t['execution_authorized'] for t in (packet,catalogue,policy))
assert policy['driver_execution_lock']==estimate['files'][0] and policy['runtime_origin_lock']==estimate['files'][1]
assert doc(policy['driver_execution_lock'])==packet and doc(policy['runtime_origin_lock'])==catalogue
assert all(t['approved_maximum'] is None for t in policy['resources']) and all(t is None for t in packet['limits'].values())
assert [v['identity'] for v in catalogue['files'][-2:]]==[None,None]

import re
refs={'V1265':previous,'V1266':staging,'V1267':outside,'V1268':checked_files,'V1269':intake,'V1270':draft}
checks={'V1265':baseline['code'],'V1266':pair['build_program'],'V1267_outer':setup['source'],'V1267_local':setup['experiment'],
        'V1268':checked(Path(checked_files['path']).with_name('verify.py'),'1744e16998e9d747f455216ef978c383366557f267b0f83e15667a8f1a5509bd'),
        'V1269':opening['program'],'V1270':estimate['checker']}
for x in checks.values():read(x)
assert closure['grid']==dict(EVIDENCE_FILE_OBSERVATION_RESERVE=72,EVIDENCE_FILE_NATIVE_RESERVE=32,all_returned=4)
assert sum(x['old_external_closes'] for x in closure['old_and_new'].values())==3
assert all(r['now_unclosed']==0 for r in closure['old_and_new'].values()) and len(closure['verified_files'])==50
paper=checked(HERE/'G2_R47_PREOPEN_AND_RELEASE_EVIDENCE_V17.md','ee85ac8d4f214a2a867f2d7dc047d9f9a3d2f1078cd0c1d592478145ac5243f0')
body=read(paper).decode()
previous_paper=a['thesis_V1263_prefix_and_late_image']['paper']
read(previous_paper)
links=[(HERE/x).resolve() for x in re.findall(r'\]\(([^)]+)\)',body)]
assert len(links)==len(set(links))==7 and set(links)=={Path(x['path']) for x in (previous_paper,*refs.values())}
for row in closure['totals'].values():
    assert f"| {row['close_returns']} | {row['events']} | {row['native_calls']} | {row['charged']:,} | {row['accepted']:,} |" in body
assert pair['pairs']['driver']['size_difference']==1124 and pair['pairs']['supervisor']['size_difference']==2
assert estimate['input_readback']['count']==160 and estimate['input_readback']['original_end_checks']==160
proj=estimate['provisional_controls']
assert proj['difference']['read_requested']==180484
assert proj['runtime_rows']==len(catalogue['files'])==154 and sum(x['bytes'] for x in catalogue['files'])==47727750
assert proj['extra_64K_reads_covered']==50 and proj['request_upper']==67060559 and proj['remaining_requests']==48305
assert proj['request_upper']+proj['remaining_requests']==67108864
assert policy['driver_path']==future_paths['driver'] and packet['input_pins'][future_paths['driver']]==candidate['sha256']
assert policy['supervisor_sha256']==updated['sha256'] and policy['runner_path']==pair['frozen_runner']['path']
report=dict(schema='g2-v1271-r47-last-output-custody/1',anchor=ledger,paper=paper,verifier=ref(Path(__file__),Path(__file__).read_bytes()),
 refs=refs,checkers=checks,previous=previous_paper,links=len(links),formal_native_starts=0,formal_native_remaining=1,
 formal_dispatch_allowed=False,goal_complete=False)
path=HERE/'evidence_index.json'
data=encode(report)
if path.exists():assert path.read_bytes()==data
else:create(path,data)
print(json.dumps([ref(path,data),report['verifier'],len(links)]))
