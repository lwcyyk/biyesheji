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
ledger=checked(ROOT/"G2_V1249_PARTIAL_LEDGER_V1.json","c9c6c1f9361a3b7b97b2df578d45566cc3b91c7b27b37fa1d77854716b528982")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1249'
assert prior['acceptance']['sha256']=='d5757676e91322c30e471ac3a35722e2f6bb0a2ea65b06a1b923b5a378ed4400'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

import ast
if not __debug__:raise RuntimeError('assertions required')
basis=a['native_V1193_to_V1195_quiet_and_full_fragment']['readback']
state=doc(basis)
clock=doc(state['original_clock_basis'])
references=clock['references']
route=doc(references['route'])
components=route['selected_components']
names=('WindowsHostSDK','StartupPeerLane','AuthorityReferenceChannel')
sources={k:components[k] for k in names}
for k,row in sources.items():
    assert row['sha256']==clock['code_sha256'][k]
    read(row)
widths=doc(references['frames'])['measured_frame_table'][:2]
assert [x['response_body_bytes'] for x in widths]==[828,697]
lengths={'startup':4096,'observer':828,'issuer':697}
profiles={'wide':(512,256,256),'bounded':(128,128,128)}
modes=('immediate','late','fragmented','empty','one_short')
measurement=checked(ROOT/'G2_V1250_NATIVE_STARTUP_AND_REGISTRATION_READ_COST_V1'/'actual'/'readers.actual.json','93721e78e16bda8c8744ef023ae0aed0f5c589038414a5a0092e279bcf6ecd48')
obs=doc(measurement)
intent=doc(obs['intent'])
assert obs['anchor']==intent['anchor']==ledger and intent['sources']==sources and intent['basis']==basis
assert intent['frames']==references['frames'] and intent['lengths']==lengths
assert intent['profiles']=={k:list(v) for k,v in profiles.items()} and intent['modes']==list(modes)
assert intent['source']['sha256']=='f2b923bded9b6b729181dfe66e19704dd5bb168febb6f7f523bf03cdcc10dd69'
read(intent['source']);read(intent['scope'])
assert obs['state']=='OBSERVED_LOCAL_STARTUP_AND_TWO_REGISTRATION_READERS_ONLY'
assert obs['role_starts']==obs['automatic_retries']==obs['ordinary_attempts_remaining']==0
assert obs['final']['live_handles']==obs['final']['process_starts']==0 and obs['final']['peak_handles']==2
assert obs['last_close_observed']<obs['work']<obs['hard'] and len(obs['cases'])==30

verified=checked(ROOT/'G2_V1251_NATIVE_READ_POLL_AND_CLOSURE_FRONTIER_V1'/'three_read_loops.json','0f31fda4a2ca59687fe5ffde3887bc069a41e9f9976555b9ac855abce5a2a858')
account=doc(verified)
assert account['anchor']==ledger and account['measurement']==measurement
current=account['reader']
assert current==a['native_V1237_to_V1239_return_notice']['worktree']
sample=doc(a['native_V1193_to_V1195_quiet_and_full_fragment']['integrated'])
shared_fixture=doc(sample['intent'])['source']
assert shared_fixture['sha256']=='e7f0682f74ad686d89d062a98ee1a418957ee3f7a3b5ef8b70f73ad7051ff7df'
read(shared_fixture)

joined=checked(ROOT/'G2_V1252_NATIVE_JOINT_CAPTURE_POLL_AND_ARCHIVE_V1'/'actual'/'joined.actual.json','d4cc3b2b3a47d0bf34e7f094198dfa973a6eee4143e06af57157424d06e8abdd')
batch=doc(joined)
claim=doc(batch['intent'])
assert batch['anchor']==claim['anchor']==ledger and claim['read_schedule']==verified
assert claim['components']==sources and claim['local']==current==batch['worktree_input'] and claim['helper']==shared_fixture
assert claim['code']['sha256']=='014f381c5649dc05ba0c4d6ea1637f3fd90b010e569497982a8c16c42e63fda3'
read(claim['code']);read(claim['scenario'])
for x in claim['baseline'].values():read(x)
assert batch['state']=='OBSERVED_ORDINARY_CONTROL_READS_RAW_CAPTURE_AND_TWO_FULL_RESERVES'
assert batch['role_starts']==batch['approved_values']==batch['ordinary_remaining']==batch['automatic_retries']==batch['protected_writes']==0
assert not batch['formal_dispatch_allowed'] and batch['formal_native_remaining']==1
readback=checked(ROOT/'G2_V1253_NATIVE_JOINT_METER_INDEPENDENT_READBACK_V1'/'joint_sdk.actual.json','9319125776c47657065e977b34282b24f7372b7988f382845b29317cd58a2c91')
cost=doc(readback)
assert cost['anchor']==ledger and cost['actual']==joined and cost['schedule']==verified
for row in cost['inventory']:read(row)

