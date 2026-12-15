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

assert init['anchor']==run['anchor']==ledger and run['state']=='FOUR_SAME_CHECKER_AND_DATA_PROOFS_TERMINAL'
assert init['ordinary_each']==1 and init['children']==4 and run['ordinary_remaining']==0
assert init['owner']['sha256']=='6ff5eeb9ad94b85c93336421a9cc503d794a19d8656641baff02b0d363d28963'
assert init['reader']['sha256']=='b5ff5bfcb1135f7b26545a20cc6315a13b138ee525d623a89df35f5ccb01dd5d'
assert init['scope']['sha256']=='f6c71061418704f8b565e98bc58f47a6188a93e98d25f5174ae1eeed90e75af5'
assert init['frozen']==refs['V1435'] and config['checker']==merged['source'] and not config['eligible'] and not config['approved']
assert not run['role_starts']and not run['formal_native_starts']and not run['protected_writes']and not run['automatic_retries']
assert not run['formal_R56_starts'] and not run['formal_R47_starts'] and not run['formal_dispatch_allowed']
assert 'issue' not in run and not set(run)&{'cutoff','terminal_cutoff'}
assert not config['role_starts'] and config['core']==site['actual_sdk'] and config['stream']==stream['stream']
assert config['groups']==previous_header['groups'] and config['fixed']==previous_header['fixed']
assert config['archives']==previous_header['archives'] and config['groups']['A']==cfg['A']
assert config['abi']==cfg['abi'] and config['tools']==cfg['tools']
assert config['data_only'] and config['holder']==init['holder'] and config['end']==init['end']
expected={'ROOT':['A'],'H':['A','B'],'L':['A','B'],'W':['A','B']}
assert set(expected)==set(terms)==set(common['holders'])==set(common['ready'])==set(common['release'])
assert init['end']-init['begin']==90000000000
assert len({q['original']['pid']for q in terms.values()})==4
assert max(int(v['original']['created']) for v in terms.values()) < min(int(v['original']['exited'])for v in terms.values())
ordered=doc(new['V1433']['held_records'])
assert held[:114]==ordered[:114]
by_path={z['path']:z for z in held}
assert len(by_path)==len(held)==run['held']==run['released']==common['checked']==128
assert len({row['identity'] for row in held})==128
for x in held:
    path=Path(x['path'])
    assert path.resolve()==path and path.stat().st_mtime_ns==x['mtime'] and path.stat().st_nlink==x['links']
    body=path.read_bytes()
    assert len(body)==x['bytes'] and digest(body)==x['sha256'] and x['body_and_EOF_requested']==len(body)+1
for x in [init['owner'],init['scope'],init['reader'],run['config'],config['checker'],config['core'],config['abi'],*config['tools'].values()]:
    assert all(by_path[x['path']][k]==x[k]for k in ('bytes','sha256'))
import zlib
archive_cost={}
def expand(ref,items):
    blob=read(ref)
    assert all(by_path[ref['path']][k]==ref[k]for k in ('identity','sha256','bytes'))
    decoder=zlib.decompressobj()
    full=decoder.decompress(blob,1+sum(r['bytes'] for r in items))
    assert decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail
    pos=0
    for row in items:
        end=pos+row['bytes']
        assert full[pos:end]==read(row)
        assert all(by_path[row['path']][k]==row[k]for k in ('identity','sha256','bytes'))
        assert by_path[row['path']]['links']==1
        pos=end
    assert pos==len(full)
    return dict(requested=len(blob)+1,size=len(full),files=len(items),order=digest(compact([q['identity']for q in items])))
