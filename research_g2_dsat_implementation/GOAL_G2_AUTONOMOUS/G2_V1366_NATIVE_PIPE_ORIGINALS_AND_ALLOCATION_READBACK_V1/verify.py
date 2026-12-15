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
ledger=checked(ROOT/"G2_V1361_PARTIAL_LEDGER_V1.json","7e307271f5a480f9d87e78d13a773e8a6bed699b2bac2f37950583d05d95679b")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1361'
assert prior['acceptance']['sha256']=='ffdb53bf8b4365c02fd73da677d0837ecbba26bf14bf5229bc71e684bcab43a1'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

root=ROOT/'G2_V1365_P14_PHYSICAL_PIPE_FRAGMENT_CONTROL_V1'
folder=root/'actual'
outer=checked(folder/'outside.actual.json','7514673052883b1c251096209ecf47ffa69c428ae378ec859fdc1f5804ed645a')
run=doc(outer)
inner=doc(run['inner'])
ticket=doc(run['intent'])
plan=doc(ticket['plan'])
thread=doc(run['terminal'])

def make(p):return ref(p,p.read_bytes())
assert __debug__ and ledger==ticket['anchor']==run['anchor']==plan['anchor']
assert ticket['owner']['sha256']=='7a950be07f21a05d0a45107ab5aa775009285ce92376b9c80d16b1b03121f849'
assert plan['script']['sha256']=='52d61b57a60eb682ef6569668f34b2289bc14f63dc6b4e8bef462a22b486bb80'
assert run['state']=='ORDINARY_WINDOWS_PIPE_DATA_CAPTURED' and not run['ordinary_remaining']
assert inner['state']=='DATA_PIPE_OBSERVATIONS_ONLY' and not inner.get('issue') and inner['interpreter'].startswith('3.12.')
assert not any(run[k]for k in ('role_starts','automatic_retries','formal_native_starts','protected_writes','formal_dispatch_allowed'))
assert not inner['role_starts'] and not inner['automatic_retries'] and run['formal_native_remaining']==1
assert not plan['approved'] and plan['fixture_only'] and ticket['quota']==1
causal=doc(plan['causal'])
normal=doc(causal['source'])
lower=doc(normal['lower'])
assert causal['anchor']==normal['anchor']==lower['anchor']==ledger
assert plan['reader']==causal['P14']==normal['P14']==lower['source']
assert normal['draft_S_in_P']==lower['selected']['S_in_P']==775000
assert sum(x['bytes'] for x in lower['requests'])==50742
assert lower['selected']['subtotal_with_S']==1056105
assert lower['selected']['conditional_gap']==230363+50742+775000+1089537-2097152==48490
assert causal['compared']==len(doc(causal['replayed']))==55
assert len(doc(causal['levels']))==108 and causal['triples']==35088
assert causal['reduction']==75609 and causal['retained_reduction']==63414
assert normal['files']==causal['original']['files'] and normal['wire_sizes']==causal['original']['messages']
assert causal['causal_upper']['prefix']==[77,85,31,95]
assert causal['without_extra_positive_reads']['prefix']==[35,35,16,53]
old=doc(run['originals'])
assert len(old)==run['held']==run['released']==len({z['identity'] for z in old})==19
for item in old:
    assert item['links']==1 and item['body_and_EOF_requested']==item['bytes']+1
    read(item)
held={x['path']:x for x in old}
for item in [*plan['fixed_inputs'],plan['reader'],plan['script'],plan['preparation'],plan['fixture'],plan['scope'],
              normal['verifier'],ticket['plan'],ticket['owner'],ticket['helper'],ticket['control'],plan['causal']]:
    assert all(held[item['path']][k]==item[k] for k in ('path','bytes','sha256'))
assert held[plan['reader']['path']]['identity']==plan['reader']['identity']
born=doc(thread['birth'])
assert born['intent']==run['intent'] and born['request']==inner['job'] and born['request']['plan']==ticket['plan']
assert born['request']['parent']==ticket['holder']['pid'] and born['request']['pid']==thread['original']['pid']
assert thread['closed'] and not thread['late'] and thread['exit']==0
assert born['original']=={**thread['original'],'exited':'0'} and int(thread['original']['exited'])>int(thread['original']['created'])
assert thread['eof']=={'stdout':True,'stderr':True} and not read(thread['stderr'])
assert doc(thread['stdout'])==dict(child=run['inner'],state=inner['state'],issue=None)
assert ticket['start']<run['ready']<=born['at']<thread['at']<=run['last_original_check']<=run['end']<ticket['end']
fixture=read(plan['fixture'])
cursor=0
messages={}
for key,row in plan['frames'].items():
    assert row['offset']==cursor
    packet=fixture[cursor:cursor+row['bytes']]
    assert digest(packet)==row['sha256'] and int.from_bytes(packet[:4],'little')+4==len(packet)
    assert json.loads(packet[4:])['role']==row['sender']
    messages[key]=packet
    cursor+=len(packet)