import struct
from types import SimpleNamespace as NS
from copy import deepcopy
fixed=a['native_V1150_current_console_draft_and_ordinary_source_window']['unapproved_base']
draft=doc(fixed)
assert draft['dispatch_enabled'] is False and draft['formal_approved_resources']==a['formal_approved_resources']
earlier=a['native_V1100_V1101_current_terminal_and_outer_reservations']['witness']
baseline=doc(earlier)
prior_controls=a['native_V1090_V1091_current_precreate_control_budget']['candidate_acceptance']
prior_widths=doc(prior_controls)['example_precreate_windows']
def subset(name,keep,env=None):
    namespace={'json':json,'Path':Path,'struct':struct} if env is None else env
    item=components[name]
    tree=ast.parse(read(item))
    nodes=[node for node in tree.body if getattr(node,'name',None) in keep or
        (isinstance(node,ast.Assign) and any(getattr(t,'id',None) in keep for t in node.targets))]
    assert len(nodes)==len(keep),name
    exec(compile(ast.Module(body=nodes,type_ignores=[]),item['path'],'exec'),namespace)
    return NS(**{k:namespace[k] for k in keep})
binder=subset('LateManagerPlan',{'require','PLAN_CAP','MANAGER_RAW_STREAM_RESERVE','MANAGER_TERMINAL_RECORD_CAP',
    'AUTHORITY_AND_MANAGER_KNOWN_OUTER_RESERVE','BH_NONLOCAL_GROUPS','local_retention','retention_proof','require_retention',
    'require_native_joint_bh','manager_precreate_receipt_widths','require_manager_precreate_receipt_reservation','require_manager_receipt_reservation'})
reg=subset('AuthorityRegistration',{'BIRTH_FIELDS','ACTION','ISSUER_ACTION','BOUND','ISSUER_BOUND','live_shape',
     'directory_shape','valid_witness_endpoint','valid_endpoint'})
sdk=subset('WindowsHostSDK',{'canonical','wire'})
def decimal_birth(k,pid):
    return dict(pid=pid,created=2**64-1,exited=0,in_job=False,image=components[k]['path'])
def blob(x):
    data=sdk.wire(x)
    assert int.from_bytes(data[:4],'little')==len(data)-4 and data[4:]==sdk.canonical(x) and data[-1:]==b'\n'
    return len(data)
max32,max64=2**32-1,2**64-1
endpoint=r'\\.\pipe\g2-native-authority-v670-'+'a'*32
witness_endpoint=r'\\.\pipe\g2-native-commit-v684-'+'b'*32
assert reg.valid_endpoint(endpoint) and reg.valid_witness_endpoint(witness_endpoint)
run=str(ROOT/'G2_NATIVE_FORMAL_ATTEMPT_999999')
assert run==doc(references['frames'])['case']['directory']
folder_ref=dict(path=run,identity='0'*48,descriptor_sha256='0'*64,ordinary_maximum=max32&~0xD0156)
assert reg.directory_shape(folder_ref)
for k in ('issuer','Entry','PythonInterpreter'):read(components[k])
births={label:decimal_birth(k,max32-i) for i,(label,k) in enumerate([
    ('authority','PythonInterpreter'),('observer','PythonInterpreter'),('issuer','issuer'),('entry','Entry'),('manager','PythonInterpreter')])}
assert all(reg.live_shape(z) for z in births.values())
# Only lengths of inert upper-width inputs are retained. No request is sent.
ack=blob({'action':'ack','value':dict(manager_birth=births['manager'],plan_sha256='0'*64)})
req1=dict(endpoint=endpoint,observer_handle=max64,observer_birth=births['observer'],directory_reference=folder_ref)
req2=dict(endpoint=witness_endpoint,issuer_handle=max64-1,issuer_birth=births['issuer'],observer_birth=births['observer'],
    entry_handle=max64-2,entry_birth=births['entry'])
resp1=dict(state=reg.BOUND,observer_birth=births['observer'],authority_birth=births['authority'],endpoint=endpoint,directory_reference=folder_ref)
resp2=dict(state=reg.ISSUER_BOUND,issuer_birth=births['issuer'],entry_birth=births['entry'],authority_birth=births['authority'],endpoint=witness_endpoint)
frames=[]
for i,(action,val,reply) in enumerate([(reg.ACTION,req1,resp1),(reg.ISSUER_ACTION,req2,resp2)],1):
    req=blob(dict(sequence=i,action=action,value=val))
    rep=blob(dict(sequence=i,action=action,status='CONFIRMED',value=reply))
    frames.append(dict(phase=action,request_frame_bytes=req,response_body_bytes=rep-4,response_frame_bytes=rep))
