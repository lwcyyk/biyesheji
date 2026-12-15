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
ledger=checked(ROOT/"G2_V1395_PARTIAL_LEDGER_V1.json","98cad8de01622469facb31927fb02b782dc9ec4ccaa95f7588e73a61934b8128")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1395'
assert prior['acceptance']['sha256']=='407c9b3cbbcbdb925d3f5dcb28697a1b6687ee1697c7d30a80beace214e47c3d'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

import re
def make(p):return ref(p,p.read_bytes())
pairs=[["G2_V1396_R56_BOUND_FIXED_DIGEST_VIEW_V1/component.json","af222b1dc1a8708a104251e49f8b8155bbd88cd14a32907546d6308f08ae49d0"],["G2_V1397_R56_FIXED_SITES_FAILURE_CONTROLS_V1/negative.json","5bdffd9782eb932206813f9d86ff0732cdab34af6a766b25f78a1d6300fc5fc1"],["G2_V1398_R56_THREE_FIXED_READERS_WINDOW_V1/actual/outside.actual.json","bb7159d82ca3b200e506c5cd98ee7f96478e82abf0bea3aaeee520e8adebc300"],["G2_V1399_R56_FIXED_SOURCE_LIVE_RECONCILIATION_V1/independent.json","b109a1de997d252838387b954e301d4cf99f10441a6f86661f0b1fe0ee9b928b"],["G2_V1400_R56_ROOT_RETAINED_SOURCE_COMPARISON_V1/actual/outside.actual.json","036c2f39bffad3b20eca2c3111a8a4586ec28ff63560abe4503034db2b2a6500"],["G2_V1401_R56_ROOT_SOURCE_ACCOUNT_AND_NEGATIVE_COPIES_V1/independent.json","cd79634fac480ca875e606e880b07f523cdbf77ece0ab4bd0d65e6d2b622d2da"]]
refs={'V'+str(n):checked(ROOT/file,h) for n,(file,h) in enumerate(pairs,1396)}
mod,negative,run,proof,sample,root=[doc(rec)for rec in refs.values()]
assert all(x['anchor']==ledger and not x['formal_dispatch_allowed'] and x['formal_native_starts']==0 and x['formal_native_remaining']==1
          and not x['protected_writes'] and not x['role_starts'] and not x['formal_R56_starts']for x in (mod,negative,run,proof,sample,root))
assert all(x['formal_credit']==0 for x in (mod,negative,proof,sample,root))
assert set(run['terminals'])=={'H','L','W'}
for term in run['terminals'].values():
    prefix,receipt=read(doc(term)['stdout']).splitlines()
    assert json.loads(receipt)['evidence']['formal_credit']==0
assert proof['actual']==refs['V1398'] and proof['component']==refs['V1396'] and proof['errors']==refs['V1397']
assert negative['source']==refs['V1396'] and negative['rejections']==60
assert root['subject']==refs['V1400'] and root['earlier']==refs['V1399'] and len(root['static_variations'])==7
assert run['held']==run['released']==proof['held']==proof['released']==129
assert sample['held']==sample['closed']==root['held']==root['closed']==124
for r in (*proof['inventory'],*root['inventory']):read(r)
for src in (proof['inputs'],root['underlying']):
    for t in doc(src):
        p=Path(t['path'])
        assert p.resolve()==p and p.stat().st_nlink==t['links']
        x=p.read_bytes()
        assert len(x)==t['bytes'] and digest(x)==t['sha256']
assert len(proof['inventory'])==17 and len(root['inventory'])==9
assert all(not x['ordinary_remaining']and not x['automatic_retries']for x in (run,proof,sample,root))
for k,q in proof['roles'].items():
    assert q['exit']==0 and all(q['eof'].values())and q['group_requests']==461899
    assert q['observed']==mod['sites'] and q['at_group']['read_bytes']==0 and q['baseline']['read_bytes']==365773
assert root['exit']==0 and all(root['eof'].values()) and root['costs']['terminal_pending']==0
assert proof['projection']['gross_body_difference']==1097319 and root['projected']['room_with_those_terms']==89193
assert root['projected']['if_full_independent_ROOT_also_required']-33554432==1042872
assert root['costs']['combined_data_requests']==1902846 and root['costs']['combined_data_calls']==2464

reports=doc(run['intent'])
refs['setup_correction']=proof['correction']
checks={'V1396':mod['program'],'fixed_observer':mod['source'],'V1397':negative['checker'],'V1398':proof['caller'],
  'V1398_reader':proof['reader'],'V1398_preparation':proof['preparation'],'V1398_check':doc(proof['correction'])['checker'],
  'V1399':proof['checker'],'V1400':root['caller'],'V1400_reader':root['component'],'V1400_preparation':root['prep'],
  'V1401':root['verifier']}
previous=a['thesis_V1394_current_W']['paper']
paper=make(HERE/'G2_R56_FIXED_SOURCE_V30.md')
text=read(paper).decode()
for q in (*checks.values(),*refs.values(),previous):read(q)
links=[(HERE/name).resolve()for name in re.findall(r'\]\(([^)]+)\)',text)]
assert len(links)==len(set(links))==8 and set(links)=={Path(t['path'])for t in (previous,*refs.values())}
def row(label,values):
    line='| '+label+' | '+' | '.join(x if type(x)is str else f'{x:,}'.replace('-',chr(8722)) for x in values)+' |'
    assert line in text,line
for item in mod['sites']:row(Path(item['path']).name,[item['bytes'],item['bytes']+1])
for k,v in proof['roles'].items():row(k,[str(v['original']['pid']),v['baseline']['read_bytes'],v['at_group']['read_bytes'],v['baseline']['calls'],v['at_group']['calls']])
old=proof['projection'];new=root['projected']
for name,amount in [('V1393 只覆盖清单的原模型',old['previous_if_catalogue_only']),('再由 H、L、W 复用固定核验',old['projected_replacement']),
     ('再计程序、控制文件与三份描述',old['if_add_controls']),('再计前序路径回退及 ROOT 额外末次核对',new['if_prior_controls_fallback_and_extra_check'])]:
    row(name,[amount,33554432-amount])
for x in [root['costs'][k]for k in ('group','full_direct','extra_terminal','selected_saving','additional_check_included','combined_data_requests')]+[old['gross_body_difference'],new['if_full_independent_ROOT_also_required'],new['if_full_independent_ROOT_also_required']-33554432]:
    assert f'{x:,}'in text,x
record=dict(schema='g2-v1402-fixed-and-root-custody/1',anchor=ledger,refs=refs,checkers=checks,previous=previous,
     verifier=make(Path(__file__)),paper=paper,links=len(links),scope='Paired data checks on current sources and original SDK. No production code replaced, no privileged authorization and zero formal credit.',
     formal_native_starts=0,formal_native_remaining=1,formal_dispatch_allowed=False,goal_complete=False)
dest=HERE/'evidence_index.json';create(dest,encode(record))
print(make(dest),paper,len(links),len(checks))
