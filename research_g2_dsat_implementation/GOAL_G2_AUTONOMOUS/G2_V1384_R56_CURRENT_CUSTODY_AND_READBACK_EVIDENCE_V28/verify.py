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
ledger=checked(ROOT/"G2_V1370_PARTIAL_LEDGER_V1.json","2dad73affe8c5fa83fc46018ba8806b03422e00580ab462f71407bafa1032e25")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1370'
assert prior['acceptance']['sha256']=='8793ea7bfb4e70d4536b245025ae4105904ec542a1ef0cc1d5fbd0e56decc802'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

import re
def make(p):return ref(p,p.read_bytes())
objects=[["G2_V1371_R56_FOUR_READERS_CURRENT_GROUPS_V1/actual/outside.actual.json","5ff5837098a015b07aff8a30fccec5c6e2c645482148c265cabb0a92ee8a31cc"],["G2_V1372_R56_CURRENT_FOUR_ORIGINALS_AUDIT_V1/independent.json","91a9a4489e7a301a2a5ac8c34a41b208d4eaaed1b23051fe119f0f661854b478"],["G2_V1373_R56_SINGLE_VERIFIED_ARCHIVE_READBACK_V1/archive_window.py","f3d61cd3933e5fc8ebeaf39458d1383582ff17a6c901f67d8bfb0e4c18efd789"],["G2_V1374_R56_ARCHIVE_DRIVER_IMPORT_CORRECTION_V1/actual/outside.actual.json","15de04981f7cb07c6818bf88a3f55670ec03474f489796352cb911c7d614ba2b"],["G2_V1375_R56_ARCHIVE_AND_CONSUMER_BUDGET_V1/independent.json","d02447f9cebe27b5fc0c76ee188c4c378e6cea76b2ab11c423141514a06dc1ee"],["G2_V1376_R56_ARCHIVE_AND_W_INTEGRATED_WINDOW_V1/observations/outside.actual.json","966557ed6bcb2b57aa914bcb3dbb58e008e6b24c77f50654e614672a6414ff52"],["G2_V1377_R56_INTEGRATED_T01_ORIGIN_REFUSAL_AUDIT_V1/independent.json","355ba7a1edb39a4a66378cac9ed34cbc5567826f65ca6ff9d31573a7d566d395"],["G2_V1378_R56_CURRENT_DRIVER_IMPORTS_ONLY_V1/actual/outside.actual.json","8606f2738a4193148887337cee73ea36bdef87d954b72f86cbdc6f9d87d39b49"],["G2_V1379_R56_DRIVER_ORIGIN_AND_REVISED_PRICING_V1/independent.json","c1edcdf317f796a75f5f2e3563b22cea6656cbf646b5095ff22cad9d7344d12d"],["G2_V1380_R56_FROZEN_PROVIDER_LIVE_WINDOW_V1/actual/outside.actual.json","df44bac365c7935b523ddbaa013e14b8595515b6e73b237fb87a33d392e32928"],["G2_V1381_R56_LIVE_INTERPRETER_AND_CODE_JOIN_V1/independent.json","d97ae5b85fb348017ba2ea6a537a4289994093e6a6186993c31e7ae8b93a78f4"],["G2_V1382_R56_ORIGINAL_VARIANT_SDK_READBACK_V1/actual/outside.actual.json","194bea3696e223e73715a1b5e3589ab39f8218e27a4a12768335b2d40c92e7b9"],["G2_V1383_R56_VARIANT_READ_ACCOUNT_AND_WITNESS_V1/independent.json","190160879625bb76a3f61b566a0e10a21be281c1855cdc29d74c30fd5284be2c"]]
refs={'V'+str(k):checked(ROOT/n,h) for k,(n,h)in enumerate(objects,1371)}
obs,paired,_,control,checked_archive,nested,root_audit,lookup,adjusted,provider,images,readback,pricing=[doc(rec) if n!='V1373' else None for n,rec in refs.items()]
assert paired['source']==refs['V1371'] and checked_archive['component']==refs['V1373'] and checked_archive['actual']==refs['V1374']
assert checked_archive['source']==refs['V1372'] and root_audit['actual']==refs['V1376']
assert doc(root_audit['frozen'])['holder_qualification']==refs['V1375']
assert adjusted['previous_failure']==refs['V1377'] and adjusted['actual']==refs['V1378']
assert images['previous']==refs['V1379'] and images['actual']==refs['V1380']
assert pricing['previous']==refs['V1381'] and pricing['source']==refs['V1382']
for v in [obs,paired,control,checked_archive,nested,root_audit,lookup,adjusted,provider,images,readback,pricing]:
    assert v['anchor']==ledger and v['ordinary_remaining']==v['automatic_retries']==0
    assert v['formal_native_starts']==v['protected_writes']==0 and v['formal_native_remaining']==1 and not v['formal_dispatch_allowed']
for hold,proof,count in [(obs,paired,123),(nested,root_audit,141),(lookup,adjusted,126),(provider,images,122),(readback,pricing,207)]:
    assert hold['held']==hold['released']==proof['held']==proof['released']==count
for proof in (paired,checked_archive,adjusted,images,pricing):
    for item in proof['inventory']:read(item)
