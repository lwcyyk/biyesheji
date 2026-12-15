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

from collections import Counter
guard=doc(owner['guard'])
start=doc(owner['start'])
startid=start['original']
end=owner['terminal']
assert not owner['late'] and owner['pipes_read_to_end'] and owner['original_close_returned'] and read(owner['stderr'])==b''
assert startid['pid']==end['pid']==new_result['ordinary_pid'] and startid['created']==end['created']
assert startid['exited']=='0' and int(end['exited'])>int(end['created'])
assert guard['held_at']<start['observed']<owner['verified_after_terminal']<=owner['guard_returned']
assert len(guard['records'])==len({r['identity'] for r in guard['records']})==9
for row in guard['records']:read(row)
assert doc(owner['stdout'])==dict(receipt=owner['receipt'],state=new_result['state'],cases=111,issue=None)
plan=doc(new_result['intent'])
assert plan['outer']==owner['intent'] and plan['grid']==[[i,j] for i in range(1,19) for j in range(1,7)]
assert plan['streams']==[['both_exact',272,80],['last_api_short',271,80],['last_event_short',272,79]]
defs={x.targets[0].id:ast.literal_eval(x.value) for x in ast.parse(original).body if isinstance(x,ast.Assign)
    and getattr(x.targets[0],'id',None) in ('T20_IDS','T20_PHASES','T20_RECOVERY_CAPS','T20_PHASE_BASE_CAPS','EVIDENCE_CAPS')}
caps=defs['EVIDENCE_CAPS']
slots=plan['slots']
assert len(slots)==16 and sum(slots.values())==base['candidate_numbers']['R6']['child_payload_bytes']==933888
for v in defs['T20_IDS'].values():
    for phase in defs['T20_PHASES']:
        cap=defs['T20_RECOVERY_CAPS'][v] if phase=='RECOVERY' else defs['T20_PHASE_BASE_CAPS'][phase]
        assert slots['T20_'+v+'_'+phase+'.json']==cap
assert slots['STATE_WITNESS.json']+sum(n for k,n in slots.items() if k.startswith('T20_'))==131072
for name,cap in caps.items():
    if name not in ('physical_journal.jsonl','STATE_WITNESS.json'):assert slots[name]==cap
output_dir=Path(owner['receipt']['path']).parent
assert len(new_result['cases'])==111 and {p.name for p in output_dir.iterdir() if p.is_dir()}==set(new_result['cases'])
verified_files=[];seen=set();initial=Counter();full={};highest=0
def verify_one(row,files):
    global highest
    directory=output_dir/row['label']
    names=list(files);count=len(row['handles'])
    assert [r['leaf'] for r in row['results']]==names
    assert row['spent']==files and row['claimed']==sorted(names)
    assert len(row['events'])==count*5 and sum(row['counts'].values())==count*17
    assert {p.name for p in directory.iterdir()}==set(names[:count])
    if count:
        assert row['counts']['HARNESS_IO/NATIVE/EVIDENCE_OUTPUT/GetCurrentProcess']==count*6
        assert row['counts']['HARNESS_IO/NATIVE/EVIDENCE_OUTPUT/K32GetProcessMemoryInfo']==count*6
        assert 0<row['peak']<=268435456
        highest=max(highest,row['peak'])
    else:assert row['peak'] is None and not row['counts']
    for n,rec in enumerate(row['results']):
        leaf=rec['leaf']
        assert rec['bytes']==files[leaf]
        if n>=count:
            assert n==len(names)-1 and rec['file'] is None and rec['issue'] and not (directory/leaf).exists()
            continue
        assert rec['issue'] is None and Path(rec['file']['path'])==directory/leaf
        body=read(rec['file'])
        assert len(body)==files[leaf] and body.endswith(b'\n')
        obj=json.loads(body)
        if len(names)==1:assert obj=={'scope':'ORDINARY_COUNTER_TEST_ONLY','item':'fixed-test-data'}
        else:assert obj['scope']=='ORDINARY_SIZE_CONTROL_ONLY' and not obj['test_evidence'] and set(obj['padding'])=={'x'}
        st=(directory/leaf).stat()
        assert st.st_nlink==1 and st.st_size==len(body) and (st.st_dev,st.st_ino) not in seen
        seen.add((st.st_dev,st.st_ino));verified_files.append(rec['file'])
        assert row['handles'][n]==dict(path=rec['file']['path'],closed=True,admission_started=True,invoked=True,returned=True)
        op=row['events'][n*5:n*5+5]
        assert [o['op'] for o in op]==['open/create','write','flush','fsync','close']
        assert all(o['outcome']=='RETURNED' and o['realm']=='NATIVE' and o['owner']=='EVIDENCE_IO' for o in op)
        assert op[1]['accepted']==op[1]['requested']==len(body)
    return count
