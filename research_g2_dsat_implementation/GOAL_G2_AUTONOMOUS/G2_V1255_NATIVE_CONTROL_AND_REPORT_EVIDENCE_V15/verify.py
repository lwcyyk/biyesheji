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
write_bound=checked(ROOT/'G2_V1254_NATIVE_MANAGER_WRITE_AND_CONTROL_WIDTHS_V1'/'manager_widths.actual.json','2f39ec39e033b468b49bd556250e5794b974fba2557c5c89ca952d28684fdd16')
sizing=doc(write_bound)
assert sizing['anchor']==ledger and sizing['previous']==readback and sizing['worktree']==current
for item in sizing['source_refs'].values():read(item)

import re
for row in obs['cases'].values():read(doc(row)['body'])
assert sum(c['refusal'] is None for c in account['measured'].values())==18
assert sum(c['refusal'] is not None for c in account['measured'].values())==12
for g,amounts in [('wide',(3582,3583,-2158)),('bounded',(1278,1279,146))]:
    ss=account['read_schedule'][g]
    amounts2=account['clock_scenarios']['V1160_two_full_reserves']['all_pending_no_intermediate_timeout']['scenarios'][g]
    assert (ss['three_successful_maximum'],ss['maximum_including_first_refusal'],amounts2['conservative_shared_reserve_including_one_refusal_check'])==amounts
paper=checked(HERE/'G2_NATIVE_CONTROL_AND_REPORT_EVIDENCE_V15.md','9724ae119e984eac8e7d0ebf24ec3e1f562cb8deb6c32ad6fb698f5982fc8262')
body=read(paper).decode()
links=[(HERE/x).resolve() for x in re.findall(r'\]\(([^)]+)\)',body)]
previous=a['thesis_V1248_r47_failure_widths']['paper']
read(previous)
refs={'V1250':measurement,'V1251':verified,'V1252':joined,'V1253':readback,'V1254':write_bound}
assert len(links)==len(set(links))==6 and set(links)=={Path(r['path']) for r in [previous,*refs.values()]}
for label,values in [('Manager',cost['owners']['manager']['charged']),('Manager 传输',cost['owners']['manager_transport']['charged']),('合计',cost['joint'])]:
    assert f"| {label} | {values['work_calls']:,} | {values['tail_calls']:,} | {values['work_read_bytes']:,} | {values['tail_read_bytes']:,} | {values['write_bytes']:,} |" in body
assert cost['shared_clock']==39519 and cost['remaining_clock']==481 and len(cost['physical_recheck'])==4
q=cost['selected_clock_projection']
assert sum(q['removed_ordinary_only'].values())==32 and sum(q['incremental_groups'].values())+sum(q['remaining_historical_terms'].values())==381
assert q['selected_after_replacement']==39868 and q['including_refusal_check']==39878
assert q['conditional_room_after_one_refusal_check']==122
assert sizing['contract_readback_guard']['historical_proof_gap']==1789005
assert sizing['contract_readback_guard']['selected_joint']==3230797
assert sizing['manager_transport_write_scenarios']['pinned_widest_values']['selected_manager_two_owners']==1105025
assert sizing['conditional_extra_reservation']==6839
checkers={'V1250':intent['source'],'V1252':claim['code']}
for tag,sig in [('V1251','9f0b769cd996d67379e0578f568fd94f53155bbfb6180d1584e3b468cf429f43'),
  ('V1253','5c9561a3fdd93aa74c1d337d6f2ed77404f917d60a798afa34c010d5b01fa7b3'),
  ('V1254','69a06ff8f73bc5db3c48081663ceef0e205b6c3f5a276d295253a8d192610fe3')]:
    checkers[tag]=checked(Path(refs[tag]['path']).with_name('verify.py'),sig)
report=dict(schema='g2-v1255-native-shared-meter-thesis/1',anchor=ledger,paper=paper,verifier=ref(Path(__file__),Path(__file__).read_bytes()),
 refs=refs,checkers=checkers,previous=previous,links=len(links),formal_native_starts=0,formal_native_remaining=1,
 formal_dispatch_allowed=False,goal_complete=False)
path=HERE/'evidence_index.json'
data=encode(report)
if path.exists():assert path.read_bytes()==data
else:create(path,data)
print(json.dumps([ref(path,data),report['verifier'],len(links)]))
