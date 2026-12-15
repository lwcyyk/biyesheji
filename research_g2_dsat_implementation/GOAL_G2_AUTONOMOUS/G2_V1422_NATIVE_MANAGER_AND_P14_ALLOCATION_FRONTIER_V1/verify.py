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

from types import SimpleNamespace as NS
pt=ast.parse(p)
bs=read(run6['binder']).decode()
bt=ast.parse(bs)
def values(tree,fields):
    return [n for n in tree.body if isinstance(n,ast.Assign) and getattr(n.targets[0],'id',None) in fields]
def load(nodes,env):
    exec(compile(ast.Module(nodes,type_ignores=[]),'<pinned budget expressions>','exec'),env)
    return NS(**env)
b=load([pick(bt,k)for k in ('require','local_retention','require_manager_receipt_reservation')]+
       values(bt,{'MANAGER_TERMINAL_RECORD_CAP','MANAGER_RAW_STREAM_RESERVE'}),{})
M=b.MANAGER_RAW_STREAM_RESERVE+2*b.MANAGER_TERMINAL_RECORD_CAP
ceiling=run6['selected']['ceiling']
assert M+1==1089537
def test_manager(pay):
    row={'R2':{'owners':{'manager':{'write_bytes':pay}}},'R7':{'retained_bytes':M}}
    try:b.require_manager_receipt_reservation({'manager_limits':row,'r7_manager_unknown_reserve_bytes':b.MANAGER_TERMINAL_RECORD_CAP})
    except ValueError as e:return str(e)
    return 'RECEIPT_TERM_ONLY'
assert test_manager(M)=='LATE_PLAN_MANAGER_RECEIPT_WRITE_RESERVE' and test_manager(M+1)=='RECEIPT_TERM_ONLY'
rules=load([pick(pt,k)for k in ('Refusal','need','canonical','p_control_wire_reservation')]+values(pt,{'PYTHON'}),
           dict(sys=NS(version='v'*normal['assumed_version_escaped']),json=json))
draft=doc(normal['policy'])
assert draft['approved']==False
control=rules.p_control_wire_reservation(dict(platform=draft['platform']),NS(role='P',limits=dict(control=4)))
assert control==normal['pipe_P_reservation']==3968
profile=json.loads(decision['review_object']['CC01_verbatim'])['profile_core']
limit_profile=dict(A_package_envelope_proposal=profile['A_package_envelope_proposal'],
    global_evidence_bytes_unchanged=profile['global_evidence_bytes_unchanged'],inline_A_slice_proposal=profile['inline_A_slice_proposal'])
assert limit_profile['global_evidence_bytes_unchanged']==ceiling
assert profile['raw_pair_max_bytes']==128000 and normal['base_context']==788
fragment=[x for x in pick(pt,'controller').body if 1534<=x.lineno<=1556]
assert fragment[0].lineno==1534 and fragment[-1].end_lineno==1556
names={part.func.id for n in fragment for part in ast.walk(n) if isinstance(part,ast.Call) and isinstance(part.func,ast.Name)}
assert names=={'min','sum','need','p_control_wire_reservation'}
subset=compile(ast.Module(fragment,type_ignores=[]),'<P14 price only 1534-1556>','exec')
key='SOURCE_AND_PLATFORM_LOCK.json'
def gate(caps,peers,S,pair,paid,allowance):
    all_roles={**peers,'P':allowance}
    meter=NS(role='P',limits=dict(control=4,payload=allowance-S),used=dict(payload=paid))
    # A memory-only projection of two rows. No complete policy or authorization constructed.
    p_part=dict(platform=draft['platform'],resources=[None]*5+[
        {'approved_limit':dict(per_role=all_roles,joint_payload_bytes=ceiling)},
        {'approved_limit':{'failure_reserve_bytes':1}}])
    namespace=dict(policy=p_part,need=rules.need,p_control_wire_reservation=rules.p_control_wire_reservation,
         profile=limit_profile,context_bytes=788,raw_pair_bytes=pair,metadata_limit=4096,meter=meter,
         lock_name=key,writer=NS(caps=caps,prefix=dict(unknown=0,confirmed=paid)))
    try:exec(subset,namespace)
    except rules.Refusal as exc:return str(exc)
    return 'SELECTED_INNER_ARITHMETIC_ONLY'
joint_stmt,=[n for n in pick(pt,'validate_limits').body if n.lineno==375]
assert joint_stmt.end_lineno==379
joint_expr=compile(ast.Module([joint_stmt],type_ignores=[]),'<P14 375-379 only>','exec')
def joint_gate(roles):
    try:exec(joint_expr,dict(need=rules.need,ROLES=('P','H_s','L_s','W_s'),
        limits=[None]*5+[dict(per_role=roles,joint_payload_bytes=ceiling)]))
    except rules.Refusal as exc:return str(exc)
    return 'SELECTED_ALLOCATION_ONLY'
