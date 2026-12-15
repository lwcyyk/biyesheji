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

scope=checked(HERE/'SCOPE.md','d1891a34f14e52a3c037d817966a38675dbbeb30b73b8326b419962ee23bc3cb')
ref0=doc(a['r47_V1200_R997_resource_decision_inputs']['review'])['refs']['normal_original']
orig=doc(a['r47_V1070_V1071_r997_same_clock_original_marker_closure']['raw_evidence']['V1071'])
assert ref0 in orig['sources'] and ref0['sha256']=='5edcb1ecfc3a46e11daf9477e64d3afbc736b3d433bbb8012f9643d8ab0e6792'
frames=[json.loads(x)for x in read(ref0).splitlines()]
for n,z in enumerate(frames,1):
    assert z['seq']==n and (n==1 or z['previous_sha256']==frames[n-2]['sha256'])
    assert z['sha256']==digest(json.dumps({k:v for k,v in z.items()if k!='sha256'},sort_keys=True,separators=(',',':'),ensure_ascii=True).encode())
prior_t20,=[x['value']for x in frames if x['stage']=='T20_PHASE_READBACK']
assert prior_t20['file_io_calls']==324 and len(prior_t20['files'])==8
source=Path(ref0['path']).parents[1]/'phase_files'/'run'
data={**prior_t20['files'],'STATE_WITNESS.json':dict(sha256=prior_t20['state_witness_sha256'],file_index=prior_t20['state_witness_file_index'])}
rows=[]
for name,facts in sorted(data.items()):
    path=source/name
    assert len(path.parts)==9 and len((HERE/'files'/name).parts)==7 and path.name==name
    assert str(path.stat().st_ino)==facts['file_index'] and path.stat().st_nlink==1
    rows.append(checked(path,facts['sha256']))
assert sum(x['bytes']for x in rows)+9==prior_t20['read_requested_bytes']
intent=HERE/'copies.intent.json'
create(intent,encode(dict(scope=scope,starting=ref0,originals=rows,program=make(Path(__file__)),anchor=ledger,proposal=m7)))
copies=[]
(HERE/'files').mkdir()
for item in rows:
    p=HERE/'files'/Path(item['path']).name
    create(p,read(item))
    assert p.stat().st_ino!=Path(item['path']).stat().st_ino
    copies.append(checked(p,item['sha256']))
package=dict(schema='g2-r47-t20-ordinary-data/1',intent=make(intent),anchor=ledger,scope=scope,candidate=m7,
    readback=prior_t20,copies=copies,bytes=sum(x['bytes']for x in copies),
    original_path_depth=9,copy_path_depth=7,formal_credit=0,formal_dispatch_allowed=False,role_starts=0)
create(HERE/'copies.json',encode(package))
print(make(HERE/'copies.json'),package['bytes'])
