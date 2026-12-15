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
ledger=checked(ROOT/"G2_V1420_PARTIAL_LEDGER_V1.json","918ea82ca61d1e296a5adab61458eae06054b4779ea7eb53c0f3d17e53986655")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1420'
assert prior['acceptance']['sha256']=='e5687ae688384f7991a9a1e02635a2a2b63e4e0f768b1d805dd0aa1e8909086d'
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
order=acc('native_V1342')
content=acc('native_V1347')
fields=acc('native_V1351')
requests=acc('native_V1362')
pairs=acc('native_V1363')

z=doc(order['installed_floor'])
decision=doc(z['decision'])
request=doc(z['request'])
plan=doc(z['policy'])
comparison=doc(z['comparison'])

vx=doc(doc(doc(comparison['reference'])['reference'])['baseline'])
build=doc(a['native_issuer_trace_guard_successor']['native_same_build'])
srcs=vx['sources'] if type(vx['sources'])is list else list(vx['sources'].values())
keeperref,=[y for y in srcs if y['path'].endswith('.h')]
kh=read(keeperref).decode()

snap={str(Path(it['candidate']['path']).relative_to(d(971)/'CANDIDATE')).replace(chr(92),'/'):it['candidate']for it in build['staged_sources']}
def native(k):return read(snap[k]).decode()
slots=doc(srcs[4])['conditional_current_build_account']['existing_native_fixed_slots']

p=read(z['installed']['P']).decode()
block=acc('native_V1367')
sync=doc(block['independent'])

reference=doc(block['input_data'])
assert sync['fixture']==block['input_data'] and reference['reader']==z['installed']['P']
run6=doc(requests['source'])
normal=doc(pairs['normal'])
causal=doc(pairs['causal'])
assert pairs['base']==causal['without_extra_positive_reads'] and pairs['ordered_upper']==causal['causal_upper']
assert normal['P14']==causal['P14']==z['installed']['P']
assert run6['manager']==z['installed']['Manager'] and run6['binder']==z['installed']['Binder']
assert run6['selected']['installed_manager_with_ack']==z['manager']['mandatory']+1==1089537
assert run6['selected']['ceiling']==order['contract']['global_limit']==2097152
assert decision['CC01_USER_DECISION']=='APPROVE' and decision['original_lossless_obligations_preserved']
def extract(vector):
    whole=read(vector['data'])
    result={}
    pos=0
    for k,d in vector['slots'].items():
        assert pos==d['offset']
        result[k]=whole[pos:pos+d['bytes']]
        pos+=d['bytes']
        assert digest(result[k])==d['sha256']
    assert pos==len(whole)
    return result

m21=checked(d(1421)/'paired.json','87ce060e6b80465379d5cdcddfeb83460d5a0f839a1fd7be10f25ae87afd7f6e')
paired=doc(m21)
assert paired['anchor']==ledger and paired['inputs']==block['input_data']
gg=paired['groups']

m22=checked(d(1422)/'frontier.json','f31b677e54a99e71f2f2f102b6e8cccdf402b3f420e85327c0dd2d8197812018')
frontier=doc(m22)
obsref=acc('native_V1306')['independent']
ob=doc(obsref)
price1352=doc(fields['independent'])

import re
m23=checked(d(1423)/'joint.json','10a734eb1451b0977e605e4159061d672ba0665106915e68dfb06b147545d40e')
j=doc(m23)
assert j['anchor']==ledger and j['input']==m22 and j['pricing']==fields['independent']
paper=checked(HERE/'G2_NATIVE_MANAGER_P14_V33.md','cdaa08058132b41b39cabec0490a7ecd649a1f33348e86d67c157936fe4c4607')
text=read(paper).decode()
previous=a['thesis_V1419_R47_two_streams']['paper']
refs=dict(V1364=pairs['causal'],V1368=block['independent'],V1421=m21,V1422=m22,V1423=m23,
     installed=j['manager_and_driver'],predecessor=frontier['prior'],observer=obsref,other=fields['independent'])
checks=dict(data=paired['program'],prices=frontier['program'],owners=j['program'],bound1=paired['scope'],bound2=frontier['scope'],
   projection=paired['inputs'],version=paired['normal'],keeper=j['keeper_slots'],approval=z['decision'],route=z['policy'])
for i,x in enumerate(j['actual_inputs']):checks['live_file_'+str(i)]=x
for x in (previous,*checks.values(),*refs.values()):read(x)
links=re.findall(r'\]\((\.\./[^)]+)\)',text)
assert len(links)==6
for url,y in zip(links,[previous,pairs['causal'],block['independent'],m21,m22,m23]):
    assert (HERE/url).resolve()==Path(y['path']) and (HERE/url).read_bytes()==read(y)
for tag,entry in gg.items():
    for k in ('input','failure_stdout','failure_stderr'):read(entry[k])
    assert entry['hash_matches_after_reconstruction']==8 and entry['after_receipt_status']=='UNKNOWN'
    assert f" | {entry['model_ledger']:,} | {entry['data_ledger']:,} | 34,049 |"in text
    row=frontier['per_input'][tag]
    assert f" | {row['seven_positive_caps']:,} | {row['omit_S_peers_controls']:,} | {row['relaxed_gap']:,} | {row['zero_S_gap']:,} |"in text
    assert all(x['one_less']=='CAPACITY_REJECTED'for x in row['tests'])
assert frontier['per_input']['corner']['tests'][-1]['allocation']=='PAYLOAD_ALLOCATION'
for k in ('P_and_peers','S_draft','room_before_observer_manager','room_if_observer_zero_with_selected_manager',
    'joint_if_both_sensitivities','gap_if_both_sensitivities','S_example_from_three_selected_slots','if_S_only_three_selected_slots_gap'):
    assert f"{j['branches']['captured'][k]:,}"in text
assert all(x['formal_approved_resources']==a['formal_approved_resources'] and not x['formal_dispatch_allowed'] and not x['formal_native_starts'] for x in (paired,frontier,j))
record=dict(schema='g2-v1424-native-r6-pricing/1',anchor=ledger,refs=refs,checkers=checks,previous=previous,verifier=make(Path(__file__)),paper=paper,links=len(links),
   scope='Two historical P14 width sets and disjoint manager, S and observer reservations. Counterfactual allocation tests. No production overrun inferred.',
   formal_native_starts=0,formal_native_remaining=1,formal_dispatch_allowed=False,goal_complete=False)
create(HERE/'evidence_index.json',encode(record))
print(make(HERE/'evidence_index.json'),len(links),len(checks))
