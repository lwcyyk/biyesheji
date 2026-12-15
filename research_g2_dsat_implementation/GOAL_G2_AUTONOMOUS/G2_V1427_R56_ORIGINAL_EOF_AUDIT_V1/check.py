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
ledger=checked(ROOT/"G2_V1425_PARTIAL_LEDGER_V1.json","579f7bd639f31ef5a26dc1bf467ac34073648d61a9e109484f5b144c2f09a950")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1425'
assert prior['acceptance']['sha256']=='45562d5d119bc21bdcf63cacc82c27b539a3a0b9ea222f8b8db908c5790236d0'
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

actual26=checked(d(1426)/'actual/outside.actual.json','f47b87a6e2391894fa2a7be65bf552a1faacd4fb533d8e4394cef89e8beca569')
o=doc(actual26)
intent=doc(o['intent'])
term=doc(o['terminal'])
joint=doc(o['joint'])
held=doc(o['originals'])
first,second=read(term['stdout']).splitlines()
offer,r=map(json.loads,(first,second))
newcfg=doc(r['request']['cfg'])

import copy
from collections import Counter
def packed(data):
    return json.dumps(data,ensure_ascii=True,sort_keys=True,separators=(',',':')).encode('ascii')
def charge_range(i,z):
    return dict(calls=z-i,read=sum(n for _,n in r['charges'][i:z]))
def validate_read_record(record,original,requested,returned,index):
    assert record==[index,original,requested,2,1,returned]
    assert r['charges'][index-1]==['ReadFile',requested]
assert o['anchor']==ledger==intent['anchor'] and o['state']=='ORIGINAL_ENDPOINT_AND_SAME_PIN_FULL_READ_ONLY'
assert intent['prior']==v1401['independent'] and not state['ordinary_remaining']
assert intent['caller']['sha256']=='c19f1970327236f67b9ccd3290bad4f7d9c9d5df4562778281835e7eefad2586'
assert intent['reader']['sha256']=='a1da9217a58360615ca2175cb551bf597f596ba5dd93c2f16ebf30b0aac83d6e'
assert intent['scope']['sha256']=='b4b37d0d4730f9f68c6569c5008de57147ec816161430ac3c86c55894edd24bb'
assert intent['ordinary_quota']==1 and not o['ordinary_remaining'] and not o['automatic_retries']
assert not o['formal_credit'] and not o['role_starts'] and not o['formal_R56_starts'] and not o['formal_native_starts']
assert term['closed'] and term['exit']==0 and term['eof']=={'stdout':True,'stderr':True}
assert not term['late'] and not read(term['stderr'])
birth=doc(term['birth'])
assert birth['intent']==o['intent'] and birth['original']==joint['observation']=={**term['original'],'exited':'0'}
assert 0<int(term['original']['created'])<int(term['original']['exited'])
assert birth['request']==r['request'] and joint['answer']==r['confirm'] and joint['ready']==offer
assert intent['holder']['pid']==offer['parent']==r['request']['parent']==r['confirm']['parent']
assert offer['pid']==term['original']['pid']==r['request']['pid']==r['confirm']['pid']
assert intent['begin']<o['ready']<birth['at']<r['first_ns']<=offer['at']<r['confirm']['at']<r['finished']<=term['at']<o['last_identity']<o['end']<intent['end']
assert intent['end']-intent['begin']==90000000000 and r['request']['end']==intent['end']
assert newcfg==cfg and cfg['data_only'] and not cfg['approved']
assert r['origins']==dict(_winapi='built-in',msvcrt='built-in',nt='built-in')
assert state['source_programs']==cfg['tools']
seen={p['path']:p for p in held}
assert len(held)==len(seen)==len(set(p['identity']for p in held))==o['held']==o['closed']==joint['retained']==124
for item in held:
    path=Path(item['path'])
    assert path.stat().st_nlink==item['links'] and path.stat().st_mtime_ns==item['mtime']
    assert item['bytes']+1==item['body_and_EOF_requested']
    # Preserve original spelling in the receipt. Check the resolved Windows path,
    # live file identity, request through EOF, length and digest independently.
    assert path.resolve()==path
    import msvcrt,ctypes
    with path.open('rb',buffering=0)as src:
        original=msvcrt.get_osfhandle(src.fileno())
        def fid():
            k=ctypes.WinDLL('kernel32.dll',use_last_error=True)
            f=k.GetFileInformationByHandleEx
            f.argtypes=[ctypes.c_void_p,ctypes.c_int,ctypes.c_void_p,ctypes.c_uint]
            f.restype=ctypes.c_int
            out=ctypes.create_string_buffer(24)
            assert f(original,18,out,24)
            return f"{int.from_bytes(out.raw[:8],'little'):016x}"+out.raw[8:].hex()
        assert fid()==item['identity']
        raw=src.read(item['bytes'])
        assert len(raw)==item['bytes'] and digest(raw)==item['sha256'] and src.read(1)==b''
        assert fid()==item['identity']
