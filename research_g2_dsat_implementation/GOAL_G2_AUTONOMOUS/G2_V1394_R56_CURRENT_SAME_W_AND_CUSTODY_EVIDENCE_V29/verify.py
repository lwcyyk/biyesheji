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
ledger=checked(ROOT/"G2_V1385_PARTIAL_LEDGER_V1.json","28f11ffda2d478d3b7666379f623cf28aac5fc417c31be1ad66c6973b3ffcf03")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1385'
assert prior['acceptance']['sha256']=='2b086e42d59fea9c5083cf86068cac05fc65601e85709bdba6ab698c00588cce'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

import re
def make(p):return ref(p,p.read_bytes())
pairs=[["G2_V1386_R56_DEFLATE_PROVIDER_COMPARISON_V1/actual/outside.actual.json","c1de83db32c66756c16fdb1eba99562c378758bbe01514e927ab209fcab1c249"],["G2_V1387_R56_ENCODER_INDEPENDENT_READBACK_V1/independent.json","aeaab1fd97c81aaf8039dbde9b2d890f5053d29ced3684fc75383be5e0d5c74d"],["G2_V1388_R56_BOUNDED_CONTROL_ENVELOPES_V1/verified.json","5c3039e1720927f5976377bf55436bd6718bde8ac9ca83b2797503d5dfcef88a"],["G2_V1389_R56_BOUND_CONTROL_AND_PROVIDER_TREE_V1/observations/outside.actual.json","4e38ff361b756a0c3467590ca9098c0435e286bc8ca5c8c89430614be23a3f59"],["G2_V1390_R56_SAME_W_PROVIDERS_AND_ORIGINALS_V1/independent.json","a342931a0a1ac3120a5093e7c88bcdf4168410b0334133874c4f4073723f603e"],["G2_V1391_R56_CURRENT_ROOT_OUTPUT_ORACLE_V1/actual/outside.actual.json","081a3f8a4e93baecc6d2ebfd295f29619e9c152edba9cc4ea938335eea05dd72"],["G2_V1392_R56_VARIANT_FIDELITY_AND_FIRST_ERRORS_V1/independent.json","7f55648bebff8174b28dd517e0c93ddecec7fa3737844d408094d3538e19481f"],["G2_V1393_R56_ORIGINAL_WINDOW_CONTROL_ACCOUNT_V1/account.json","12a1e3798035096969db36559bd762594b97175f0bef3683b01e14095d5d1b75"]]
refs={'V'+str(n):checked(ROOT/file,h)for n,(file,h) in enumerate(pairs,1386)}
prepare,compare,bounds,run,new,observe,recheck,cost=[doc(row) for row in refs.values()]
for t in [prepare,compare,bounds,run,new,observe,recheck,cost]:
    assert t['anchor']==ledger and not t['formal_dispatch_allowed'] and t['formal_native_starts']==0 and t['formal_native_remaining']==1
    assert t['protected_writes']==0 and t.get('formal_R56_starts',0)==0
assert all(x['ordinary_remaining']==x['automatic_retries']==0 for x in (prepare,compare,run,new,observe,recheck))
assert compare['offline']==refs['V1386'] and new['source']==refs['V1389'] and recheck['subject']==refs['V1390']
assert recheck['source']==refs['V1391'] and cost['active']==refs['V1390'] and cost['artifacts']==refs['V1392']
assert new['prepared']==refs['V1387'] and doc(new['intake'])['verified_control']==refs['V1388']
for t in [*compare['raw_inventory'],*new['inventory'],*recheck['inventory']]:read(t)
for src in [prepare['originals'],new['sources'],recheck['held_records']]:
    for item in doc(src):
        path=Path(item['path'])
        assert path.resolve()==path and path.stat().st_nlink==item['links']
        raw=path.read_bytes()
        assert digest(raw)==item['sha256'] and len(raw)==item['bytes']