for i,j in plan['grid']:
    row=new_result['cases'][f'n{i:02d}e{j:02d}']
    assert row['native_limit']==i and row['event_limit']==j
    count=verify_one(row,{'stdout.log':64})
    reason='EVIDENCE_FILE_OBSERVATION_RESERVE' if j<5 else ('EVIDENCE_FILE_NATIVE_RESERVE' if i<17 else None)
    assert count==int(reason is None) and row['results'][0]['issue']==reason
    initial[reason or 'all_returned']+=1
assert initial=={'EVIDENCE_FILE_NATIVE_RESERVE':32,'EVIDENCE_FILE_OBSERVATION_RESERVE':72,'all_returned':4}
for name,n,e in plan['streams']:
    row=new_result['cases'][name]
    assert row['native_limit']==n and row['event_limit']==e
    count=verify_one(row,slots)
    issue=row['results'][-1]['issue']
    assert count==(16 if name=='both_exact' else 15)
    assert issue=={(272,80):None,(271,80):'EVIDENCE_FILE_NATIVE_RESERVE',(272,79):'EVIDENCE_FILE_OBSERVATION_RESERVE'}[n,e]
    full[name]=dict(files=count,close_returns=count,issue=issue,charged=sum(row['spent'].values()),
       accepted=sum(v['accepted'] for v in row['events'] if v['op']=='write'),events=len(row['events']),
       native_calls=sum(row['counts'].values()),sampled_process_peak=row['peak'])
assert len(verified_files)==50 and (full['both_exact']['accepted'],full['last_api_short']['accepted'],full['last_event_short']['accepted'])==(933888,409600,409600)
pairs={}
for label,earlier in failed['cases'].items():
    trace=doc(earlier['before'])
    if earlier['after']:read(earlier['after'])
    native=trace['limits']['native'];obs=trace['limits']['events']
    current=new_result['cases'][f'n{native:02d}e{obs:02d}']
    assert earlier['all_closed'] and not any(not x['returned'] for x in current['handles'])
    pairs[label]=dict(original_issue=trace['first_issue'] and trace['first_issue']['reason'],
        old_open_after_driver=trace['live_after_driver'],old_marker=trace['close_marked'],old_external_closes=earlier['fixture_only_closes'],
        now_opened=bool(current['handles']),now_unclosed=0,now_issue=current['results'][0]['issue'])
assert sum(r['old_external_closes'] for r in pairs.values())==3
assert new_result['cases']['n17e05']['results'][0]['file']['sha256']==failed['cases']['exact']['after']['sha256']
result=dict(schema='g2-v1268-r47-independent-last-close/1',anchor=ledger,original=previous,pair=staging,actual=outside,
    state='RESIDUAL_BUDGET_BOUNDARIES_CLOSED_FOR_ORDINARY_FILE_TESTS',
    grid=initial,totals=full,old_and_new=pairs,verified_files=verified_files,inspected_files=len(verified_files),
    old_cost=dict(events_per_file=5,observed_native_calls_per_file=17,RSS_query_pairs=6),
    release_peak_observed_in_fixture=highest,release_peak_basis='Same short-lived ordinary Python input process. Peak recorded inside RSS checks only.',
    limits=['No actual suite, publication, approver or formal input. Workloads are named local size controls only. R812 old production files stay unmodified.',
      'The residual guard assumes sequential operation with the R812 FaultSchedule and known remaining counters. It does not bound live RSS failures, I/O errors, OS waits or failed handle returns.',
      'The 16 names occupy all 933888 bytes of the conditional inner file cap. Remaining R6/R7 owners, actual exception shapes, timing and the complete formal chain remain open.'],
    formal_native_starts=0,formal_native_remaining=1,formal_R47_starts=0,formal_R56='NOT_RUN',formal_dispatch_allowed=False,
    formal_approved_resources=a['formal_approved_resources'],actual_formal_overrun='UNKNOWN',ordinary_remaining=0,
    automatic_retries=0,protected_writes=0)
target=HERE/'files_and_returns.json'
data=encode(result)
if target.exists():assert target.read_bytes()==data
else:create(target,data)
print(json.dumps([ref(target,data),ref(Path(__file__),Path(__file__).read_bytes()),initial,full]))
