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

assert frontier['anchor']==ledger and frontier['baseline']==m21
assert price1352['formal_native_starts']==0 and not price1352['formal_dispatch_allowed']
# Confirm the former widths remain available as a pricing scenario.
driver=read(plan['driver']).decode()
observer=read(z['installed']['Observer']).decode()
sdk=ob['inputs']['WindowsHostSDK']
assert len([s for s in plan['runtime_sources'] if s['sha256']==sdk['sha256']])==1
assert '"write_bytes": 16 << 10' in read(sdk).decode()
assert read(ob['inputs']['PositiveDriver']).decode().replace(ob['inputs']['Observer']['sha256'],z['installed']['Observer']['sha256'])==driver
assert "len(raw)<=32768,'DRIVER_RECORD_CAP'" in driver
assert all(b in observer for b in ("'unknown_retained.json':32768", "'observer.unknown.json':32768",
    'EventCapture(self.api,pout,16384','EventCapture(self.api,perr,8192',"len(expected)<=8192,'BIRTH_RECEIPT_CAPACITY'"))
assert ob['inputs']['Observer']['sha256']!=z['installed']['Observer']['sha256']
assert sum(ob['scoped_files'].values())==ob['R6_file_writes']==comparison['observer_file_envelope']==262144
assert ob['R6_file_and_pipe_guards']==262144+3*4095+3*8192==299005
old=ob['R6_file_and_pipe_guards']+ob['observer_sdk_holdback']
assert old==315389
M=frontier['selected_manager']
estimate=price1352['local']+1
assert estimate==113287
S=normal['draft_S_in_P']
assert S==775000
global_limit=frontier['selected_global']
cases={}
for tag,data in frontier['per_input'].items():
    group=data['P_before_S']+data['peer_total']
    remaining=global_limit-group-S
    assert data['residual_manager_if_S_775000']==remaining
    after_obs=remaining-old
    holder=slots['supervisor_receipt.json']+slots['supervisor_receipt.json.readback.json']+slots['outer_stderr.raw']
    assert holder==672029
    cases[tag]=dict(P_and_peers=group,S_draft=S,room_before_observer_manager=remaining,
        room_if_manager_zero_with_observer=after_obs,room_if_observer_zero_with_selected_manager=remaining-estimate,
        joint_if_both_sensitivities=group+S+old+estimate,
        gap_if_both_sensitivities=estimate-after_obs,max_S_with_both=global_limit-group-old-estimate,
        S_example_from_three_selected_slots=holder,if_S_only_three_selected_slots_gap=group+old+estimate+holder-global_limit,
        gap_with_installed_manager_and_observer=M-after_obs)
assert cases['captured']['room_if_manager_zero_with_observer']==-138790
assert cases['captured']['gap_if_both_sensitivities']==252077
assert cases['captured']['max_S_with_both']==522923
assert cases['captured']['if_S_only_three_selected_slots_gap']==149106
assert cases['corner']['room_before_observer_manager']==-326650
result=dict(schema='g2-v1423-r6-disjoint/1',anchor=ledger,program=make(Path(__file__)),input=m22,pricing=fields['independent'],
   observer_reference=obsref,keeper_slots=srcs[4],manager_and_driver=order['installed_floor'],route=z['policy'],
   actual_inputs=[z['installed']['P'],run6['binder'],z['installed']['Observer'],plan['driver'],sdk],
   older_observer=ob['inputs']['Observer'],selected_observer_terms=dict(files=262144,transport=36861,sdk_once=16384,selected_total=old),
   previous_manager=M,conditional_manager=estimate,global_joint=global_limit,branches=cases,
   limits=['The installed Observer source differs from V1307. Its file ceiling remains the selected V1321 scenario. Control ceilings are inherited assumptions. The SDK holdback is an allocation, not an observed write.',
     '113287 is the V1352 local width projection plus an ACK, neither installed nor asserted sufficient. 672029 is an alternative for S using three named widths, not an irreversible minimum. No formal R7 capacity is added to R6.',
     'The pooled comparison assumes disjoint write reservations. This numerical exercise does not assert that a full run can reach all maxima. Current 128000-byte model widths do not certify an admitted credential or source.'],
   formal_approved_resources=a['formal_approved_resources'],formal_dispatch_allowed=False,formal_native_starts=0,
   formal_native_remaining=1,role_starts=0,protected_writes=0,actual_formal_overrun='UNKNOWN')
create(HERE/'joint.json',encode(result))
print(make(HERE/'joint.json'),cases)