assert compare['held']==compare['released']==122 and new['held']==new['released']==145 and recheck['held']==recheck['released']==198
assert compare['projection']['reduction']==100738 and new['original_channel_requests']==2227303
assert bounds['refusals']==70 and new['counts']['variants']==20 and new['matched_logical_events']==1121
assert new['counts']['templates']==14 and new['counts']['faults']==37 and new['counts']['callbacks']==66
assert new['counts']['trace']==6696 and new['counts']['prior_trace']==6618
assert all(v['exit']==0 and v['streams']['stdout']['eof'] and v['streams']['stderr']['eof'] for v in new['owner_processes'].values())
assert new['final_job']['members']==[] and new['terminal_matches']==70 and new['initial_matches']==68
assert recheck['files']==76 and recheck['exit']==0 and len(recheck['negative_controls'])==4
assert cost['actual_components']['all_selected']==32714767 and cost['roles_io']['including_ROOT']==10290
assert cost['production_sensitivity']['if_catalogue_only']['margin']==-691784 and not cost['formal_credit']
assert doc(new['past_unknown'])['state']=='UNKNOWN_NO_RETRY'
assert not doc(new['intake'])['execution_authorized'] and new['formal_approved_resources']==a['formal_approved_resources']

first=doc(prepare['intent'])
setup=doc(new['intake'])
third=doc(run['intent'])
checkers=dict(V1386=first['program'],V1387=compare['program'],V1388=bounds['verifier'],data_library=bounds['transport'],
    V1389=third['owner'],subject=third['script'],freeze=setup['builder'],data_checker=setup['checker'],V1390=new['program'],
    V1391=recheck['caller'],prepare=recheck['setup'],probe=recheck['component'],V1392=recheck['verifier'],V1393=cost['program'])
previous=a['thesis_V1384_current_R56']['paper']
refs.update(worker=run['reports']['W.actual.json'],journal=new['witness'])
for z in [*refs.values(),*checkers.values(),previous]:read(z)
paper=make(HERE/'G2_R56_CURRENT_SAME_W_V29.md')
text=read(paper).decode()
targets=[(HERE/x).resolve() for x in re.findall(r'\]\(([^)]+)\)',text)]
assert len(targets)==len(set(targets))==11 and set(targets)=={Path(z['path']) for z in [*refs.values(),previous]}
def row(name,fields):
    value='| '+name+' | '+' | '.join(v if type(v)is str else f'{v:,}'.replace('-',chr(8722)) for v in fields)+' |'
    assert value in text,value
for label,obj in new['owner_processes'].items():
    row(label,[str(obj['original']['pid']),obj['exit'],obj['terminal'],obj['used']['io'],obj['used']['win32'],obj['reads']['read_bytes']])
for k,y in compare['evidence'].items():
    row(k,[y['current']['files'],y['baseline']['bytes'],y['compressed']['bytes'],y['calls'],y['body_saving']])
piece=cost['actual_components'];totals=cost['production_sensitivity']
for label,amount in [('当次普通窗口已列项',piece['all_selected']),
    ('再按脚本一次读取、单独 SDK 样本及两份汇总代入',piece['all_selected']+sum(piece['script_and_artifact_sensitivity'].values())),
    ('只在 V1383 旧组合中换用新数据流',compare['projection']['projected_total']),
    ('在独立来源模型中允许所有分组验证位置替换',totals['if_all_positions']['selected']),
    ('在同一来源模型中只替换已接入清单的位置',totals['if_catalogue_only']['selected'])]:
    row(label,[amount,33554432-amount])
for num in [piece['holder'],piece['telemetry'],piece['ordinary_subject']+piece['extra_helpers']+piece['final_readback'],
    new['final_job']['peak_job'],new['final_job']['peak_process'],new['counts']['trace'],new['counts']['prior_trace'],
    new['original_channel_requests'],run['ready']['bytes'],recheck['calls'],recheck['requests'],bounds['ready_reduction'],
    compare['projection']['old_requests'],compare['projection']['shortage_after_prior_fallback'],
    cost['roles_io']['inner_H_L_W'],cost['roles_io']['inner_native_L_W'],sum(v['excluded_fixed']for v in cost['sites'].values())]:
    assert f'{num:,}' in text,num
record=dict(schema='g2-v1394-data-and-current-same-W/1',anchor=ledger,previous=previous,refs=refs,checkers=checkers,paper=paper,links=len(targets),
    verifier=make(Path(__file__)),formal_dispatch_allowed=False,formal_native_starts=0,formal_native_remaining=1,goal_complete=False,
    scope='Ordinary current integrated R56 data window, same W and 76 new outputs. Independent ROOT file subset only. All formal entries closed.')
out=HERE/'evidence_index.json'
create(out,encode(record))
print(make(out),paper,len(targets),len(checkers))
