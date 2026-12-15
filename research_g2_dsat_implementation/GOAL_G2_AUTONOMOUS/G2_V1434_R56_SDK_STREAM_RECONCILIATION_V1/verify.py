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

from collections import Counter
audit27=checked(d(1427)/'independent.json','499d6d1cf26580fed92d2c81d686c27a88bb778ee2023add7436845a3cad83bc')
r27=doc(audit27)
m28=checked(d(1428)/'actual/outside.actual.json','56c1ce2e5118ef7cd8b4f31c6d247a5e2fc65308d1a07ec5ff6d6ab07755b347')
o=doc(m28)
t=doc(o['terminal'])
intent=doc(o['intent'])
birth=doc(t['birth'])
joint=doc(o['joint'])
offer,obs=map(json.loads,read(t['stdout']).splitlines())
data=doc(obs['request']['cfg'])
held=doc(o['originals'])
pts=list(zip(data['selected'],obs['compared'],strict=True))
staged=d(1337)/'STAGED'

buildref=acc('r56_V1336')['candidate']
build=doc(buildref)
profile_ref=acc("r56_V1378")['catalogue']
prof=doc(profile_ref)
target=Path(build['files'][0]['future_path']).parent

m29=checked(d(1429)/'classified.json','0c94375bb9cb464240ea81dfac14ca298a2f396734b134402d8fff0fe7ba16ee')
r29=doc(m29)
assert r29['actual']==m28 and r29['previous']==audit27
seed=doc(current['seed'])
reader_term=doc(seed['prior_slot_proof'])
rootpath=staged/'root_provider.py'

m30=checked(d(1430)/'actual/outside.actual.json','242cc99c6192120948c4e431a010d8f87c15371afa3ba49c16883bfd0c0664ff')
out=doc(m30)
term=doc(out['terminal'])
intro=doc(out['intent'])
when=doc(term['birth'])
handshake=doc(out['joint'])
offer2,sites=map(json.loads,read(term['stdout']).splitlines())
config=doc(sites['request']['cfg'])
parts=sites['entries']
priorTree=acc('r56_V1310')
priorSite=acc('r56_V1336')

m31=checked(d(1431)/'reconciliation.json','42172a4fff8a41429869fbdec88983fb5c75d836bf1c1e37368197d1642edadc')
r31=doc(m31)
assert r31['source']==m30 and r31['anchor']==ledger and r31['incremental_requests']==374298
core=config['core']

m32=checked(d(1432)/'profile.json','8607a0aa28016db3a05784026d8ea3447ca0dffb5931f3cc6a26decc62d11e6d')
r32=doc(m32)
m33=checked(d(1433)/'actual/outside.actual.json','2e42073dcd25662ee47e2046130f35a7e27553f607b221455acb4b5b6bfc9126')
r33=doc(m33)
frozen=doc(r33['intent'])
bundle=doc(r33['config'])
active=doc(r33['common'])
pins=doc(r33['held_records'])
channel={k:doc(t)for k,t in r33['terminals'].items()}
answers={k:json.loads(read(t['stdout']).splitlines()[1]) for k,t in channel.items()}

import zlib
def canonical(x):return json.dumps(x,sort_keys=True,ensure_ascii=True,separators=(',',':')).encode('ascii')
assert r33['anchor']==r32['anchor']==frozen['anchor']==ledger and frozen['frozen']==m32 and r32['origin']==m31
assert r33['state']=='THREE_ORDINARY_SDK_DATA_REPLIES_TERMINAL'
assert frozen['owner']['sha256']=='74bbd63c6677a2d985c4b0c78b9ebc8f8786f5d1c3b94b10e07ec0d8e6d552c4'
assert frozen['reader']['sha256']=='e662b430f021c04e839beabd068aa2234c8b1fbc48277a6cfa03de7801762edb'
assert frozen['scope']==r32['scope'] and frozen['ordinary_each']==1 and frozen['children']==3
assert not r33['automatic_retries'] and not r33['ordinary_remaining'] and not r33['protected_writes']
assert not r33['role_starts'] and not r33['formal_dispatch_allowed'] and not r33['formal_R56_starts']
assert not bundle['approved'] and bundle['data_only'] and not bundle['formal_credit'] and not frozen['role_starts']
assert bundle['reader']==r32['reader'] and bundle['core']==r32['expected']==core and r32['prior']==cfg['source_batch']
assert bundle['stream']==r32['stream'] and len(r32['refusals'])==16
assert r32['reader']['bytes']==r32['prior']['bytes']+2451
assert read(r32['reader']).startswith(read(r32['prior']))
assert all(not r32[k] for k in ['approved','formal_dispatch_allowed','formal_credit','role_starts'])
mapping={x['path']:x for x in pins}
assert len(mapping)==len({x['identity']for x in pins})==r33['held']==r33['released']==active['checked']==126
assert pins[:114]==doc(out['originals'])[:114]
for x in pins:
    p=Path(x['path'])
    assert p.resolve()==p and p.stat().st_nlink==x['links'] and p.stat().st_mtime_ns==x['mtime']
    b=p.read_bytes()
    assert len(b)==x['bytes'] and digest(b)==x['sha256'] and x['body_and_EOF_requested']==len(b)+1