for name in ('A','B'):archive_cost[name]=expand(config['archives'][name],config['groups'][name])
archive_cost['C']=expand(config['stream'],[config['core']])
core=config['core'];fixed=config['fixed'];ordinary=[x for x in cfg['A'] if x not in fixed]
assert len(ordinary)==67 and len(fixed)==4 and len({x['identity']for x in [*ordinary,*fixed,core]})==72
signatures={k:digest(compact(v['request']))for k,v in proofs.items()}
assert len(set(signatures.values()))==4
receipts={}
for label,p in proofs.items():
    end=terms[label]
    born=doc(end['birth'])
    req=born['request']
    assert born['intent']==run['intent'] and req['config']==run['config']
    assert born['original']==common['holders'][label]['original']=={**end['original'],'exited':'0'}
    assert end['exit']==0 and end['closed'] and end['eof']==dict(stdout=True,stderr=True) and read(end['stderr'])==b''
    state,body=map(json.loads,read(end['stdout']).splitlines())
    assert state==common['ready'][label] and body==p and state['proof']==signatures[label]
    assert state['state']=='BODIES_VERIFIED_ORIGINALS_HELD' and p['status']=='DATA_VERIFIED_ONLY'
    assert p['release']==common['release'][label] and p['release']['members']==signatures
    assert p['release']['observed']==common['end'] and p['release']['data_release_only']
    assert req['role']==state['role']==p['role']==p['release']['role']==label
    pair=req['process'];key=digest(compact([label,run['config']['sha256'],pair,init['end']]))
    assert pair==dict(holder=init['holder'],recipient={k:end['original'][k]for k in ('pid','created')})
    assert pair==state['process']==p['process'] and req['ticket']==state['ticket']==p['release']['ticket']==key
    assert run['inputs'][label]==len(compact(req))+1 and run['release'][label]==len(compact(p['release']))+1
    assert init['begin']<run['ready']<=born['at']<p['start']<=p['observations'][0]
    assert p['observations']==sorted(p['observations']) and len(p['observations'])==len(expected[label])+3
    assert p['observations'][-2]<=state['at']<=common['begin']<=common['holders'][label]['at']<=common['end']
    assert common['end']<=p['observations'][-1]<=p['at']<end['at']<=run['final_recheck']<=run['closed_at']<init['end']
    claim=p['request']
    assert claim['role']==label and claim['token']==key and claim['program']==merged['source']['sha256']
    assert all(by_path[path]['body_and_EOF_requested']==amt for path,amt in p['helpers'])
    assert [path for path,amt in p['helpers']].count(merged['source']['path'])==1
    assert p['live']==p['formal_credit']==p['role_starts']==0
    assert list(claim['parts'])==expected[label]
    checked=p['fixed']
    sequence=[]
    counts=[]
    for g,entry in claim['parts'].items():
        data=archive_cost[g]
        sequence.extend(x['identity']for x in config['groups'][g])
        assert entry['ids_sha256']==data['order'] and entry['max']==2
        c=entry['counts'];s=entry['stats'];counts.append(c)
        assert s['stream_end'] and s['files']==c['source_items']==data['files']
        assert s['logical_bytes']==c['logical_hashed']==data['size']
        assert c['body_requests']==data['requested']==c['body_returns']+1==s['compressed_bytes']+1
        assert c['opened']==c['closed']==s['files']+1 and c['identity_calls']==4*c['opened'] and c['body_calls']==1
        assert c['metadata']==24*c['identity_calls']
    assert checked['last']==digest(compact(sequence))
    assert checked['proof']==digest(compact(dict(role=label,control=run['config']['sha256'],process=pair,parts=claim['parts'])))
    if label!='ROOT':
        assert not claim['initial'] and not claim['held'] and not p['sdk']['closed']
        assert checked['data_only'] and checked['role']==label and checked['process']==pair and checked['verified']==fixed
        assert checked['channel']==req['fixed_pin']==digest(compact(dict(schema='g2-v1396-data-digests/1',
            role=label,data_only=True,process=pair,batch=run['config']['sha256'],fixed=fixed)))
    c=p['c_cost']
    if label=='W':assert claim['pending'] is None and not any(c.values())
    else:
        sdk_claim=claim['pending']
        assert sdk_claim['identity']==core['identity'] and sdk_claim['length']==core['bytes']
        assert sdk_claim['sha256']==core['sha256'] and sdk_claim['handle']>0
        assert c['opened']==c['closed']==2 and c['metadata']==336 and c['identity_calls']==14 and c['body_calls']==1
        assert c['body_requests']==archive_cost['C']['requested']==c['body_returns']+1 and config['sdk_profile']==stream['decode']
        counts.append(c)
    assert all(row['ok'] for row in p['extra_checks']) and len(p['extra_checks'])==dict(ROOT=0,H=33,L=33,W=30)[label]
    named=sum(sum(c[k] for k in ('opened','closed','lstat','identity_calls','body_calls'))for c in counts)+len(p['extra_checks'])
    requested=sum(c['body_requests']+c['metadata']for c in counts)
    assert named+len(p['sdk']['log'])==p['calls']<=4096 and requested+sum(x[1]for x in p['sdk']['log'])==p['requests']<=4194304
    receipts[label]=dict(terminal=end['original'],exit=0,eof=end['eof'],checks=len(p['observations']),
        counted_calls=p['calls'],reader_requests=p['requests'],group_calls=named,group_requests=requested,
        helpers=sum(q[1]for q in p['helpers']),stdout=end['stdout'],stderr=end['stderr'])