assert frames==widths
fixture={'driver':draft['driver'],'run_directory':run,'issuer_formal_contract':deepcopy(draft['issuer_formal_contract'])}
assert fixture['issuer_formal_contract']['formal_resources_approved'] is False and fixture['issuer_formal_contract']['state']=='PENDING_UNAPPROVED'
assert draft['driver']['sha256']==components['PositiveDriver']['sha256']
selected=binder.manager_precreate_receipt_widths(fixture,witness_endpoint)
contract='issuer_control_contract.json'
assert all(selected[k]==prior_widths[k] for k in selected if k!=contract)
# Treat any accepted contract up to the original 8192 byte guard. This is a capacity
# envelope only. The actual issuer structure cannot be inferred from such a value.
independent={**selected,contract:8192}
mock=deepcopy(fixture)
mock['issuer_formal_contract']['ordinary_width_only']=''
initial=binder.manager_precreate_receipt_widths(mock,witness_endpoint)[contract]
assert initial<8192
mock['issuer_formal_contract']['ordinary_width_only']='x'*(8192-initial)
assert binder.manager_precreate_receipt_widths(mock,witness_endpoint)==independent
auth_fields=('ManagerActivationReceiver','ManagerAuthorityEntry','StartupPeerLane','AuthorityReferenceChannel','AuthorityRegistration','LateManagerPlan','WindowsHostSDK','PythonInterpreter','issuer','Entry','PositiveDriver')
participating={k:components[k] for k in auth_fields}
texts={k:read(v).decode() for k,v in participating.items() if v['path'].endswith('.py')}
assert 'lane.api is api' in texts['ManagerActivationReceiver'] and 'self.lane.step("send", "ack"' in texts['ManagerActivationReceiver']
assert 'len(body).to_bytes(4, "little") + body' in texts['StartupPeerLane'] and 'FRAME_CAP = 4096' in texts['StartupPeerLane']
assert 'self.api.write(self.pipe, request)' in texts['AuthorityReferenceChannel'] and 'MAX_RECORD = 8192' in texts['WindowsHostSDK']
assert 'self.sdk, self.transport_api, self.pipe' in texts['ManagerAuthorityEntry']
assert 'len(request) <= self.maximum_request' in texts['AuthorityReferenceChannel']
assert 'api.write(ack_writer,b\'A\')' in read(current).decode()
assert len(read(components['WindowsHostSDK']))==187148
assert 'MANAGER_BOOTSTRAP_FIXED_READ_REQUESTS = 187150' in texts['LateManagerPlan']
assert 'len(line)+2<=1024' in read(current).decode()
assert 'contract_width <= 8192' in texts['LateManagerPlan']
cap=binder.MANAGER_TERMINAL_RECORD_CAP
raw_reserve=binder.MANAGER_RAW_STREAM_RESERVE
fixed_slots=baseline['six_nonlocal_groups_in_current_selected_cap_scenario']
assert raw_reserve==40960 and cap==524288
assert fixed_slots['authority_and_outer_records']==2*32768+max(cap+1,1024)
observer_local=baseline['selected_observer_local_retention_bytes']
assert observer_local==123875
def reject(name,func,code):
    try:func()
    except ValueError as e:assert str(e)==code,(name,e)
    else:raise AssertionError(name)
    return code
def check_example(plan,precreate):
    ctrl=sum(precreate.values())
    total=ctrl+raw_reserve+2*cap
    planned={'R7':{'retained_bytes':total},'R2':{'owners':{'manager':{'write_bytes':total+1}}}}
    limits={'R7':{'retained_bytes':observer_local}}
    test={**plan,'manager_limits':planned,'r7_manager_unknown_reserve_bytes':cap}
    binder.require_manager_receipt_reservation(test)
    binder.require_manager_precreate_receipt_reservation(test,witness_endpoint)
    joint=sum(fixed_slots.values())+total+observer_local
    synthetic=dict(joint_retained_bytes=joint,nonlocal_retained_bytes=fixed_slots)
    fee=binder.require_native_joint_bh(synthetic,planned,limits)
    assert fee['reservation_satisfied'] and fee['remaining_bytes']==0
    controls={}
    controls['joint_short']=reject('joint',lambda:binder.require_native_joint_bh({**synthetic,'joint_retained_bytes':joint-1},planned,limits),'NATIVE_BH_JOINT_CAPACITY')
    shorter=deepcopy(test)
    shorter['manager_limits']['R7']['retained_bytes']-=1
    controls['local_short']=reject('local',lambda:binder.require_manager_precreate_receipt_reservation(shorter,witness_endpoint),'LATE_PLAN_MANAGER_PRECREATE_RECEIPT_RESERVE')
    shorter=deepcopy(test)
    shorter['manager_limits']['R2']['owners']['manager']['write_bytes']=total
    controls['write_short']=reject('ack',lambda:binder.require_manager_receipt_reservation(shorter),'LATE_PLAN_MANAGER_RECEIPT_WRITE_RESERVE')
    return dict(precreate=precreate,precreate_total=ctrl,manager_retention=total,manager_files_plus_one_ack=total+1,
                selected_joint=joint,historical_proof_gap=joint-baseline['historical_B_H_reference_bytes'],
                controls=controls,section_only=fee)