rows={}
for tag,shape in [('captured',pairs['base']),('corner',pairs['ordered_upper'])]:
    record=gg[tag]
    parts=extract(reference['vectors'][tag])
    assert len(parts[key])==256788 and len(parts['stderr.raw'])==0
    caps={k:max(1,len(parts[k])) for k in reference['order']}
    other=sum(caps.values())-caps[key]
    assert other==record['seven']+1
    peers={k:v for k,v in shape['writes'].items()if k!='P'}
    required=other+256788+control
    assert len(peers)==3 and sum(peers.values())>0
    tests=[]
    for s_fee in (0,normal['draft_S_in_P']):
        for paid in (0,1,4096,caps['NATIVE_CALL_WITNESS.jsonl']-1):
            at=gate(caps,peers,s_fee,128000,paid,required+s_fee)
            below=gate(caps,peers,s_fee,128000,paid,required+s_fee-1)
            # The controller's comparison uses the net meter. Whole-role allocation
            # is checked separately before the controller, including the reserved S.
            total_gate=joint_gate({**peers,'P':required+s_fee})
            assert at=='SELECTED_INNER_ARITHMETIC_ONLY' and below=='CAPACITY_REJECTED'
            assert total_gate==('SELECTED_ALLOCATION_ONLY' if required+s_fee+sum(peers.values())<=ceiling else 'PAYLOAD_ALLOCATION')
            tests.append(dict(S=s_fee,paid=paid,threshold=required+s_fee,at=at,one_less=below,allocation=total_gate))
    loose=other+256788+(M+1)
    omit_all=required+(M+1)
    peer_total=sum(peers.values())
    join=omit_all+peer_total
    max_pair=(ceiling-(M+1)-peer_total-other-control-788)//2
    if max_pair>=0:
        room=ceiling-M-1-peer_total
        assert 0<=max_pair<128000 and gate(caps,peers,0,max_pair,0,room)=='SELECTED_INNER_ARITHMETIC_ONLY'
        assert gate(caps,peers,0,max_pair+1,0,room)=='CAPACITY_REJECTED'
    else:assert gate(caps,peers,0,0,0,ceiling-M-1-peer_total)=='CAPACITY_REJECTED'
    rows[tag]=dict(seven_positive_caps=other,inline=256788,P_controls=control,P_before_S=required,
        omit_S_peers_controls=loose,relaxed_gap=loose-ceiling,no_peers_with_controls=omit_all,control_case_gap=omit_all-ceiling,
        peer_total=peer_total,zero_S_with_peers=join,zero_S_gap=join-ceiling,
        if_S_775000=join+775000,if_S_gap=join+775000-ceiling,
        max_pair_if_other_slots_unchanged_and_S_zero=max_pair if max_pair>=0 else None,
        residual_manager_if_S_775000=ceiling-required-peer_total-775000,tests=tests)

scope=checked(HERE/'SCOPE.md','b281cead312fd4e530c3c2b9c9cbbcf079eb9f2231cb6ad162561e7597d8bf10')
assert rows['captured']['max_pair_if_other_slots_unchanged_and_S_zero']==59031
assert rows['captured']['relaxed_gap']==31860 and rows['corner']['relaxed_gap']==443240
assert all(row['zero_S_gap']>0 for row in rows.values())
conclusion=dict(schema='g2-v1422-joint-r6-window/1',anchor=ledger,scope=scope,program=make(Path(__file__)),
    baseline=m21,installed=order['installed_floor'],prior=requests['source'],cc01=z['decision'],P=z['installed']['P'],
    binder=run6['binder'],original_policy=normal['policy'],profile=profile['profile_id'],
    selected_global=ceiling,selected_manager=M+1,local_manager_only=test_manager(M+1),minus_one=test_manager(M),
    per_input=rows,rule_lines=dict(gross_owner=[375,379],net_meter=[439,444],control=[1487,1502],net_capacity=[1534,1556]),
    limitations=['Only the selected seven per-artifact reservations, a 128000-byte profile pair and a 788-byte empty context. These are conditional widths from previous model fixtures, not demonstrated minimal production widths.',
       'All comparisons assume a joint additive budget for disjoint manager and P14 write reservations. No R7 buffer double counted as R6. Count the S allocation inside P once. The one-byte empty stderr artifact minimum is an allocation, not a write.',
       'Controller and upstream limits tested in isolation from the pinned arithmetic. Passing just one expression is insufficient for admission. The variable-pair sensitivity holds other widths fixed and is not a proposal to shrink the CC01 profile.',
       'Exploratory calculation was corrected to separate the gross preliminary check from the net controller check. No observer or candidate process executed. Historical UNKNOWN retained.'],
    formal_native_starts=0,formal_native_remaining=1,formal_dispatch_allowed=False,formal_approved_resources=a['formal_approved_resources'],
    new_role_starts=0,protected_writes=0,actual_formal_overrun='UNKNOWN')
create(HERE/'frontier.json',encode(conclusion))
print(make(HERE/'frontier.json'))