for item in [intent['reader'],intent['caller'],intent['scope'],intent['prior'],cfg['abi'],cfg['source_batch'],cfg['archive'],*cfg['tools'].values(),*cfg['A']]:
    assert all(seen[item['path']][k]==item[k]for k in ('bytes','sha256'))
    if 'identity'in item:assert seen[item['path']]['identity']==item['identity']
assert [x['identity'] for x in cfg['A']]==r['observed_ids']
selection=cfg['selected']
assert r['held_end']==[q['identity'] for q in selection] and len(selection)==len(r['compared'])==67
assert offer['held']==67 and offer['profile']==r['group_profile']==state['initial']['profile']
assert offer['commitment']==r['confirm']['commitment']==digest(packed(dict(group=offer['profile'],identities=r['observed_ids'],held=r['held_end'])))
assert r['states']==['OWNED']*67+['CLOSED']*67 and r['live']==0
assert r['direct_peak']==68 and r['group_peak']==2 and not r['official_role_starts']
assert r['group_calls']==851 and r['group_reads']==o['grouped']==417723
assert r['direct_calls']==len(r['charges'])==o['direct_calls']==1742
assert r['direct_read_bytes']==o['paired']==sum(v for _,v in r['charges'])==1470114
assert r['initial_end']==469
charges=r['charges'];observations=r['read_events']
start=r['initial_end']
assert charges[start]==['GetCurrentProcess_pseudo',0]
live={q['endpoint']['handle'] for q in r['compared']}
assert len(live)==67 and all(type(h)is int and h>0 for h in live)
pos=0
cursor1=start+1
cursor2=r['endpoints_end']
reads=[]
for i,(src,item) in enumerate(zip(selection,r['compared'],strict=True)):
    assert item['identity']==src['identity'] and src in cfg['A']
    assert seen[src['path']]['links']==1
    body=read(src)
    end=item['endpoint']
    seq=item['direct']
    h=end['handle']
    assert seq['handle']==h and seq['first']==cursor2 and end['first']==cursor1
    assert end['offset']==max(0,len(body)-1) and end['byte']==seq['last']==body[-1:].hex()
    assert seq['sha256']==src['sha256']
    if body:
        assert end['alias'] not in live and end['alias']>0
        operations=['DuplicateHandle_file_position','Open_osfhandle_readonly','Get_osfhandle_confirmation','Lseek_end_minus_one','CloseHandle']
        assert charges[cursor1:cursor1+5]==[[op,0]for op in operations]
        cursor1+=6
        validate_read_record(observations[pos],h,1,1,cursor1)
        pos+=1
    else:assert end['alias'] is None
    cursor1+=1
    validate_read_record(observations[pos],h,1,0,cursor1)
    pos+=1
    assert cursor1==end['end']
    assert charges[cursor2]==['SetFilePointerEx_shared_digest_zero',0]
    cursor2+=1
    for offset in range(0,len(body),65536):
        count=min(65536,len(body)-offset)
        cursor2+=1
        reads.append((h,count,count,cursor2))
    cursor2+=1
    reads.append((h,1,0,cursor2))
    assert charges[cursor2:cursor2+2]==[['source_end_file_id',24],['source_end_file_standard',24]]
    cursor2+=2
    assert cursor2==seq['end']
assert cursor1==r['endpoints_end'] and cursor2==r['full_read_end'] and pos==133
for x,y in zip(observations[pos:],reads,strict=True):validate_read_record(x,*y)
assert len(observations)==272 and len([x for x in observations if x[-1]==0])==134
assert charges[r['last_check']:]==[['CloseHandle',0]]*67
assert sum(v[2]for v in observations[:pos])==133 and sum(v[2]for v in observations[pos:])==1430049
segments=[0,r['initial_end'],r['endpoints_end'],r['full_read_end'],r['last_check'],r['direct_calls']]
costs={k:charge_range(i,j)for k,i,j in zip(('initial','endpoints','sequential','last','close'),segments[:-1],segments[1:],strict=True)}
assert costs['endpoints']=={'calls':464,'read':133}
assert costs['sequential']=={'calls':340,'read':1430049+67*48}
assert costs['initial']['read']==costs['last']['read']==18358

