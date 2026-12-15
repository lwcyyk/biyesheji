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
ledger=checked(ROOT/"G2_V1350_PARTIAL_LEDGER_V1.json","20d873d67cfcd5c4c3ad309b3942236b58c3060aca1ec3b7fefd0da7f795f498")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1350'
assert prior['acceptance']['sha256']=='55ed3fb7d96d22b59b93590b5ccc52eb5201c9d155936a46284b31b6bf99141d'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

from pathlib import Path
import re
def current(path):return ref(path,path.read_bytes())
signatures=[["G2_V1351_NATIVE_PRODUCER_TERMINAL_WIDTHS_V1/envelope.json","131feb0e1fca95960366801ee59b2b811c41b46917bafbd5bfea5cd152824520"],["G2_V1352_NATIVE_WIDTH_INDEPENDENT_V1/independent.json","7fcd5fbdacad6f18724a318300cca8aa960b2f5eba28ae5f9a35b75ccb7c9600"],["G2_V1353_R56_CURRENT_CATALOGUE_SAME_W_V1/observations/outside.actual.json","2579c2ca896b6c0ba6473d7f4b45d8d0b621d1de199d53f6a9f7bd8c3ef8c719"],["G2_V1354_R56_H_ORIGIN_DIGEST_RECONSTRUCTION_V1/independent.json","7a52aef7e0fdaeb098a0581f21ffe5f2c52bc1120deab01b1888dac9cc999691"],["G2_V1355_R56_CODEC_INPUT_ONLY_V1/actual/outside.actual.json","1084b6d84decea59f661a2ed0ed698c6148650fa4cf407cd18b8b75819be04b2"],["G2_V1356_R56_CODEC_CATALOGUE_AND_ROOT_COST_V1/independent.json","f2e0abffe38667b7ac981c21fbf2786e20af80e64c959fd3cc8853fdd93f2232"],["G2_V1357_R56_CURRENT_GROUPS_READ_BOUND_V1/ordinary.json","aa29033890d41d0573a6500878da7ae9d2ba59ba93e59591394db7cbe0c023c9"],["G2_V1358_R47_R1266_CURRENT_BOUND_RECONCILIATION_V1/reconciliation.json","425340b2d7a75af702b49e389dea13ed2b2b964076c82e6e8873ca96d284d29e"],["G2_V1359_R47_SAMPLE_DRAIN_RESERVATION_V1/bounds.json","5d0f4e672d49967d09f879133cb285f6b2cc346ce745a4dfbb85d69574b4327c"]]
refs={'V'+str(i+1351):checked(ROOT/path,sha) for i,(path,sha) in enumerate(signatures)}
n,rep,early,h,codec,fix,groups,cost,slots=[doc(x)for x in refs.values()]
assert n['anchor']==rep['anchor']==h['anchor']==fix['anchor']==cost['anchor']==slots['anchor']==ledger
assert rep['source']==refs['V1351'] and h['receipt']==refs['V1353'] and fix['source']==refs['V1355']
assert h['state']==early['state']=='UNKNOWN_NO_RETRY' and h['unstarted']==['L','W'] and fix['reference']==refs['V1354']
assert doc(groups['intent'])['catalogue']==refs['V1356'] and slots['source']==refs['V1358']
for v in (rep,h,fix):
    for item in v['inventory']:read(item)
