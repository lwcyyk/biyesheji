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

outside=checked(d(1408)/'outside.actual.json','3f0526604a97224dd057b24bf38991f792c289fa75b5d678500763265d8d6697')
outer=doc(outside)
assert outer['anchor']==ledger and outer['state']=='ORDINARY_WAIT_ORIGINALS_CLOSED'
assert not outer['ordinary_remaining'] and outer['exit']==0 and not outer['late'] and outer['original_close_returned']
assert outer['pipes_read_to_end'] and read(outer['stderr'])==b''
intent=doc(outer['intent'])
assert intent['anchor']==ledger and intent['staging']==m7 and intent['ordinary_test_count']==1
assert intent['source']['sha256']=='fcfea3de951172ebb3db74b53b7a5c81efe4a986bf64f4e4ef0c0bd8c59a2484'
assert intent['experiment']['sha256']=='008d5f8f1bbb6774c09fa81497914f0e1d0ee90ef3ec6f749bae7a610d9873fd'
read(intent['source'])
guard=doc(outer['guard'])
expected=[intent['program'],intent['marker'],m7,updated,intent['experiment'],intent['scope'],outer['intent'],intent['helper'],r7['statement']]
assert len({x['identity'] for x in guard['records']})==len(expected)==len(guard['records'])
for x,z in zip(guard['records'],expected):
    assert all(x[k]==z[k] for k in ('path','bytes','sha256'))
    assert x['body_and_EOF_requested']==x['bytes']+1
    read(z)
start=doc(outer['start'])
assert guard['held_at']<start['observed']<outer['verified_after_terminal']<outer['guard_returned']
payload=doc(outer['stdout'])
assert payload['receipt']==outer['receipt']
obs=doc(payload['receipt'])
pin=doc(obs['start'])
assert pin['source']==updated and pin['marker']==intent['marker'] and pin['python']==intent['program']
assert obs['state']==payload['state']=='OBSERVED_RESIDUAL_AND_ORIGINAL_TERMINAL'
assert obs['ordinary_pid']==pin['ordinary_pid']==outer['terminal']['pid']
def times(b,e):
    assert b['pid']==e['pid'] and b['created']==e['created'] and b['exited']=='0'
    assert 0<int(b['created'])<int(e['exited'])
    return [int(b['created']),int(e['exited'])]
p=times(start['original'],outer['terminal'])
c=times(obs['birth'],obs['terminal'])
assert p[0]<=c[0]<c[1]<=p[1] and obs['birth']==obs['residual_after']
assert obs['released'] and not obs['residual_terminal'] and obs['original_close_returned']
assert obs['independent_exit']==obs['wait_code']==0 and obs['stdout_eof'] and obs['stderr_eof']
assert read(obs['stdout'])==b'R1407-original-out\n' and read(obs['stderr'])==b'R1407-original-err\n'
from collections import Counter
seq=obs['events']
assert [x['api']for x in seq]==['QueryPerformanceFrequency','QueryPerformanceCounter']*2+['QueryPerformanceCounter']*2+['NtWaitForSingleObject','QueryPerformanceCounter','QueryPerformanceCounter','NtWaitForSingleObject','GetExitCodeProcess','QueryPerformanceCounter']
assert Counter(x['api'] for x in seq)==obs['counts'] and len(seq)==12
assert {x['handle']for x in seq if 'handle'in x}=={obs['original_handle']}
F=pin['frequency']
assert 10_000_000==F==seq[0]['observed']==seq[2]['observed']
ticks=[x['observed']for x in seq if x['api']=='QueryPerformanceCounter']
assert ticks==sorted(ticks) and pin['origin']==ticks[0]
origin=obs['projected_origin']
assert ticks[2]==obs['residual_start']==origin+90*F-pin['projected_residual_ticks']
assert ticks[4]==origin+obs['residual_end'] and ticks[6]==origin+obs['release_end']
first,second=seq[6],seq[9]
assert first['status']==258 and second['status']==0 and seq[10]['result']==1
requested=-first['relative_100ns']
gap=ticks[4]-ticks[3]
late=ticks[4]-origin-90*F
assert 0<requested==origin+90*F-ticks[3]<10_000
assert gap-requested==late==109681 and -second['relative_100ns']==F
assert ticks[6]-ticks[5]<F and ticks[6]<origin+115*F
inventory=[make(x)for x in sorted(d(1408).iterdir())]
assert len(inventory)==14
data=dict(schema='g2-r47-v1409-ordinary-wait-readback/1',anchor=ledger,program=make(Path(__file__)),candidate=m7,
    state='VERIFIED_ORIGINAL_WAIT_PAIR_WITH_OBSERVED_LAG',outside=outside,inventory=inventory,
    fixture_processes=[outer['terminal'],obs['terminal']],both_exits_zero=True,stream_lengths=[outer[k]['bytes']for k in ('stdout','stderr')]+[obs[k]['bytes']for k in ('stdout','stderr')],
    all_four_eof=True,original_process_closes=2,held_sources=len(expected),version=obs['version'],
    frequency=F,calls=obs['counts'],first_request_100ns=requested,observed_interval_ticks=gap,
    after_boundary_ticks=late,after_boundary_ms=late*1000/F,second_interval_ticks=ticks[6]-ticks[5],
    caveats=['Clock origin projected within 0.95 ms of work boundary. No 90-second workload. Elapsed gap includes Python and OS scheduling. No worst latency bound.',
      'One fixed marker with ordinary stdin release. No real Job termination, formal issuer, policy, live T20 or production regression. Measured lag disproves a request-length guarantee on return time.'],
    ordinary_remaining=0,automatic_retries=0,formal_native_starts=0,formal_native_remaining=1,formal_R47_starts=0,formal_dispatch_allowed=False)
create(HERE/'verified.json',encode(data))
print(make(HERE/'verified.json'),requested,gap,late,data['stream_lengths'])