# Explicit counterexample: an equal-length mutation preserving the last byte
# passes an endpoint-only content check. The same full-body hash must reject.
sample=selection[0]
assert Path(sample['path']).name=='_collections_abc.py' and sample['bytes']==32089
body=read(sample)
altered=bytes([body[0]^1])+body[1:]
assert len(altered)==len(body) and altered[-1:]==body[-1:] and digest(altered)!=sample['sha256']
counter=dict(path=sample['path'],offset=0,length=len(body),last=body[-1:].hex(),original=sample['sha256'],
    changed=digest(altered),endpoint_only_matches=True,hash_matches=False,in_memory_only=True)
errors={}
for name,k,value in [('wrong_handle',1,0),('incorrect_request',2,2),('pending',3,1),('broken_pipe',4,0),('trailing_data',5,1)]:
    test=list(observations[1]);test[k]=value
    try:validate_read_record(test,r['compared'][0]['endpoint']['handle'],1,0,observations[1][0])
    except AssertionError:errors[name]='REJECTED'
    else:raise AssertionError(name)
assert len(errors)==5
size=state['projected']['if_prior_controls_fallback_and_extra_check']
E=costs['endpoints']['read']
B=costs['sequential']['read']
assert size==33465239 and B-E==1433132
amounts=dict(group_request_only=417723,group_plus_meter=417723+o['paired'],group_plus_calls=851+o['direct_calls'],
    sequential_content=sum(x[2] for x in observations[pos:]),endpoint_content=E,terminal_overhead_in_full=B-1430049,
    before_endpoint_if_group_used=size,if_already_grouped_with_endpoint=size+E,if_grouped_room=33554432-size-E,
    if_validation_path_also_charged=size+E+B,if_both_gap=size+E+B-33554432,extra_endpoint_calls=costs['endpoints']['calls'],
    extra_sequential_calls=costs['sequential']['calls'],formal_credit=0)
assert amounts['group_plus_meter']==1887837 and amounts['group_plus_calls']==2593
assert amounts['if_grouped_room']==89060 and amounts['if_both_gap']==1344205
inventory=[make(f) for f in sorted(d(1426).rglob('*'))if f.is_file()]
assert len(inventory)==12
record=dict(schema='g2-v1427-r56-original-physical-EOF-and-full-verification/1',
  state='OBSERVED_HELD_FILE_ENDPOINTS_WITH_ORIGINAL_READ_TO_END',anchor=ledger,source=actual26,prior=intent['prior'],
  program=make(Path(__file__)),caller=intent['caller'],reader=intent['reader'],scope=intent['scope'],
  inventory=inventory,held=o['held'],released=o['closed'],held_set=o['originals'],terminal=term['original'],
  exit=term['exit'],eof=term['eof'],original_close=term['closed'],duration_ns=o['end']-intent['begin'],
  handshake=offer['commitment'],original_positions=67,same_pin_EOF=134,read_events=len(observations),
  temporary_local_references=66,extra_aliases_held_at_end=0,implicit_imports_checked=r['origins'],
  phase_costs=costs,counts=amounts,mutations=errors,same_last_byte=counter,
  limits=['Ordinary data worker only. A local temporary read-only file reference shares the file position and closes before reading on the retained SDK handle. All repeated body IO was paid in this run.',
    'SDK billing units and a separate producer cost comparison. Functions internal to the CRT and file-system device activity are not individually counted. Extra external preparation, result I/O, metadata and long-lived custody remain additional.',
    'Endpoint+EOF does not certify body bytes. The case using only the endpoint is sensitivity under the earlier assumptions. Full physical verification is a distinct charge. No replacement of hash_and_pin, role binding, directory protection or formal release authorization.',
    'File paths were compared as Windows paths and independently reopened for file ID, link, byte length, hash and EOF verification. No original spelling in the records changed.'],
  ordinary_remaining=0,automatic_retries=0,formal_credit=0,formal_R56_starts=0,formal_native_starts=0,formal_native_remaining=1,
  formal_dispatch_allowed=False,formal_approved_resources=a['formal_approved_resources'],protected_writes=0)
create(HERE/'independent.json',encode(record))
print(make(HERE/'independent.json'),amounts)
