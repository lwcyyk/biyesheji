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
ledger=checked(ROOT/"G2_V1403_PARTIAL_LEDGER_V1.json","a4591969a9b09ac526a9557462bc64fd9f7f7e516939e09a96342f4bd1974225")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1403'
assert prior['acceptance']['sha256']=='e6049477434b77b12c53e9e26a096d422c485563b71ebcd0f95cadd27658307c'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

import ast
def make(p):return ref(p,p.read_bytes())
def acc(term):
    x,=[v for k,v in a.items()if term in k];return x
def d(n):
    p,=[p for p in ROOT.glob(f'G2_V{n}_*')if p.is_dir()];return p
def at(n,name):return (d(n)/name).read_text('utf8')
def pick(t,k):return next(n for n in t.body if getattr(n,'name',None)==k)
def show(s,i,j):print('\n'.join(f'{n} {t[:180]}' for n,t in enumerate(s.splitlines(),1)if i<=n<=j))
def match(s,*terms):return [(n,t[:160]) for n,t in enumerate(s.splitlines(),1)if any(k in t for k in terms)]
prior_loop=acc('r47_V1358')
study=doc(prior_loop['current'])
price=doc(prior_loop['independent'])
sref=study['supervisor']
s=read(sref).decode('utf8')
source_tree=ast.parse(s)
driver_ref=study['driver']
drv=read(driver_ref).decode()
lock,roster,policy=map(doc,study['control'])
assert sref['sha256']==policy['supervisor_sha256']==roster['supervisor_sha256']
assert all(v['approved'] is False and v['execution_authorized'] is False for v in (policy,roster,lock))
assert not any(t['approved_maximum'] for t in policy['resources'])
assert study['formal_approved_resources']==a['formal_approved_resources']
assert not study['formal_dispatch_allowed']
numbers=doc(study['review'])['based_on_old_draft_except_these_two_fields']

mref=checked(d(1405)/'candidate.json','081ef9275c4ce59121d084ed3f6e1a169f6e130a04f0be0119438d8eeb35a312')
meta=doc(mref)
assert meta['anchor']==ledger and meta['reference']==sref
sep=read(meta['statement'])
t=read(meta['candidate']).decode()
tree=ast.parse(t)

m6=checked(d(1406)/'branches.json','2657c15d072cfbef76bb01e9e6ed920c61cf8dafac4204c4d65302e6aa872fe9')
r6=doc(m6)
assert r6['inputs']==mref and r6['cases']==32
oldrows={r['case']:r for r in r6['results']}

m7=checked(d(1407)/'boundary.json','7e53989fa760d22af452ef2ef7923049c38f7c2730d7f7da28085fbcccd71d30')
r7=doc(m7)
assert r7['prior']==m6 and r7['original']==sref and len(r7['cases'])==21
updated=r7['candidate']
u=read(updated).decode()

m9=checked(d(1409)/'verified.json','84b572ca03fe5a30737fc6e5ea9cdd819875d99105b9a288ab216c9472a9c19f')
r9=doc(m9)
for item in r9['inventory']:read(item)
assert r9['candidate']==m7 and r9['after_boundary_ticks']==109681

m10=checked(d(1410)/'envelope.json','0acdde3ba6709b150113a3e6cfbe6d99f0846d14c89de34fc1aa2e3106f87fff')
r10=doc(m10)
assert r10['fixture']==m9 and r10['candidate']==m7

m11=checked(d(1411)/'copies.json','100474e3a43e77730acb599e359d48f7d115601747d4c81cc736de0141900017')
r11=doc(m11)
m12=checked(d(1412)/'outside.actual.json','1cd33bf30cc9461332aef55f2d6902c12c03109fcb29b37fb76295f1db5e8648')
r12=doc(m12)
inside=doc(r12['receipt'])

m13=checked(d(1413)/'verified.json','ff6bb44178bedd78f485c480a156eeb6b43f5b643e1a9196cc0f202ffff3f565')
r13=doc(m13)
assert r13['candidate']==m7 and r13['inputs']==m11 and r13['actual']==m12
for p in r13['inventory']:read(p)

