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
ledger=checked(ROOT/"G2_V1225_PARTIAL_LEDGER_V1.json","6e5027e8392495b62facc5d86a3cf1eb2ed981a56c75f2b03ccd94df931067c0")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1225'
assert prior['acceptance']['sha256']=='57321a81d255b385e0a049345698a441881ef6de46678a6ce686cad4fe457cba'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

import re
if not __debug__:raise RuntimeError()
paper=checked(HERE/'G2_R56_GROUPED_SOURCE_EVIDENCE_V11.md','c3f9dcfeabb4f5c851abe20235a28af4541c3c07c3b4708ab106c03478ac630d')
body=read(paper).decode()
links=[(HERE/p).resolve() for p in re.findall(r'\]\(([^)]+)\)',body)]
assert len(links)==len(set(links))==9 and all(p.is_file() and ROOT in p.parents for p in links)
refs={}
checks={}
def attach(tag,path,sha):
    row=checked(path,sha)
    refs[tag]=row
    return doc(row)
fail=attach('V1232',ROOT/'G2_V1232_R56_GROUPED_FIRST_FAILURE_REPLAY_V1'/'rejections.actual.json','5da1bafa872a09104526aa7e234053020a8287c5cb0e9d4ebe9627ba7c82cd09')
refs['V1231']=fail['inputs']
s=doc(refs['V1231'])
refs['V1230']=s['owner'];refs['V1229']=s['groups'];refs['V1228']=s['previous']
earlier=doc(refs['V1228'])
refs['V1227']=earlier['owner'];refs['V1226']=earlier['evidence']
for label,info in refs.items():
    assert doc(info)['anchor']==ledger
for name,fn,sha in [('V1228','verify.py','67bd162097e64b8cf59a204fece64979c981f5fd97662c8108589816b0c33596'),
    ('V1231','verify.py','396f34cbc2f97c5950971db364e109d793d71f76d5ec18c16cdde721900df97f'),
    ('V1232','offline.py','e9c90431750d75ac077d50156a8ddcf0c76d4a0a3637d965025a582378cda970')]:
    checks[name]=checked(Path(refs[name]['path']).with_name(fn),sha)
checks['V1226']=doc(refs['V1226'])['checker']
checks['V1229']=doc(refs['V1229'])['checker']
for x in checks.values():read(x)
for x in s['actual_files']:read(x)
for key in ('V1227','V1230'):
    o=doc(refs[key])
    assert o['remaining']==0 and len(o['reader_receipts'])==4
    intent=doc(o['intent'])
    for k in ('scope','owner','reader','inputs','holder'):read(intent[k])
    for x in o['reader_receipts'].values():
        result=doc(x)
        assert result['exit']==0 and not result['late'] and read(result['stderr'])==b''
        assert doc(result['stdout'])['pid']==doc(result['birth_record'])['birth']['pid']==result['terminal']['pid']
old=doc(a['thesis_V1224_R56_scoped_evidence']['index'])['paper']
read(old)
assert set(links)=={Path(x['path']) for k,x in refs.items() if k!='V1226'}|{Path(old['path']),Path(doc(refs['V1226'])['scope']['path']),Path(__file__).resolve()}
assert earlier['amounts']['paired_saving_with_identity']==4045168 and earlier['access_total']==sum(s['V1228_new_items_retained'].values())==2136693
assert s['original_close_returns']==118 and s['formal_credit']==0 and s['upper_bound'] is None
assert sum(fail['counts'].values())==fail['case_count']==184 and all(x['opened']==x['released'] for x in fail['tests'])
assert s['paired_difference']==6285951 and s['subtotal_saving_vs_old_body']==4915705
for k,v in s['ordinary_roles'].items():
    x=v['measurements']
    p=x['plain']['named_requests'];q=x['packed']['named_requests']
    assert f'| {k} | {p:,} | {q:,} | {p-q:,} |' in body
for x in s['scenarios'].values():
    for key,item in x['models'].items():
        if key=='keep_three_initial_SDK':continue
        low,high=item['signed_gap']
        assert f'{low:,} 至 {high:,}'.replace('-','−') in body
assert s['output_widths']['room_after_caps_and_current_all_files']==190698
assert max(x['peaks']['working_set_peak'] for x in s['ordinary_roles'].values())==20131840
index=dict(schema='g2-v1233-grouped-source-thesis/1',paper=paper,anchor=ledger,previous=old,refs=refs,
     checkers=checks,verifier=ref(Path(__file__),Path(__file__).read_bytes()),links_checked=len(links),
     formal_native_starts=0,formal_native_remaining=1,formal_dispatch_allowed=False,goal_complete=False)
target=HERE/'evidence_index.json'
data=encode(index)
if target.exists():assert target.read_bytes()==data
else:create(target,data)
print(json.dumps([ref(target,data),index['verifier'],len(links)]))