assert cursor==len(fixture)==105669 and len(messages)==14
assert {k:len(v) for k,v in messages.items()}==causal['without_extra_positive_reads']['messages']
assert sorted(k for label,mode,names in plan['cases'] if mode=='whole' for k in names)==sorted(messages)
assert len(inner['receipts'])==len(plan['cases'])==11
assert len(set(x['path'] for x in inner['receipts'].values()))==11
lanes={};prior_at=born['at'];locations=[]
for label,mode,names in plan['cases']:
    obs=doc(inner['receipts'][label]);observed=read(obs['archive'])
    assert obs['name']==label and obs['mode']==mode and prior_at<=obs['begin']<obs['at']<thread['at']
    prior_at=obs['at']
    assert not obs['late'] and obs['read_close'] and obs['write_close'] and not obs.get('write_error')
    expect=b''.join(messages[n]for n in names)
    assert observed==(expect[:-1]if mode=='cut'else expect)
    locations.append(obs['archive']['path'])
    at=0
    for w in obs['writer']:
        n=w['returned']
        assert w['requested']==n>0 and w['sha256']==digest(observed[at:at+n]) and w['error']==0
        assert obs['begin']<=w['begin']<=w['end']<=obs['at']
        at+=n
    assert at==len(observed)
    logs=obs['reads'];at=0
    for i,r in enumerate(logs):
        n=r['returned']
        assert obs['begin']<=r['issued']<=r['at']<=obs['at']
        assert 0<=n<=r['requested'] and digest(observed[at:at+n])==r['sha256']
        assert (r['error']==109 and n==0) if i==len(logs)-1 else (r['error']==0 and n>0)
        at+=n
    assert at==len(observed)
    success=mode!='cut'
    if success:
        assert not obs['emergency'] and obs['messages']==len(names)
        assert obs['events'][-1]=={'bytes':0,'sha256':digest(b''),'eof':True}
        for event,key in zip(obs['events'][:-1],names,strict=True):
            assert event==dict(bytes=len(messages[key]),sha256=digest(messages[key]),eof=False)
        assert logs[-1]['requested']==(4096 if mode=='empty' else 4)
    else:
        assert not obs['events'] and not obs['messages'] and len(obs['emergency'])==1
        ex=obs['emergency'][0]
        assert ex['last_raw_hex']=='' and ex['channel']==label
        diag=ex['error']
        assert diag['complete'] and diag['type']=='Refusal' and diag['args']==['INCOMPLETE_PIPE_FRAME']
        assert 'INCOMPLETE_PIPE_FRAME' in diag['full_traceback']
    if mode=='whole':
        assert [w['requested']for w in obs['writer']]==[len(messages[n])for n in names]
        assert [r['returned']for r in logs[:-1]]==[width for k in names for width in (4,len(messages[k])-4)]
    elif mode=='split':
        assert [r['returned']for r in logs]==[4,1,989,0]
        assert [r['requested']for r in logs]==[4,990,989,4]
        assert logs[1]['at']<=obs['writer'][1]['begin']
    elif mode=='cut':
        assert [r['returned']for r in logs]==[4,989,0] and [r['requested']for r in logs]==[4,990,1]
    else:assert mode=='empty' and not observed and len(logs)==1
    lanes[label]=dict(mode=mode,reads=len(logs),writes=len(obs['writer']),returned=len(observed),requests=sum(r['requested'] for r in logs),
                      terminal_broken_pipe=True,protocol_eof=success,frames=obs['messages'],original=obs['archive'])