comparison=check_example(fixture,selected)
worst=check_example(mock,independent)
assert comparison['selected_joint']==baseline['selected_joint_retention_bytes']==3223958
assert comparison['manager_retention']==1096567 and worst['manager_retention']==1103406
assert worst['selected_joint']==3230797
mock['issuer_formal_contract']['ordinary_width_only']+='x'
bad=reject('over',lambda:binder.manager_precreate_receipt_widths(mock,witness_endpoint),'LATE_PLAN_MANAGER_CONTRACT_READBACK_WIDTH')
wire_totals=dict(activation_ack=ack,requests=sum(r['request_frame_bytes'] for r in frames),responses=sum(r['response_frame_bytes'] for r in frames))
transport_shape=ack+wire_totals['requests']
assert transport_shape==1618
transport_cases={}
for title,amt in [('pinned_widest_values',transport_shape),('same_two_request_caps_at_702',ack+2*702),
                  ('maximum_interface_guards',4100+2*8192)]:
    transport_cases[title]=dict(manager_transport_writes=amt,
        selected_manager_two_owners=worst['manager_files_plus_one_ack']+amt,
        selected_two_owners_plus_separate_stdout=worst['manager_files_plus_one_ack']+amt+(cap+1))
ordinary=cost['joint']['write_bytes']
new_rows={'control_files':sum(independent.values()),'extra_raw_room':raw_reserve-8637,'one_observer_ack':1,
          'manager_transport_three_sends':transport_shape}
assert ordinary+sum(new_rows.values())==transport_cases['pinned_widest_values']['selected_manager_two_owners']
assert draft['formal_approved_resources']==a['formal_approved_resources'] and draft['issuer_formal_contract']['formal_resources_approved'] is False
summary=dict(schema='g2-v1254-local-transport-write-and-guard-width/1',anchor=ledger,previous=readback,baseline=earlier,
    state='LOCAL_RESERVATION_SECTIONS_BOUNDED_NO_APPROVAL',prior_control=prior_controls,draft=fixed,source_refs=participating,
    worktree=current,read_windows=verified,archived_frames=references['frames'],current_registration_widths=frames,
    activation_and_registration=wire_totals,manager_transport_write_scenarios=transport_cases,
    prior_unsigned_shape=comparison,contract_readback_guard=worst,guard_plus_one=bad,
    ordinary_joint_sdk_writes=ordinary,additions_for_widest_contract_and_fixed_paths=new_rows,
    transport_bootstrap_requests_at_plan_cap=187150+131072,
    six_group_reference=fixed_slots,conditional_extra_reservation=worst['selected_joint']-comparison['selected_joint'],
    limits=['Only the actual precreate and retention subsections are exercised with a non-dispatchable, unsigned contract and harmless padding. No live plan binding, endpoint or authorization.',
      'Using the 8192 byte acceptance guard in place of the earlier 1353 byte unsigned specimen covers that document if admissible. The 6839 extra bytes are a sensitivity reserve and not observed demand.',
      'The selected writes include one ACK to Observer and three Manager transport frames at current path and Win32 field widths. Distinct ceiling rows use the two request caps or the widest interfaces. Incoming response bodies have a separate writer.',
      'The six prior nonlocal totals are retained with their original scope. The maximum successful Manager stdout and a retained notice are alternate normal print paths. These figures omit stderr, independent outer and Authority failure archives and other writers.',
      'No full-attempt upper, official cap, execution or authority is assigned. Historical and current formal overrun remain unknown.'],
    formal_approved_resources=a['formal_approved_resources'],protected_writes=0,role_starts=0,formal_native_starts=0,
    formal_native_remaining=1,formal_dispatch_allowed=False,approval_records=0,formal_actual_overrun='UNKNOWN')
target=HERE/'manager_widths.actual.json'
raw=encode(summary)
if target.exists():assert target.read_bytes()==raw
else:create(target,raw)
print(json.dumps([ref(target,raw),ref(Path(__file__),Path(__file__).read_bytes()),worst['selected_joint'],worst['historical_proof_gap'],transport_cases]))
