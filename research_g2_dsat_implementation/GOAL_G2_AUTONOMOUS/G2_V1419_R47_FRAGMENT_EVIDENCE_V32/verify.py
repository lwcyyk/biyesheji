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
ledger=checked(ROOT/"G2_V1415_PARTIAL_LEDGER_V1.json","3afd4d8b72ee18bc9c27963caacd6dc9244ba13853ae8b2abb961b19b6c5614c")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1415'
assert prior['acceptance']['sha256']=='15cde9b3132ecb251e9471e28b39918598b8c8028075a93aa22af288e33faa09'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

import ast
def make(p):return ref(p,p.read_bytes())
def d(n):
    p,=[p for p in ROOT.glob(f'G2_V{n}_*')if p.is_dir()];return p
def at(n,name):return (d(n)/name).read_text('utf8')
def pick(t,k):return next(n for n in t.body if getattr(n,'name',None)==k)
def show(s,i,j):print('\n'.join(f'{n} {t[:180]}' for n,t in enumerate(s.splitlines(),1)if i<=n<=j))
def match(s,*terms):return [(n,t[:160]) for n,t in enumerate(s.splitlines(),1)if any(k in t for k in terms)]
idx=doc(a['thesis_V1414_R47_wait_and_headroom']['index'])
assert idx['links']==13
v=idx['refs']
r7=doc(v['V1407'])
r10=doc(v['V1410'])
r13=doc(v['V1413'])
assert r7['candidate']==idx['checkers']['source']
u=read(r7['candidate']).decode()
tree=ast.parse(u)
drv=read(r7['driver']).decode()
trial=r10['limits_by_call_cap']['8704']

m16=checked(d(1416)/'outside.actual.json','2602da4cb12743de01084185391bde1167443bba94a2a7eadcca087fb764b114')
o=doc(m16)
out=doc(o['receipt'])
cases=[doc(r)for r in out['cases']]

m17=checked(d(1417)/'reconstruction.json','175468a77ad83970428aed4bd7dda9bbcb4462594bb1e1cb3bbbc910c680ba57')
r17=doc(m17)
assert r17['actual']==m16 and r17['source']==r7['candidate']

m18=checked(d(1418)/'joint.review-only.json','dfc840f07ca27a2953816cf6f06f813f78869ff68f9bf7fc9012ab899ba58c81')
r18=doc(m18)
assert r18['subject']==m17 and r18['previous']==v['V1410'] and not r18['approved']

import re
paper=checked(HERE/'G2_R47_STREAM_FRAGMENTATION_V32.md','08d26184f799c7d1abf3148784e9d96c049256b67e073371951c82a5c5118dbd')
body=read(paper).decode()
previous=idx['paper']
refs=dict(V1407=v['V1407'],V1410=v['V1410'],V1416=m16,V1417=m17,V1418=m18)
i=doc(o['intent'])
checkers=dict(guard=i['source'],probe=i['experiment'],scope=i['scope'],candidate=r17['source'],unpack=r17['program'],
    earlier_width=r18['calculation_correction']['original'],updated_width=r18['program'])
for x in (*refs.values(),*checkers.values(),*r17['inventory']):read(x)
links=re.findall(r'\]\((\.\./[^)]+)\)',body)
dest=[previous,i['scope'],m16,m17,*out['cases'],m18]
assert len(links)==len(dest)==8
for url,target in zip(links,dest):
    assert (HERE/url).resolve()==Path(target['path']) and (HERE/url).read_bytes()==read(target)
for x in r17['rows']:
    assert f" | {x['frames']:,} | {x['fsync']:,} | {x['calls']:,} | {x['witness_bytes']:,} |" in body
assert r18['comparison_589824']==-49839 and r18['calculation_correction']['T20_boundary']==141
for amount in [r17['terminal']['pid'],r18['conditional_lower_on_paced_115'],r18['gap_against_8704'],
    *r17['difference'].values(),*[r18[k]for k in ('max_nonfinal','nonfinal_room','final_room','inner_slots',
    'remaining_if_old_outer_only')],*[r18['scenarios'][str(n)]['cut']['calls']for n in (50,51)]]:
    assert f'{amount:,}'in body or str(amount) in body
assert not r17['ordinary_remaining'] and not r18['execution_authorized'] and r18['formal_approved_resources']==a['formal_approved_resources']
record=dict(schema='g2-v1419-ordinary-fragmentation/1',anchor=ledger,refs=refs,checkers=checkers,previous=previous,verifier=make(Path(__file__)),paper=paper,links=len(links),
    scope='Measured same-payload ordinary pipe IO with a scheduled in-process writer. Conditional capacity estimates only. No role invocation or evidence credit.',
    formal_native_starts=0,formal_native_remaining=1,formal_dispatch_allowed=False,goal_complete=False)
create(HERE/'evidence_index.json',encode(record))
print(make(HERE/'evidence_index.json'),len(links))