for x in [r32['stream'],core,r32['reader'],m31,frozen['reader'],frozen['source_controller'],frozen['owner'],bundle['abi']]:
    entry=mapping[x['path']]
    assert all(entry[k]==v for k,v in x.items()if k in ('bytes','identity','sha256'))
raw=read(core);blob=read(r32['stream'])
assert len(blob)==43029 and len(raw)==187148
decompress=zlib.decompressobj()
joined=decompress.decompress(blob,len(raw)+1)
assert joined==raw and decompress.eof and not decompress.unused_data and not decompress.unconsumed_tail
participants={'ROOT','H','L'}
assert set(channel)==set(answers)==set(active['holders'])==set(active['ready'])==set(active['release'])==participants
proofs={k:digest(canonical(v['proof_body']))for k,v in answers.items()}
assert len(set(proofs.values()))==3 and len({x['original']['pid']for x in channel.values()})==3
earliest=min(terminal['at']for terminal in channel.values())
assert frozen['begin']<r33['ready']<=active['begin']<active['end']<earliest<=r33['final_recheck']<r33['closed_at']<frozen['end']
summary={}
for role,terminal in channel.items():
    assert terminal['exit']==0 and terminal['closed'] and terminal['at']<frozen['end'] and not (set(r33)&{'cutoff','terminal_cutoff'}) and all(terminal['eof'].values())
    assert not read(terminal['stderr']) and terminal['stdout']['bytes']<=262144
    birth=doc(terminal['birth'])
    start=birth['original'];question=birth['request'];end=terminal['original']
    assert start==active['holders'][role]['original']=={**end,'exited':'0'} and int(end['created'])<int(end['exited'])
    assert birth['intent']==r33['intent'] and question['config']==r33['config'] and question['role']==role
    assert question['process']==dict(holder=frozen['holder'],recipient={k:end[k]for k in ('pid','created')})
    tag=digest(canonical([role,r33['config']['sha256'],question['process'],frozen['end']]))
    assert question['ticket']==tag and question['end']==frozen['end']
    sig,report=map(json.loads,read(terminal['stdout']).splitlines())
    assert sig==active['ready'][role] and report==answers[role] and report['status']=='DATA_VERIFIED_ONLY'
    assert sig['state']=='BODIES_VERIFIED_ORIGINALS_HELD' and sig['ticket']==tag and sig['proof']==proofs[role]
    assert sig['process']==question['process'] and report['release']==active['release'][role]
    assert report['release']==dict(role=role,ticket=tag,members=proofs,observed=active['end'],data_release_only=True)
    assert report['start']<sig['at']<=active['begin']<=active['holders'][role]['at']<=active['end']<report['at']<terminal['at']
    assert r33['inputs'][role]==len(canonical(question))+1 and r33['release'][role]==len(canonical(report['release']))+1
    key=report['proof_body']
    assert key['ticket']==tag and key['ref']==core and key['artifact']==r32['stream']
    assert key['logical']==len(raw) and key['sha']==digest(raw) and key['identity']==core['identity']
    assert key['profile']==r32['decode'] and key['profile']['stream_end']
    assert key['pinned']==(core if role=='ROOT'else None)
    assert report['original_sdk_read']==(sites['sdk_requested']if role=='ROOT'else 0)
    assert report['original_charges']==(sites['charges']if role=='ROOT'else[])
    assert not report['live'] and not report['role_starts'] and not report['formal_credit']
    cost=report['cost']
    assert cost['opened']==cost['closed']==2 and cost['identity_calls']==14
    assert cost['metadata']==14*24 and cost['body_calls']==1 and cost['body_requests']==len(blob)+1
    assert cost['body_returns']==len(blob)
    assert cost['source_items']==cost['logical_hashed']==0  # packed() wrapper not used
    actions=report['extra_path']
    assert len(actions)==(0 if role=='ROOT'else 3) and all(s['site']=='lstat'and s['ok']for s in actions)
    count=sum(cost[k] for k in ('lstat','opened','closed','identity_calls','body_calls'))+len(actions)
    assert count==report['selected_calls'] and count==(28 if role=='ROOT'else 31)
    assert all(mapping[p]['bytes']+1==v for p,v in report['checks'])
    summary[role]=dict(original=end,terminal=terminal['at'],stdout=terminal['stdout'],stderr=terminal['stderr'],exit=0,eof=True,
        claim=key['sha'],verified_bytes=key['logical'],new_body=cost['body_requests'],new_metadata=cost['metadata'],
        new_calls=count,unchanged_read=report['original_sdk_read'],unchanged_calls=report['original_sdk_calls'],
        helper_requests=sum(v for path,v in report['checks']),queues_received=r33['inputs'][role]+r33['release'][role],
        ordinary_working_peak=active['holders'][role]['peak']['working_set_peak'])

