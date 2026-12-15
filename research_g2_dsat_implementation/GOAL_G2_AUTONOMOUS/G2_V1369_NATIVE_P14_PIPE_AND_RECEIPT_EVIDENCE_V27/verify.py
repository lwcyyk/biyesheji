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
ledger=checked(ROOT/"G2_V1361_PARTIAL_LEDGER_V1.json","7e307271f5a480f9d87e78d13a773e8a6bed699b2bac2f37950583d05d95679b")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1361'
assert prior['acceptance']['sha256']=='ffdb53bf8b4365c02fd73da677d0837ecbba26bf14bf5229bc71e684bcab43a1'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

import re
def mk(path):return ref(path,path.read_bytes())
files=[["G2_V1362_NATIVE_CROSS_OWNER_R6_BOUND_V1/distinct.json","3a744f4d8cc8544d91f7da66d69de2844fe8d064bb3fa98a501bdedf373a4a6b"],["G2_V1363_P14_ALL_FILES_AND_WIRE_ACCOUNT_V1/normal.json","8738add6bcc99c70f4883af26e5575ed297eb6f8fda2166b93725976ec12e49d"],["G2_V1364_P14_CAUSAL_PREFIX_WIDTH_AND_FRAGMENT_BOUNDS_V1/causal.json","9e6c1c45e1d60e2eb41e2f40ee78d2d2aedd47cf58efe0913486728522e48621"],["G2_V1365_P14_PHYSICAL_PIPE_FRAGMENT_CONTROL_V1/actual/outside.actual.json","7514673052883b1c251096209ecf47ffa69c428ae378ec859fdc1f5804ed645a"],["G2_V1366_NATIVE_PIPE_ORIGINALS_AND_ALLOCATION_READBACK_V1/independent.json","8c4e020fda9d8fad6ecfeddc1daf30e586c4d4bdf56faf4c256b0446b84f6706"],["G2_V1367_P14_REAL_READER_RECEIPT_FAILURE_DATA_V1/actual/outside.actual.json","10d19a8d99909631470d614dc60df4e74710bdaff95bae8b22c0f3eb8edb5e30"],["G2_V1368_P14_SYNC_FAILURE_ORIGINAL_READBACK_V1/independent.json","46ef8ae1bd9b5c5f5db7f3c4023fa873bae1a492d213beaeb6be9f45369f2e71"]]
refs={'V'+str(i):checked(ROOT/path,sha) for i,(path,sha)in enumerate(files,1362)}
debit,shape,causal,pipe,seen,fail,proof=[doc(q)for q in refs.values()]
assert all(z['anchor']==ledger and z['formal_native_starts']==0 and z['formal_native_remaining']==1 and
      not z['formal_dispatch_allowed'] and not z['role_starts'] and not z['protected_writes']for z in (debit,shape,causal,pipe,seen,fail,proof))
assert shape['lower']==refs['V1362'] and causal['source']==refs['V1363'] and seen['causal']==refs['V1364']
assert seen['source']==refs['V1365'] and proof['source']==refs['V1367'] and proof['prior']==refs['V1366']
assert all(not item['ordinary_remaining'] for item in [pipe,seen,fail,proof])
assert all(z['actual_formal_overrun']=='UNKNOWN' for z in (debit,shape,causal,seen,proof))
assert all(z['formal_approved_resources']==a['formal_approved_resources'] for z in (debit,shape,causal,seen,proof))
for row in (debit['binder'],debit['manager'],debit['source'],debit['supervisor'],debit['installed'],shape['policy'],causal['earlier_manager']):read(row)
for z in [*seen['inventory'],*proof['inventory'],*doc(seen['holder']),*doc(proof['inputs'])]:read(z)
assert pipe['held']==pipe['released']==seen['released']==19 and fail['held']==fail['released']==proof['released']==22
assert len(seen['inventory'])==30 and len(proof['inventory'])==11
assert pipe['state']=='ORDINARY_WINDOWS_PIPE_DATA_CAPTURED' and seen['exit']==0 and all(seen['terminal_eof'].values())
assert fail['state']=='ORDINARY_TWO_EXPECTED_RECEIPT_SYNC_FAILURES_ARCHIVED'
assert all(case['exit']==1 and all(case['eof'].values()) and case['receipt_protocol']=='UNKNOWN' for case in proof['cases'].values())
assert debit['selected']['conditional_gap']==48490 and debit['selected']['child_writes']==50742
assert len(shape['files'])==8 and len(shape['wire_sizes'])==14 and len(shape['one_short'])==7
assert len(doc(causal['levels']))==108 and len(doc(causal['replayed']))==55
assert causal['reduction']==75609 and causal['triples']==35088
assert seen['normal']==dict(reads=37,writes=14,returned=105669,requests=117981,frames=14)
assert seen['failure']=='INCOMPLETE_PIPE_FRAME' and seen['fragment_request_delta']==989
assert proof['cases']['corner']['reservation_example']['difference_vs_draft_S']==51251