rp=proofs['ROOT'];root=rp['sdk'];q=root['log'];events=root['reads']
assert root['peak']==73 and root['closed']==72 and root['phases']==dict(catalogue=469,additional=519,endpoint=983,sequential=1323,terminal=1755)
assert rp['request']['held']==[x['identity']for x in ordinary+fixed+[core]]
assert len(root['full'])==67 and len(rp['request']['initial'])==5
handles={x['endpoint']['handle']for x in root['full']}|{x['handle']for x in rp['request']['initial']}
assert len(handles)==72 and all(type(h)is int and h>0 for h in handles)
assert rp['request']['pending']['handle'] not in handles
assert len(q)==1827 and q[-72:]==[['CloseHandle',0]]*72
reads={}
for position,h,ask,stage,ok,n in events:
    assert h in handles and position not in reads and q[position-1]==['ReadFile',ask]
    assert stage==2 and ok==1 and 0<=n<=ask
    reads[position]=(h,ask,n)
assert {i+1 for i,x in enumerate(q) if x[0]=='ReadFile'}==set(reads)
cursor=469
for row,item in zip(fixed+[core],rp['request']['initial'],strict=True):
    assert row['identity']==item['identity'] and row['sha256']==item['sha256']
    assert [x[0]for x in q[cursor:cursor+5]]==['CreateFileW','file_identity','file_standard','file_attributes','file_final_path']
    cursor+=5
    for offset in range(0,row['bytes'],65536):
        width=min(65536,row['bytes']-offset)
        cursor+=1
        assert reads[cursor]==(item['handle'],width,width)
    cursor+=1
    assert reads[cursor]==(item['handle'],1,0)
    assert q[cursor:cursor+2]==[['source_end_file_id',24],['source_end_file_standard',24]]
    cursor+=2
assert cursor==519 and q[cursor]==['GetCurrentProcess_pseudo',0]
cursor+=1
direct=983
for row,item in zip(ordinary,root['full'],strict=True):
    assert item['identity']==row['identity']
    first=item['endpoint'];full=item['direct']
    assert first['first']==cursor and full['first']==direct and full['sha256']==row['sha256']
    h=first['handle']
    assert h==full['handle'] and first['offset']==max(0,row['bytes']-1)
    assert full['last']==first['byte']==read(row)[-1:].hex()
    if row['bytes']:
        assert first['alias']>0 and first['alias'] not in handles
        assert [x[0]for x in q[cursor:cursor+5]]==['DuplicateHandle_file_position','Open_osfhandle_readonly','Get_osfhandle_confirmation','Lseek_end_minus_one','CloseHandle']
        cursor+=6
        assert reads[cursor]==(h,1,1)
    else:assert first['alias']is None
    cursor+=1
    assert reads[cursor]==(h,1,0) and cursor==first['end']
    assert q[direct]==['SetFilePointerEx_shared_digest_zero',0]
    direct+=1
    for offset in range(0,row['bytes'],65536):
        width=min(65536,row['bytes']-offset)
        direct+=1
        assert reads[direct]==(h,width,width)
    direct+=1
    assert reads[direct]==(h,1,0)
    assert q[direct:direct+2]==[['source_end_file_id',24],['source_end_file_standard',24]]
    direct+=2
    assert full['end']==direct