direct=sum(x['counter']['read_bytes']for x in parts.values())
data_requests=sum(x['new_body']+x['new_metadata'] for x in summary.values())
added_stream=mapping[r32['stream']['path']]['body_and_EOF_requested']
change=direct-data_requests-added_stream
prior_calls=sum(x['counter']['calls']for x in parts.values())
call_delta=sum(x['selected_calls'] for x in answers.values())-prior_calls
assert (direct,data_requests,added_stream,change,call_delta)==(561447,130098,43030,388319,70)
controller=sum(x['body_and_EOF_requested']for x in pins)
other_helpers=sum(x['helper_requests'] for x in summary.values())
raw_count=sum(x['stdout']['bytes']+x['stderr']['bytes']for x in channel.values())
independent=sum(x['unchanged_read'] for x in summary.values())
assert independent==187443
# The owner charge includes the new stream already. Do not add it twice.
amounts=dict(direct_constructor_reads=direct,independent_root_requested=independent,
  new_three_including_channel_metadata=data_requests,extra_parent_stream=added_stream,
  difference_if_replacing_only_three_reads=change,site_calls_before=prior_calls,site_calls_after=prior_calls+call_delta,
  observed_outer_file_reads=controller,observed_helpers=other_helpers,raw_control_bytes_returned=raw_count,
  three_input_and_release_received=sum(x['queues_received']for x in summary.values()),
  observed_selected_file_requests=controller+other_helpers+data_requests+independent,
  scope='Holder, three helper read lists, decoder stream+metadata and independent SDK direct reads only. No implicit script or unlimited stream reads priced as exact.')
# Compare gross change, all new decoder reads and config, then separate same-size framing allowances.
code=4*(r32['reader']['bytes']+1)
controls=4*(r33['config']['bytes']+1)
handshake_allowance=9*4097
scenarios={}
for name,values in r31['scenarios'].items():
    old=values['with_two_SDK_reads']
    new=old-change
    add=new+code+controls
    with_pipes=add+handshake_allowance
    retained=with_pipes+direct
    scenarios[name]=dict(baseline=old,without_new_helpers=new,if_program_and_configuration_added=add,
        with_selected_handshake_requests=with_pipes,margin_at_32MiB=33554432-with_pipes,
        if_all_three_direct_reads_remain=retained,margin_when_both=33554432-retained,
        if_preparation_in_same_window=with_pipes+r32['source_request_on_encode'],
        margin_if_earlier_descriptor_projection=33554432-with_pipes+243984)
for label,qty in [('code',code),('controls',controls),('read allowances',handshake_allowance)]:
    assert qty>0
assert code+controls+handshake_allowance==110777
assert scenarios['hypothetical_grouped_endpoint']['margin_at_32MiB']==-7696
assert scenarios['direct_full_ROOT_without_group']['margin_at_32MiB']==-984901
assert scenarios['full_validation_plus_group_and_endpoint']['margin_at_32MiB']==-1440961
inventory=[make(p)for n in (1432,1433)for p in sorted(d(n).rglob('*'))if p.is_file()]
assert len(inventory)==25

record=dict(schema='g2-v1434-sdk-data-window/1',anchor=ledger,source=m33,setup=m32,previous=m31,
   program=make(Path(__file__)),state='THREE_ORDINARY_DATA_POSITIONS_SAME_BODY_AND_ROOT_FULL_FILE',inventory=inventory,
   held=len(pins),released=r33['released'],window_ns=active['end']-active['begin'],elapsed_ns=r33['closed_at']-frozen['begin'],
   records=summary,charges=amounts,scenarios=scenarios,selected_additional=dict(four_program_requests=code,four_control_requests=controls,
   nine_input_frame_ceilings=handshake_allowance),limits=[
    'Measured three ordinary readers using ROOT H L as data positions only. All independent artifacts and terminal handles were checked. Raw SDK was never executed by these methods. No authority gate was opened.',
    'Window.packed aggregate counters were not used by these readers. Evidence of 187148 logical bytes comes from decoder completion, digest, original length expression and independent decoding. All explicit file metadata and data calls remain charged.',
    'Initial control phase: source read 187149 and encoded body write 43029. This is outside the three-receiver time window. No claim that all prep, holder, script, control, memory and exit charges fit.',
    'The margin uses four additional decoder and control file reads and nine selected receive requests for the three data handshakes. The diagnostic reader program, overlaid policy, all implicit reads, tail output and correctness of the whole deployment still need separate evidence.',
    'Preserve the independent ROOT pin. If body reads at all three initializer sites remain mandatory there is zero replacement credit. Full descriptor, actor, role and lifecycle requirements remain in force.'],
   formal_approved_resources=a['formal_approved_resources'],formal_native_starts=0,formal_native_remaining=1,
   formal_R56_starts=0,formal_dispatch_allowed=False,ordinary_remaining=0,automatic_retries=0,formal_credit=0,protected_writes=0,actual_formal_overrun='UNKNOWN')
create(HERE/'independent.json',encode(record))
print(make(HERE/'independent.json'),len(inventory),amounts,scenarios['hypothetical_grouped_endpoint'])
