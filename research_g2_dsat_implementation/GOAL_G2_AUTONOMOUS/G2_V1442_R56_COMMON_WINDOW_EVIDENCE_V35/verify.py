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
ledger=checked(ROOT/"G2_V1437_PARTIAL_LEDGER_V1.json","eee0ce3b92060b826d08c4288ae85c19e172ea784713acdcf557f2ac632987a7")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1437'
assert prior['acceptance']['sha256']=='9c125d589c04b8023109113600c6dec128f5662e49872b223d6130dca576fc48'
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

def acc(match):
    v,=[v for k,v in a.items() if match in k]
    return v

v1399=acc('r56_V1398')
v1401=acc('r56_V1400')
v1393=acc('r56_V1393')

state=doc(v1401['independent'])
sources=state['source_programs']
tree89=acc('r56_V1389')
trial=doc(tree89['actual'])
observed=doc(tree89['independent'])
current=doc(v1393['account'])
cfg=json.loads(at(1400,'actual/config.json'))
sdk=read(sources['direct_sdk']).decode()
facade=read(sources['file_facade']).decode()
header=read(cfg['source_batch']).decode()

index=doc(acc('thesis_V1436')['index'])
refs=index['refs']
new={k:doc(v) for k,v in refs.items()}
eof=new['V1427'];desc=new['V1429'];site=new['V1431'];stream=new['V1432'];previous=new['V1434'];merged=new['V1435']
assert merged['source']==index['checkers']['candidate']
program=read(merged['source']).decode()
prev_audit=doc(v1399['independent'])
previous_header=doc(doc(prev_audit['actual'])['config'])
precedent=doc(new['V1433']['config'])

m38=checked(d(1438)/'actual/outside.actual.json','e541eb7d3ad664abb892b35fadbad3fc79541c6190606b4218a25cbd6c2654a3')
run=doc(m38)
held=doc(run['held_records'])
init=doc(run['intent'])
common=doc(run['common'])
config=doc(run['config'])
terms={k:doc(t)for k,t in run['terminals'].items()}
proofs={k:json.loads(read(t['stdout']).splitlines()[1])for k,t in terms.items()}
def compact(x):return json.dumps(x,sort_keys=True,ensure_ascii=True,separators=(',',':')).encode('ascii')

m39=checked(d(1439)/'independent.json','95e04393e26736cdcf6a9104f2ffe253386602d564b7f2ce1bd54c8d54377325')
r39=doc(m39)
assert r39['actual']==m38 and r39['anchor']==ledger
history={k:doc(trial['reports'][k+'.actual.json'])for k in terms}

m40=checked(d(1440)/'costs.json','f7cb3e522f540c4c0cc7bc45e4bb916ae2b5db82b1e690b93d674fb4f01b09fc')
r40=doc(m40)
assert r40['anchor']==ledger and r40['input']==m39
codec=r40['comparison_codec']
methods={}
exec(compile(read(codec),codec['path'],'exec'),methods)
pack=methods['control_pack'];unpack=methods['control_unpack']

m41=checked(d(1441)/'packets.json','2e7b9e76244e11532859fba749d90d101ee1061ed0c6caa993a71ea8633f3664')
r41=doc(m41)
assert r41['anchor']==ledger and r41['originals']==m39 and r41['prior']==m40

import re
paper=checked(HERE/'G2_R56_JOINT_READER_V35.md','a21bb4bef9a0687620989633b272a1495a1cc2fbfd7f6f6ff79dc59dbf57f78b')
prev=index['paper']
refs2=dict(V1435=refs['V1435'],V1438=m38,V1439=m39,V1440=m40,V1441=m41)
checks=dict(scope=init['scope'],owner=init['owner'],reader=init['reader'],candidate=config['checker'],
    four_reader_verifier=r39['verifier'],rebase_scope=r40['scope'],rebase=r40['verifier'],former_codec=r40['comparison_codec'],
    deployed_control=r40['preserved_scope'],proposed_control=r40['compressed_control'],protocol_scope=r41['scope'],roundtrip=r41['creator'],roundtrip_intent=r41['intent'])
for x in (prev,*refs2.values(),*checks.values(),*r39['inventory']):read(x)
b=read(paper).decode()
paths=re.findall(r'\]\((\.\./[^)]+)\)',b)
assert len(paths)==7
for url,x in zip(paths,[prev,m38,run['common'],m39,m40,r40['compressed_control'],m41],strict=True):
    assert (HERE/url).resolve()==Path(x['path']) and (HERE/url).read_bytes()==read(x)
assert unpack(read(r40['compressed_control']),r40['compressed_control']['sha256'])==read(run['config'])
assert r41['total_rejections']==32 and len(r39['inventory'])==24
assert r39['released']==r39['held']==128 and r39['file_end_reads']==2*67+5==139
for k,x in r39['receipts'].items():
    p=r41['rows'][k]
    rec=p['packet'];checks['wire_'+k]=rec
    buf=unpack(read(rec),rec['sha256'])
    raw=read(x['stdout'])
    initial,other=raw.splitlines(keepends=True)
    assert initial.endswith(b'\r\n') and buf.endswith(b'\n') and not buf.endswith(b'\r\n')
    assert buf==other and initial+buf==raw and digest(buf)==p['expanded_sha256']
    assert json.loads(buf)['request']['token']==common['ready'][k]['ticket']
    assert sum(row[1]for row in proofs[k]['helpers'])==x['helpers']
    assert x['exit']==0 and not read(x['stderr']) and all(x['eof'].values())
    values=[x['counted_calls'],x['reader_requests'],x['helpers'],p['body'],rec['bytes']]
    assert f"| {k} | {x['terminal']['pid']} | "+' | '.join(f'{n:,}'for n in values)+' |' in b
for q in r41['scenarios'].values():
    assert ' | '+' | '.join(f"{q[name]:,}".replace('-',chr(8722))for name in ('frozen_length_sensitive','margin','margin_if_all_at_control_max'))+' |' in b
for k in ['holder_input_requests','reader_file_and_group_requests','explicit_helpers','selected_total',
          'selected_calls','program_request_subset','comparison_delta']:
    assert f"{r39['charges'][k]:,}"in b
for n in [*r40['extra_charges'].values(),r40['adjustment'],r41['file_request'],r41['compressed'],r41['full_returned'],
          r40['role_call_scenarios']['H_L_W_only'],r40['role_call_scenarios']['if_shared_with_ROOT'],
          *[r40['io_rebase'][k]['current_if_unchanged_rest']for k in ('H','L','W')]]:
    assert f"{n:,}"in b,n
for i in (run,r39,r40,r41):
    assert i['anchor']==ledger and i['formal_native_starts']==0 and i['formal_native_remaining']==1 and not i['formal_dispatch_allowed']
record=dict(schema='g2-v1442-joint-r56-window/1',anchor=ledger,previous=prev,verifier=make(Path(__file__)),refs=refs2,checkers=checks,
    paper=paper,links=len(paths),inventory=len(r39['inventory']),scope='Four data-only positions, original files and frozen terminal packets verified. No full tree or privileged operation.',
    formal_native_starts=0,formal_native_remaining=1,formal_dispatch_allowed=False,goal_complete=False)
create(HERE/'evidence_index.json',encode(record))
print(make(HERE/'evidence_index.json'),len(checks),len(paths))