assert cursor==983 and direct==1323 and len(reads)==287
assert sum(n==0 for h,w,n in reads.values())==139
assert [x[0]for x in q[direct:1755]]==['file_identity','file_standard','file_attributes','file_final_path','source_end_file_id','source_end_file_standard']*72
bounds=[0,469,519,983,1323,1755,1827]
root_cost={k:dict(calls=j-i,read=sum(t[1]for t in q[i:j]))for i,j,k in zip(bounds[:-1],bounds[1:],
    ('initial','fixed_and_SDK','endpoints','sequential','last','close'),strict=True)}
paid=sum(x['reader_requests']for x in receipts.values())
helpers=sum(x['helpers']for x in receipts.values())
outside=sum(row['body_and_EOF_requested'] for row in held)
calls=sum(x['counted_calls'] for x in receipts.values())
assert root_cost['endpoints']['read']==133 and root_cost['sequential']['read']==1433265
assert paid==3959658 and helpers==852664 and outside==25414435 and calls==5720
program_reads=(1+len(receipts))*(merged['source']['bytes']+1)
assert program_reads==83420
program_delta=5*(merged['baseline_bytes']+1)+merged['former_four_requests']-program_reads
assert program_delta==48504

inventory=[make(x)for x in sorted(d(1438).rglob('*')) if x.is_file()]
assert len(inventory)==24
terms_full=dict(holder_input_requests=outside,explicit_helpers=helpers,reader_file_and_group_requests=paid,
     selected_total=outside+helpers+paid,slack_to_reference=33554432-outside-helpers-paid,
     selected_calls=calls,program_request_subset=program_reads,comparison_delta=program_delta,
     four_control_input_bytes_returned=sum(run['inputs'].values())+sum(run['release'].values()),
     raw_output_bytes=sum(x['stdout']['bytes']+x['stderr']['bytes']for x in terms.values()))
report=dict(schema='g2-r56-joint-archive-originals/1',anchor=ledger,actual=m38,
    state='FOUR_VERIFICATION_COMPONENTS_RECONCILED_NO_ROLES',verifier=make(Path(__file__)),scope=init['scope'],caller=init['owner'],reader=init['reader'],
    candidate=refs['V1435'],previous=refs['V1434'],program=config['checker'],held_records=run['held_records'],inventory=inventory,
    request=run['config'],receipts=receipts,groups=archive_cost,committed=signatures,
    total_interval_ns=run['closed_at']-init['begin'],simultaneous_observation_ns=common['end']-common['begin'],
    held=run['held'],released=run['released'],original_root_handles=72,temporary_aliases=66,sdk_read_events=len(events),
    file_end_reads=139,root_cost=root_cost,charges=terms_full,
    fixed_positions=12,role_body_positions=3,owner_pin_count=5,
    limits=['One ordinary four-process data experiment. ROOT H L W identify verification positions only. This is not the regression tree or a protected launch.',
      'All 67 catalogue original bodies were read separately on their retained handles. No production charge was removed. The four independent ROOT fixed bodies plus SDK remain additional.',
      'Selected requests exclude pre-intent setup, process and pipe monitoring, loader implicit activity, role execution, external controls, permission and long-term release expenses. The call subtotal covers only the indicated data and SDK functions.',
      'The data-only C decoder returns its exact length and hash. Window.packed aggregate counters are for A/B only. Mapped image proof, access and grant conditions are still separate.'],
    ordinary_remaining=0,automatic_retries=0,formal_R56_starts=0,formal_native_starts=0,formal_native_remaining=1,
    protected_writes=0,formal_dispatch_allowed=False,formal_credit=0,actual_formal_overrun='UNKNOWN')
create(HERE/'independent.json',encode(report))
print(make(HERE/'independent.json'),terms_full)