assert len(set(locations))==11
fields=('reads','writes','returned','requests','frames')
def sums(kinds):return {k:sum(s[k] for s in lanes.values() if s['mode']in kinds) for k in fields}
normal_pipes=sums(('whole','empty'))
all_lanes=sums(('whole','empty','split','cut'))
assert all_lanes['requests']==inner['sums']['requested']==120963
assert all_lanes['returned']==inner['sums']['returned']==inner['sums']['written']==107656
assert inner['sums']==run['counts']
assert normal_pipes==dict(reads=37,writes=14,returned=105669,requests=117981,frames=14)
assert lanes['L_to_W']['original']['sha256']==lanes['W_boot_split']['original']['sha256']
assert lanes['W_boot_split']['requests']-lanes['L_to_W']['requests']==989
assert lanes['W_boot_split']['reads']-lanes['L_to_W']['reads']==1

# Independent descending-weight allocation across the allowed additional prefix records.
levels=doc(causal['levels'])
zero=causal['without_extra_positive_reads']
unit=causal['typed_delta_per_record']
assert unit==271 and causal['between']['H']['membership_resume_close_boot']==4
assert sum(causal['between']['H'].values())==18 and sum(causal['between']['L'].values())==9
def maximize(n,weights):
    schedule=sorted(zip(weights,[42,50,15]),reverse=True)
    score=0
    for w,k in schedule:
        need=min(n,k);score+=need*w;n-=need
    assert n==0
    return score
for n in range(108):
    row=levels[str(n)]
    scaled={**zero['files'],**zero['writes']}
    for name,weights in {'stdout.raw':[2,2,4],'NATIVE_CALL_WITNESS.jsonl':[6,5,9],
        'PROCESS_AND_JOB_IDENTITIES.json':[2,1,1],'OWNERSHIP_LEDGER.json':[4,4,8],
        'H_s':[2,2,4],'L_s':[0,1,2],'W_s':[0,0,1]}.items():
        scaled[name]+=unit*maximize(n,weights)
    digits=2*int(scaled['stdout.raw']>=100000)
    scaled['PROBE_RECEIPT.json']+=digits
    assert row['per_slot']==scaled
    assert row['bound']==sum(scaled.values())-scaled['P']+3968+775000+1
    assert row['largest_total']==zero['subtotal']+unit*maximize(n,[16,15,29])+digits
    assert row['room']==2097152-row['bound']
assert levels['20']['largest_total']==2094167 and levels['20']['bound']==2099587
allfiles=[make(q) for q in sorted(folder.iterdir())]
assert len(allfiles)==30 and all(Path(item['path']).is_file() for item in allfiles)
report=dict(schema='g2-v1366-p14-original-pipes/1',state='ORIGINAL_BYTES_RECONCILED_AND_TRUNCATED_FRAME_REFUSED',
    anchor=ledger,source=outer,inventory=allfiles,holder=run['originals'],verifier=make(Path(__file__)),
    causal=plan['causal'],original=thread['original'],exit=thread['exit'],stdout=thread['stdout'],stderr=thread['stderr'],
    terminal_eof=thread['eof'],held=run['held'],released=run['released'],normal=normal_pipes,lanes=lanes,
    total_fixture=all_lanes,clock_ns=run['end']-ticket['start'],queue_EOF=len([x for x in lanes.values()if x['protocol_eof']]),
    causal_levels=108,selected_level=levels['20'],fragment_request_delta=989,partial_captured_bytes=993,partial_diagnostic_hex_bytes=0,
    failure='INCOMPLETE_PIPE_FRAME',failure_consumed_complete_frame=False,interpreter=inner['interpreter'],
    limits=['Six ordinary directional streams, three empty errors, one forced writer split and one deliberate truncation.',
       'Observed in one data-only CPython fixture with actual local anonymous pipes, synchronous _winapi adapters and extracted P14 reader. No target policy, native ABI, live cross-process sender, Job, true rate bound or independent issuer.',
       'The error event has an empty last_raw_hex, so the original 993 bytes must be taken from the separate raw artifact. Both the transport-end indication and no complete protocol EOF are preserved.',
       'The measured split concerns exactly one stream in this fixture. It supplies no upper bound for other schedules, real failures or unresponsive writers.'],
    formal_approved_resources=a['formal_approved_resources'],formal_native_starts=0,formal_native_remaining=1,
    role_starts=0,automatic_retries=0,ordinary_remaining=0,protected_writes=0,formal_dispatch_allowed=False,
    actual_formal_overrun='UNKNOWN')
target=HERE/'independent.json'
create(target,encode(report))
print(make(target),normal_pipes,report['clock_ns'])