import re
previous=a['thesis_V1402_R56_digest_and_originals']['paper']
paper=checked(HERE/'G2_R47_WAIT_AND_T20_V31.md','42f0018d988795759533e9b77634d83a9a6901f5b542817341a99a276a70245f')
text=read(paper).decode()
refs=dict(V1358=prior_loop['current'],V1359=prior_loop['independent'],V1404=meta['statement'],V1405=mref,V1406=m6,V1407=m7,
          V1408=r9['outside'],V1409=m9,V1410=m10,V1411=m11,V1412=m12,V1413=m13)
checks=dict(creator=meta['creator'],wait_source=meta['candidate'],model=r6['program'],declaration=r7['statement'],
    adjusted=r7['program'],diff=r7['delta'],source=updated,guard=doc(doc(r9['outside'])['intent'])['source'],
    local=doc(doc(r9['outside'])['intent'])['experiment'],timing=r9['program'],price=r10['program'],
    stage=doc(r11['intent'])['program'],owner=doc(r12['intent'])['source'],readback=doc(r12['intent'])['experiment'],verify=r13['program'])
for p in [previous,*checks.values(),*refs.values()]:read(p)
expected=[previous,r7['delta'],prior_loop['current'],m6,meta['statement'],doc(r9['outside'])['receipt'],m9,
          r7['statement'],m7,m11,r12['receipt'],m13,m10]
links=re.findall(r'\]\((\.\./[^)]+)\)',text)
assert len(links)==len(expected)
for x,y in zip(links,expected):
    assert (HERE/x).resolve()==Path(y['path']) and (HERE/x).read_bytes()==read(y)
assert oldrows['baseline']['zero']==126 and oldrows['max_tail_fragmented']['raw']==[177,177]
assert r6['relative']['saved']==4998 and r6['cases']==32 and len(r7['cases'])==21
assert [min(q['cap']for q in r7['cases']if q['group']==name and q['result']==0)for name in ('quiet','long_raw','corrected_raw')]==[5614,7715,7895]
for x in [r9['first_request_100ns'],r9['observed_interval_ticks'],r9['after_boundary_ticks']]:
    assert f'{x/10000:.4f} 毫秒'in text
for pid in [v['pid']for v in r9['fixture_processes']]+[r13['terminal']['pid']]:assert str(pid)in text
assert r13['through_final_job']==282 and r13['original_closes']==9 and r13['held_through_exit']==18
assert r9['held_sources']==9 and r9['all_four_eof'] and r9['both_exits_zero']
for row in inside['steps'][2:]:
    assert ' | '+str(row['total'])+' |' in text
sizing=r10['limits_by_call_cap']['8704']
for name in ('T20','failure_or_cutoff_no_T20'):
    q=sizing['calls'][name]
    assert f" | {q['required_including_guard_without_raw']:,} | {q['selected_six_full_slot_cost']:,} | {q['raw_slot_capacity_if_nonnegative']} |" in text
for amount in (r13['file_bytes_requested'],r13['file_bytes_returned'],r10['source_scenario']['if_additive_runtime_bytes'],
    r10['source_scenario']['preflight_clocks'],*[sizing['witness'][k]for k in ('max_nonterminal','max_terminal','room','terminal_room')]):
    assert f'{amount:,}' in text
index=dict(schema='g2-r47-v1414-measurement/1',anchor=ledger,refs=refs,checkers=checks,previous=previous,
    paper=paper,verifier=make(Path(__file__)),links=len(links),scope='R1407 local process wait and nine copied T20 objects on an empty Job. Conditional joint sizing only.',
    formal_native_starts=0,formal_native_remaining=1,formal_dispatch_allowed=False,goal_complete=False)
create(HERE/'evidence_index.json',encode(index))
print(make(HERE/'evidence_index.json'),len(links),len(checks))
