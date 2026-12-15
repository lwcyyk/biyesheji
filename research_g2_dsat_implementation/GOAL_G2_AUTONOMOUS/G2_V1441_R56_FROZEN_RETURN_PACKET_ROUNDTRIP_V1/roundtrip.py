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

import zlib
scope=checked(HERE/'SCOPE.md','701fa0310b8069e29248f38554a2ee5dcefe393d90075ee7b2395d5d6e2b40ce')
assert methods['CONTROL_WIRE_MAX']==65536 and methods['CONTROL_MAX']==262144
def confirm(key,first,plain):
    data=json.loads(plain)
    assert compact(data)+b'\n'==plain
    if not (data['role']==key and data['request']['role']==key and data['status']=='DATA_VERIFIED_ONLY'):
        raise ValueError('POSITION')
    if data['process']!=common['ready'][key]['process'] or data['release']!=common['release'][key]:
        raise ValueError('PROCESS_OR_RELEASE')
    if digest(compact(data['request']))!=common['ready'][key]['proof']:
        raise ValueError('PROOF')
    if digest(first+plain)!=terms[key]['stdout']['sha256']:
        raise ValueError('WHOLE_STDOUT')
    assert first+plain==read(terms[key]['stdout'])
def negative(f):
    try:f()
    except ValueError as e:return str(e)
    raise AssertionError('BAD_DATA_ACCEPTED')
staged={}
for k,rec in terms.items():
    assert not rec['exit'] and rec['closed'] and rec['eof']==dict(stdout=True,stderr=True)
    first,body=read(rec['stdout']).splitlines(keepends=True)
    assert first==compact(common['ready'][k])+b'\r\n'
    encoded=pack(body)
    assert unpack(encoded,digest(encoded))==body
    confirm(k,first,body)
    staged[k]=(first,body,encoded)
assert set(staged)=={'ROOT','H','L','W'}
refusals={}
for label,(first,body,encoded)in staged.items():
    def swap(field,value):
        y=json.loads(body);y[field]=value
        confirm(label,first,compact(y)+b'\n')
    other=staged['H'if label!='H'else 'L']
    forged={**proofs[label]['request'],'program':'0'*64}
    challenge={
      'truncated':negative(lambda:unpack(encoded[:-1],digest(encoded[:-1]))),
      'suffix':negative(lambda:unpack(encoded+b'X',digest(encoded+b'X'))),
      'wrong_pin':negative(lambda:unpack(encoded,digest(other[2]))),
      'swapped':negative(lambda:confirm(label,first,other[1])),
      'identity':negative(lambda:swap('process',{'recipient':None})),
      'late_release':negative(lambda:swap('release',{})),
      'proof':negative(lambda:swap('request',forged)),
      'raw_suffix':negative(lambda:swap('at',proofs[label]['at']+1))}
    assert challenge==dict(truncated='CONTROL_BOUNDARY',suffix='CONTROL_BOUNDARY',wrong_pin='CONTROL_PIN',swapped='POSITION',
         identity='PROCESS_OR_RELEASE',late_release='PROCESS_OR_RELEASE',proof='PROOF',raw_suffix='WHOLE_STDOUT')
    refusals[label]=challenge
assert all(len(x[2])==expected for x,expected in [(staged[k],v)for k,v in {'ROOT':10160,'H':2252,'L':2251,'W':2112}.items()])
assert not (HERE/'intent.json').exists()
create(HERE/'intent.json',encode(dict(anchor=ledger,scope=scope,creator=make(Path(__file__)),inputs=m39,prior=m40,
   plan={k:dict(path=label+'.g2',sha256=digest(staged[label][2]))for k,label in enumerate(sorted(staged))},
   creation_count=4,formal_role_starts=0,automatic_retries=0)))
rows={}
seen=set()
for key,(first,body,encoded)in sorted(staged.items()):
    p=HERE/(key+'.g2')
    create(p,encoded)
    with p.open('rb',buffering=0)as s:
        prior=os.fstat(s.fileno())
        assert prior.st_nlink==1 and prior.st_size==len(encoded) and prior.st_ino not in seen
        seen.add(prior.st_ino)
        buf=s.read(prior.st_size)
        assert len(buf)==prior.st_size and s.read(1)==b''
        after=os.fstat(s.fileno())
        assert (prior.st_ino,prior.st_dev,prior.st_size,prior.st_nlink)==(after.st_ino,after.st_dev,after.st_size,after.st_nlink)
    assert s.closed
    verified=unpack(buf,digest(encoded))
    confirm(key,first,verified)
    rows[key]=dict(packet=ref(p,buf),original=terms[key]['stdout'],stdout_first=len(first),body=len(body),
        expanded_sha256=digest(verified),body_file_request=len(buf)+1,file_index=str(after.st_ino),original_matched=True,EOF=True)
raw=sum(len(x[1])for x in staged.values());packed=sum(len(x[2])for x in staged.values())
assert raw==r40['final_width_lower']==105369 and packed==16775
new_per_input=packed+4
# Compare only the hypothetical final-message reads with the recorded output lower bound.
# If a direct raw file is read instead, its four EOF bytes are charged as well.
comparison={}
for k,row in r40['scenarios'].items():
    added=5*(codec['bytes']+1)
    joined=row['packet_comparison']-raw+new_per_input+added
    comparison[k]=dict(frozen_length_sensitive=joined,margin=33554432-joined,
        if_no_total_constraint_on_four_max_packets=joined-new_per_input+4*(65536+1),
        margin_if_all_at_control_max=33554432-joined+new_per_input-4*(65536+1),
        margin_if_three_direct_kept=33554432-joined-561447,
        max_four_packet_body_combined_if_other_terms_fixed=33554432-joined+packed,
        five_codec_requests=added)
result=dict(schema='g2-r56-sdk-terminal-data-roundtrip-only/1',anchor=ledger,originals=m39,prior=m40,scope=scope,
   intent=make(HERE/'intent.json'),creator=make(Path(__file__)),codec=codec,control=r40['compressed_control'],
   zlib=zlib.ZLIB_RUNTIME_VERSION,rows=rows,refusals=refusals,total_rejections=sum(map(len,refusals.values())),
   full_returned=raw,initial_bytes=sum(x['stdout_first']for x in rows.values()),compressed=packed,
   file_request=new_per_input,compared_raw_file_requests=raw+4,requested_difference=raw-packed,scenarios=comparison,
   prep=dict(input_stdout=sum(x['original']['bytes']for x in rows.values()),file_payload_written=packed,
      verify_through_eof=new_per_input,other='Intent, proof, controller reads, formatting and outside rechecks separately due.'),
   limits=['Past raw outputs, including all stdout and stderr, remain intact and are charged in their original window. No stream was replayed or rewritten.',
     'The selected comparison assumes the archived payload alone in the extra final-read subtotal. Four raw first lines stay in their existing handshake slots. The new metadata and authenticated bindings, byte ceilings, failures and late closure remain additional.',
     'Returned width does not bound a new experiment. The larger sensitivity bills all four existing 65536-byte packet ceilings and still requires joint budgeting. The raw writer and Windows reader have no new permissions.'],
   formal_native_starts=0,formal_native_remaining=1,formal_R56_starts=0,formal_dispatch_allowed=False,formal_credit=0,role_starts=0,protected_writes=0,automatic_retries=0)
create(HERE/'packets.json',encode(result))
print(make(HERE/'packets.json'),comparison)