L=doc(pipe['intent']);F=doc(fail['intent'])
checks={'V1362':debit['verifier'],'V1363':shape['verifier'],'V1364':causal['program'],
    'V1365':L['owner'],'V1365_freeze':doc(L['plan'])['preparation'],'V1365_child':doc(L['plan'])['script'],'V1366':seen['verifier'],
    'V1367':F['owner'],'V1367_preparation':doc(F['plan'])['preparation'],'V1367_child':doc(F['plan'])['script'],'V1368':proof['program']}
refs.update(levels=causal['levels'],formatter_checks=causal['replayed'],truncated=seen['lanes']['W_boot_cut']['original'],
     measured_error=proof['cases']['captured']['stderr'],wide_error=proof['cases']['corner']['stderr'])
previous=a['thesis_V1360_current_admission']['paper']
paper=mk(HERE/'G2_P14_PIPE_AND_RECEIPT_V27.md')
text=read(paper).decode()
links=[(HERE/t).resolve() for t in re.findall(r'\]\(([^)]+)\)',text)]
for z in [*checks.values(),*refs.values(),previous]:read(z)
assert len(links)==len(set(links))==13 and set(links)=={Path(v['path'])for v in (previous,*refs.values())}
def checkrow(key,values):
    formatted='| '+key+' | '+' | '.join(f'{v:,}'.replace('-',chr(8722)) for v in values)+' |'
    assert formatted in text,formatted
for key,num in causal['without_extra_positive_reads']['files'].items():
    checkrow(key,[num,causal['causal_upper']['files'][key]])
for k,case in [('六个方向及三条空错误流',seen['normal']),('额外分段输入',seen['lanes']['W_boot_split']),('截断输入',seen['lanes']['W_boot_cut'])]:
    checkrow(k,[case[n]for n in ('reads','writes','requests','returned','frames')])
for label,case in zip(('实测管道内容','合成较宽输入'),(proof['cases']['captured'],proof['cases']['corner'])):
    checkrow(label,[case[n] for n in ('received','control_sent','diagnostic_content','stderr_size')]+[-case['outer_stderr_gap']])
    assert 4*case['received']+2*case['control_sent']+3396==case['stderr_size']
point=seen['selected_level']
for n in [debit['selected']['ceiling'],debit['selected']['combined_if_additive'],debit['selected']['if_only_four_files_and_S_and_manager'],
        debit['selected']['conditional_gap'],debit['selected']['installed_manager_with_ack']-1,causal['without_extra_positive_reads']['subtotal'],
        causal['original']['subtotal'],causal['causal_upper']['subtotal'],causal['causal_upper']['gap'],causal['reduction'],causal['triples'],
        point['largest_total'],point['bound'],point['bound']-point['largest_total'],-point['room'],seen['partial_captured_bytes'],
        proof['keeper_slot'],proof['cases']['corner']['reservation_example']['supervisor_and_readback_with_lane']]:
    assert f'{n:,}' in text,n
record=dict(schema='g2-v1369-p14-partial-observations/1',anchor=ledger,previous=previous,refs=refs,checkers=checks,
    paper=paper,links=len(links),verifier=mk(Path(__file__)),formal_native_starts=0,formal_native_remaining=1,formal_dispatch_allowed=False,
    scope='Component and numeric bounds. Standard streams came from independent local data-only fixtures. No formal dispatch, P14 operational qualification or live Keeper is inferred.',goal_complete=False)
out=HERE/'evidence_index.json'
create(out,encode(record))
print(mk(out),paper,len(links))