assert doc(early['intent'])['anchor']==doc(codec['intent'])['anchor']==doc(groups['intent'])['anchor']==ledger
assert all(t['ordinary_remaining']==0 for t in (early,codec,groups))
assert early['held']==early['released']==131 and codec['held']==codec['released']==124 and groups['held']==groups['closed']==111
assert [t['exit']for t in h['terminals'].values()]==[2,2] and fix['returned']==0
assert [t['original']['pid']for t in h['terminals'].values()]==[30940,43168]
assert all(all(t['streams'][k]['eof'] for k in ('stdout','stderr')) for t in h['terminals'].values()) and all(fix['eof'].values())
assert all(x['formal_native_starts']==0 and x['formal_native_remaining']==1 and not x['formal_dispatch_allowed'] for x in (n,rep,early,h,codec,fix,groups,cost,slots))
assert all(x['actual_formal_overrun']=='UNKNOWN' for x in (n,rep,fix,groups,cost,slots))
assert not groups['formal_credit'] and not doc(fix['catalogue'])['execution_authorized']
assert not doc(cost['review'])['execution_authorized'] and cost['formal_approved_resources']==a['formal_approved_resources']
assert len(early['reports'])==2 and h['counts']==[117,118]
assert len(h['inventory'])==28 and len(fix['inventory'])==11
assert fix['partial_calls']['current_partial']==8264 and fix['partial_read']['if_joint']==37803419
assert fix['counts']=={'ROOT':92,'H':96,'L':102,'W':102}
assert groups['cases'][0]['optimistic_signed_gap']==4248987-5933718+1423953+474651==213873
assert groups['cases'][0]['signed_gap_with_identities']==237393
assert rep['conditional_gap_without_these_three']==202262 and rep['sum_five']==1413691
assert slots['model_effects']['peak_reduction']==8578 and cost['timing']['last_9999_ticks']['outcome']=='SAMPLE_LIMIT'
assert slots['boundaries'][1]['last_fit']==8604 and cost['timing']['selected_projections'][-1]['remaining']==-236
assert cost['admitted']['runtime_rows']==154
for z in [cost['raw'],cost['retained_normal'],cost['original_checker'],cost['driver'],cost['supervisor'],*cost['reused'].values()]:read(z)
previous=a['thesis_V1349_native_joint_R7']['paper']
refs.update(reconstructed=h['reconstruction'],catalogue=fix['catalogue'],limits=n['scope'],review=cost['review'])
checks={'V1351':n['program'],'V1352':rep['program'],'V1353':doc(early['intent'])['owner'],
        'V1353_subject':doc(early['intent'])['script'],'V1353_freeze':doc(doc(early['intent'])['inputs'])['source'],
        'V1354':h['program'],'V1355':doc(codec['intent'])['owner'],'V1355_reader':doc(codec['intent'])['reader'],
        'V1356':fix['program'],'V1357':doc(groups['intent'])['program'],'V1358':cost['program'],'V1359':slots['program']}
for v in [previous,*refs.values(),*checks.values()]:read(v)
paper=current(HERE/'G2_CURRENT_ADMISSION_V26.md')
raw=read(paper).decode()
links=[(HERE/t).resolve() for t in re.findall(r'\]\(([^)]+)\)',raw)]
assert len(links)==len(set(links))==14 and set(links)=={Path(t['path'])for t in (previous,*refs.values())}
for key,z in slots['table'].items():
    vals=[int(key),z['previous'],z['refined'],z['remaining_nonfinal'],z['selected_126_wait_headroom']]
    assert '| '+' | '.join(f'{x:,}'.replace('-',chr(8722))for x in vals)+' |' in raw
for num in [*rep['widths'].values(),n['projection']['local'],n['projection']['outer_selected'],rep['ignoring_manager_observer_and_outer'],
    rep['conditional_gap_without_these_three'],fix['partial_read']['partial']['named_charge_total'],fix['partial_read']['external_current_once'],
    groups['paired']['A']['verification']['compressed_bytes'],groups['paired']['B']['verification']['compressed_bytes'],
    cost['conditional_preflight']['with_extra_reads_request_upper'],cost['conditional_preflight']['with_extra_reads_attempt_upper'],
    cost['conditional_preflight']['preflight_clock_upper_success_under_assumptions'],cost['final_peak']]:
    assert f'{num:,}' in raw,num
result=dict(schema='g2-v1360-conditional-results-and-source-counterexample/1',anchor=ledger,previous=previous,
    refs=refs,checkers=checks,paper=paper,links=len(links),verifier=current(Path(__file__)),
    scope='Offline source, serialized widths, partial physical custody, measured library checks and timing counterexample. Formal qualifications still pending.',
    formal_dispatch_allowed=False,formal_native_starts=0,formal_native_remaining=1,goal_complete=False)
dest=HERE/'evidence_index.json'
create(dest,encode(result))
print(current(dest),paper,len(links),len(checks))
