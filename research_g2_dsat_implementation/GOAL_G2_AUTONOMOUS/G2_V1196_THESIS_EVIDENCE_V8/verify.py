"""Recompute the V8 paper comparisons using only checked receipts."""
import re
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
ledger=checked(ROOT/"G2_V1187_PARTIAL_LEDGER_V1.json","dd5dada41a04ce63a1ee7cc8968957ef646924f04adbae29ab7a45f456144718")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1187'
assert prior['acceptance']['sha256']=='d7c2f22c8d815cfa0c7a445301bfd758628be4484dc3c7fbb6ebdadad254331f'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

if not __debug__:raise RuntimeError('assertions required')
refs={}
def take(key,name,sha):
    refs[key]=checked(ROOT/name,sha)
    return doc(refs[key])
paper=checked(HERE/'G2_THESIS_EVIDENCE_V8.md','2b427dbaee5af019b8631dc92faa46925bdc07830bc5cc2cd83721e28c1f5520')
v7=a['thesis_V1177_scoped_evidence']
read(v7['report'])
refs['V7']=v7['report']
entry=a['native_V1179_V1180_ordinary_originals_in_same_clock_tail']
refs['V1180']=entry['receipt']
one=doc(refs['V1180'])
for row in one['archive']:read(row)
assert one['first_verdict']=='UNKNOWN_NO_RETRY' and one['ordinary_exit']==0
assert [x['original_body'] for x in one['streams'].values()]==[512,512]
assert one['outer_wait_return_margin_ns']==11906959000 and one['first_live_handles']==202
for lane,row in one['streams'].items():
    assert row['prefix']+row['original_body']+sum(row['new_read_returns'])==len(read(row['file']))
    assert row['eof'] and row['new_read_returns'][-1]==0
refs['V1186']=a['native_V1181_to_V1186_worktree_timed_read_and_retention']['receipt']
lanes=doc(refs['V1186'])
assert len(lanes['simulated_boundaries'])==7
assert [len(read(lanes['late']['streams'][k]['file'])) for k in ('stdout','stderr')]==[777,1296]
reject=take('V1189','G2_V1189_NATIVE_OUTSIDE_CONTROL_REPAIR_V1/failure_and_repair.json',
     'e6ae2cd88ec8bc5553e83781e7974adabb5c07e1ea1a2aa16016c651d7dc71b5')
pre=take('V1190','G2_V1190_NATIVE_CURRENT_PROCESS_AND_SOURCE_PREFLIGHT_V1/preflight.actual.json',
     'ea07dfcc85c40dc525f0fde6c951ca055f3eb69208aadc3d420de49806a3beae')
pair=take('V1192','G2_V1192_NATIVE_NORMAL_PAIR_ARCHIVE_AUDIT_V1/normal_pair.actual.json',
     '1e424771cbcf9618e83bcf21b4d281c4d8e64ce75f4a6ba5b5b41100f25842c8')
cost=take('V1195','G2_V1195_NATIVE_SILENCE_AND_REGISTRATION_CLOCK_V1/clock_reconciliation.actual.json',
     'd2d1f9f45efea7e9768542b09cec908532bd2912b6fbe5119d733c69ed9f78c6')
assert all(case['anchor']==ledger for case in (reject,pre,pair,cost))
assert doc(reject['old_main'])['original_wait_return']==1
assert read(reject['stderr']).decode().splitlines()[-1]==reject['issue']
assert reject['ordinary_children_created_by_failed_launcher']==reject['V1188_attempts_remaining']==0
assert pre['repaired_source']==reject['repaired'] and pre['normal']['actor']==pre['end_actor']
assert pre['negative_pid']=='ORIGINAL_PID_CHANGED' and pre['final']['live_handles']==0
read(reject['repaired'])
assert sum(len(read(x)) for x in pair['artifact_inventory'])==pair['retained_bytes']==38554
assert len(pair['artifact_inventory'])==18 and len(pair['negative_controls'])==8
fees=pair['R2_by_process']
assert {k:sum(z[k] for z in fees.values()) for k in pair['selected_R2_and_clock_totals']}==pair['selected_R2_and_clock_totals']
for key,r in doc(pair['receipt'])['original_processes'].items():
    assert r['birth']==r['at_release']==pair['originals'][key]['birth'] and r['exit']==0
    assert r['terminal']['same_original_handle'] and r['terminal']==pair['originals'][key]['terminal']
assert pair['collector_archive_bytes']==445+8192+2110 and pair['held_with_extra_sources']==203
q=doc(cost['paired'])
full=doc(cost['integrated'])
extra={}
for key,c in q['groups'].items():
    extra[key]=0
    for lane in c['lanes'].values():
        read(lane['body'])
        extra[key]+=sum(row['status']==258 for row in lane['all_timed_result_calls'])
assert extra=={'existing':38,'revised':0}
for lane in full['lanes'].values():
    assert read(lane) and lane['EOF']
assert full['manager']['clock_reads']==full['transport']['clock_reads']==38040
assert full['silence']['elapsed_ns']==19249652500 and q['elapsed_ns']==19249355400
assert cost['integrated_silence_counter_change']==dict(tail_calls=1,tail_read_requests=4,clock_reads=2)
projection=cost['conditional_selected_rows']
margins={}
for key,row in projection.items():
    measured=row['observed_1194_substitution']
    diff=row['old_periodic_wait_with_38_timeouts_same_other_terms']['conditional_clocks']-measured['conditional_clocks']
    assert diff==2*(extra['existing']-extra['revised'])==76
    margins[key]=40000-measured['conditional_clocks']
assert margins==dict(positive=23,positive_then_guard_close_failure=14)
assert margins['positive_then_guard_close_failure']-4*4==-2
refs.update(V1188=reject['old_main'],V1191=pair['receipt'],V1193=cost['paired'],V1194=cost['integrated'])
for label,x in [('V1192','G2_V1192_NATIVE_NORMAL_PAIR_ARCHIVE_AUDIT_V1'),('V1195','G2_V1195_NATIVE_SILENCE_AND_REGISTRATION_CLOCK_V1')]:
    f=ROOT/x/'verify.py'
    refs[label+'_checker']=ref(f,f.read_bytes())
assert refs['V1192_checker']['sha256']=='38aeae8c9c3da9c33eb8ade49a84385326bb785144c3a13e04d79456d72e0b3d'
assert refs['V1195_checker']['sha256']=='1b37a91e56825025d19425a58554c2fca0a7e545f9f47afe34c0d5971981571d'
index=dict(schema='g2-thesis-evidence-8/1',anchor=ledger,report=paper,verifier=ref(Path(__file__),Path(__file__).read_bytes()),
      refs=refs,V1188_failure=reject['issue'],V1188_retried=False,
      measured_pair_fees=fees,quiet_timeout_queries=extra,integrated_fixture_clocks=38040,
      conditional_margins=margins,formal_dispatch_allowed=False,formal_R56='NOT_RUN',formal_28_54='NOT_RUN',
      formal_native_starts=0,formal_native_remaining=1,formal_values=a['formal_approved_resources'],
      goal_complete=False,formal_actual_overrun='UNKNOWN')
if __name__=='__main__':
    idx=HERE/'evidence_index.json'
    assert idx.read_bytes()==encode(index)
    links=re.findall(r'\]\(([^)]+)\)',read(paper).decode('utf8'))
    assert all((HERE/name).is_file() for name in links)
    print(json.dumps([ref(idx,idx.read_bytes()),index['verifier'],len(links),'V8_ARCHIVE_VERIFIED_ONLY']))