for item in root_audit['raw_inventory']:read(item)
for reference in (paired['originals'],root_audit['all_held'],adjusted['held_records'],images['held_originals'],pricing['held_originals']):
    for item in doc(reference):
        path=Path(item['path'])
        assert path.resolve()==path
        raw=path.read_bytes()
        assert len(raw)==item['bytes'] and digest(raw)==item['sha256'] and item['links']==path.stat().st_nlink
assert len(root_audit['raw_inventory'])==61 and all(t['exit']==2 for t in root_audit['observed'].values())
assert root_audit['journal']['bytes']==0 and root_audit['state']=='UNKNOWN_NO_RETRY' and len(root_audit['W_artifacts'])==8
assert root_audit['recorded_modules']==[120,121,132] and root_audit['final_job']['members']==[]
assert sum(t['bytes'] for t in root_audit['W_artifacts'])==5678 and root_audit['counts']['milestones']==106
assert len(checked_archive['first_faults'])==7 and checked_archive['new_owner_model']['removed']==474649
assert all(v['exit']==0 and all(v['eof'].values()) for v in paired['observations'].values())
assert not doc(adjusted['candidate'])['execution_authorized'] and adjusted['counts']==dict(ROOT=92,H=96,L=105,W=105)
assert all(x['exit']==0 and all(x['eof'].values())for x in (adjusted,images,pricing))
assert [images['metadata'][k]['opens']for k in ('struct','base64','importlib.machinery')]==[1,1,0]
assert all(len(v)==17 for v in images['phases'].values())
assert pricing['terms']['gap_after_two_summaries']==71828 and pricing['terms']['plus_earlier_fallback_gap']==240788

previous=a['thesis_V1369_pipe_and_sync']['paper']
refs.update(command_error=checked_archive['exit_before_creation'],tables=root_audit['study'],new_catalogue=adjusted['candidate'])
first=doc(root_audit['intent'])
checks=dict(V1371=paired['owner'],V1371_reader=paired['reader'],V1371_checker=paired['checker'],V1371_freeze=doc(paired['inputs'])['verifier'],
    V1372=paired['verifier'],V1373=doc(refs['command_error'])['previous'],V1374=doc(control['intent'])['caller'],V1375=checked_archive['verifier'],
    V1376=first['owner'],V1376_data=first['script'],V1376_builder=doc(first['inputs'])['builder'],V1377=root_audit['verifier'],
    V1378=adjusted['owner'],V1378_imports=adjusted['control'],V1379=adjusted['verifier'],
    V1380=images['caller'],V1380_probe=images['component'],V1381=images['verifier'],
    V1382=pricing['caller'],V1382_sdk=pricing['component'],V1383=pricing['verifier'])
for row in [previous,*refs.values(),*checks.values()]:read(row)
paper=make(HERE/'G2_R56_CUSTODY_AND_READBACK_V28.md')
text=read(paper).decode()
links=[(HERE/p).resolve() for p in re.findall(r'\]\(([^)]+)\)',text)]
assert len(links)==len(set(links))==17 and set(links)=={Path(r['path'])for r in [previous,*refs.values()]}
def confirm(label,values):
    s='| '+label+' | '+' | '.join(str(v) if isinstance(v,str)else f'{v:,}'.replace('-',chr(8722)) for v in values)+' |'
    assert s in text,s
for k,fields in paired['sites'].items():confirm(k,[fields[q]for q in ('source_items','logical_hashed','body_requests','metadata')])
for k,x in root_audit['observed'].items():confirm(k,[str(x['original']['pid']),x['exit'],x['initial']['closed'],x['role_uses']['win32']])
for k,label in [('V1311','V1311 的完整普通变体'),('V1376','V1376 的 T01 失败现场')]:
    confirm(label,[pricing['measurements'][k][n]for n in ('directories','files','calls','requests')])
terms=pricing['terms']
running=terms['previous_selected']
for k,x in [('V1379 已列项目',0),('再计变体原件',terms['variant_SDK_on_proposed_names']),
        ('再计控制流见证',pricing['summaries']['CONTROL_FLOW_WITNESS.json']['total']),
        ('再计本地结果',pricing['summaries']['LOCAL_RESULTS.json']['total'])]:
    running+=x
    confirm(k,[running,33554432-running])
assert running==terms['conditional_total']
for n in [paired['reader_totals']['source_items'],paired['reader_totals']['logical_hashed'],paired['reader_totals']['body_requests'],
        paired['reader_totals']['metadata'],checked_archive['new_owner_model']['previous_two_passes'],checked_archive['new_owner_model']['removed'],
        checked_archive['calls']['W_gap']+1024,terms['earlier_path_fallback'],terms['plus_earlier_fallback_gap']]:
    assert f'{n:,}'in text,n
record=dict(schema='g2-v1384-data-and-catalogue-first-failure/1',anchor=ledger,previous=previous,refs=refs,checkers=checks,paper=paper,links=len(links),
    verifier=make(Path(__file__)),formal_dispatch_allowed=False,formal_native_starts=0,formal_native_remaining=1,goal_complete=False,
    scope='Verified measured reader windows, first unlisted source refusal, isolated import evidence, and conditional pricing. No formal role or authorization.')
out=HERE/'evidence_index.json'
create(out,encode(record))
print(make(out),len(links),len(checks),paper)
