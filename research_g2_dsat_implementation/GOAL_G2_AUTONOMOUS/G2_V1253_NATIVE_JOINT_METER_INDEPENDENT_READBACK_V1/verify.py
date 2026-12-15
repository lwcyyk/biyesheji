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

from collections import Counter
folder=Path(joined['path']).parent
assert batch['wait_intercepted'] and batch['files_verified'] and batch['all_capture_handles_closed'] and batch['sources_closed']
deadline=batch['deadline']
assert batch['preclose_ns']<=batch['closed_ns']<int(deadline['--work-until'])==int(deadline['--tail-until'])-10_000_000_000
assert batch['objects_held']==199 and batch['source_window']['live_handles']==196
for info,row in zip((current,sources['StartupPeerLane'],sources['AuthorityReferenceChannel']),batch['additional_inputs'],strict=True):
    assert len(read(info))==row['bytes'] and not row['directory'] and row['identity']==info.get('identity',row['identity'])
assert len({x['identity'] for x in batch['additional_inputs']})==3
evidence=[joined,batch['intent'],batch['primary'],batch['secondary'],batch['notice']]
usage={}
for lane,width in lengths.items():
    row=batch['control'][lane]
    evidence.append(row['wire'])
    assert read(row['wire'])==width.to_bytes(4,'little')+b'Z'*width and row['EOF'] and row['closed']
    assert row['polls']==126*[0]+[4,width] and row['requests']==[4,width]
    prior_case=account['measured']['bounded_'+lane+'_late']
    usage[lane]={key:row['after'][key]-row['before'][key] for key in ('calls','read_requests','clock_reads')}
    assert all(usage[lane][k]==prior_case[k] for k in usage[lane])
    assert 0<row['begin']<row['end']<batch['closed_ns']
quiet=batch['silence']
assert quiet['same_tuple_in_both_lanes'] and quiet['bytes_per_lane']==247
assert quiet['elapsed_ns']==quiet['end']-quiet['start']
assert len(set(quiet['packet_addresses']+quiet['buffer_addresses']))==4
assert batch['control']['startup']['end']<batch['control']['observer']['begin']<batch['control']['observer']['end']<quiet['start']
assert quiet['start']<=batch['control']['issuer']['begin']<batch['control']['issuer']['end']<=quiet['end']
assert quiet['after']['clock_reads']-quiet['before']['clock_reads']==389
assert quiet['before']['tail_calls']==quiet['after']['tail_calls']
assert batch['event_order']==['FIXTURE_OFFER','FIXTURE_TERMINAL']
for lane,width in [('stdout',445),('stderr',8192)]:
    raw=batch['lanes'][lane]; arch=batch['archives'][lane]
    evidence.extend((raw,arch))
    assert raw['EOF'] and not raw['issue'] and raw['thread_joined']
    assert len(read(raw))==width==batch['fixture_write_calls_outside_sdk'][lane]
    assert read(arch)==read(raw)==read(sample['lanes'][lane])
    if lane=='stdout':assert [json.loads(x)['event'] for x in read(raw).splitlines()]==batch['event_order']
    else:assert read(raw)==b'q'*8192
assert len(evidence)==12 and {Path(x['path']) for x in evidence}==set(folder.iterdir())
for x in evidence:read(x)
normal=doc(batch['primary']);fail=doc(batch['secondary'])
assert normal['state']=='ORDINARY_SIZE_CONTROL_ONLY' and normal['padding']==len(normal['padding'])*'R'
assert fail['state']=='UNKNOWN_RETAINED_NO_RETRY' and fail['reason']=='ORDINARY_WIDTH_CONTROL' and fail['extra']['ordinary_fixture']
assert fail['extra']['padding']==len(fail['extra']['padding'])*'U' and fail['formal_native_starts']==0
assert batch['primary']['bytes']==batch['secondary']['bytes']==524288
msg=doc(batch['notice'])
assert msg['state']==fail['state'] and msg['reason']==fail['reason']
assert msg['archive']['record_returned'] is True and msg['archive']['meter_after_record']==batch['after_report']
assert msg['archive']=={k:v for k,v in batch['secondary'].items() if k!='path'}
assert batch['notice']['bytes']<=1024 and read(batch['notice']).endswith(b'\r\n')
assert batch['retention']==dict(ceiling=1096567,normal_reserved=532925,unknown_reserved=524288,unknown_ceiling=524288)
def diff(start,end,keys=('tail_calls','tail_read_requests','tail_write_requests','clock_reads')):
    return {k:batch[end][k]-batch[start][k] for k in keys}
diffs={name:diff(lo,hi) for name,lo,hi in [('two_raw','archive_before','after_raw'),('ordinary_full','after_raw','before_report'),
    ('unknown_full','before_report','after_report')]}
assert list(diffs['two_raw'].values())==[20,2160,8637,18]
assert all(list(diffs[k].values())==[73,1080,524288,72] for k in ('ordinary_full','unknown_full'))
caps=batch['local_joint_sdk_limits']
meters={};byop={}
for key in ('api','transport'):
    meter=batch[key]
    owner=meter['owner']
    limit=caps['R2']['owners'][owner]
    assert limit['starts']==meter['process_starts']==meter['live_handles']==0
    rows=batch[key+'_account']
    assert rows['columns']==['operation','tail','calls','read','write','charges']
    listed={(r[0],r[1]):r[2:] for r in rows['rows']}
    assert len(listed)==len(rows['rows'])
    byop[owner]=listed
    for tail,prefix in [(False,''),(True,'tail_')]:
        vals=[sum(v[n] for (_,is_tail),v in listed.items() if is_tail==tail) for n in range(3)]
        assert vals==[meter[prefix+k] for k in ('calls','read_requests','write_requests')]
    amounts=dict(work_calls=meter['calls'],work_read_bytes=meter['read_requests'],tail_calls=meter['tail_calls'],
        tail_read_bytes=meter['tail_read_requests'],write_bytes=meter['write_requests']+meter['tail_write_requests'])
    assert all(amounts[k]<=limit[k] for k in amounts)
    meters[owner]=dict(charged=amounts,margin={k:limit[k]-amounts[k] for k in amounts},
        charge_groups=sum(x[3] for x in listed.values()),peak=meter['peak_handles'],final=meter['live_handles'])
joint={k:sum(m['charged'][k] for m in meters.values()) for k in amounts}
for k,v in joint.items():
    assert v<=caps['R6' if k=='write_bytes' else 'R2'][k]==sum(row[k] for row in caps['R2']['owners'].values())
assert batch['api']['clock_reads']==batch['transport']['clock_reads']==39519
assert joint['write_bytes']==1057213 and joint['work_calls']+joint['tail_calls']==21569
assert joint['work_read_bytes']+joint['tail_read_bytes']==48048301
assert byop['manager']['WriteFile',True]==[130,0,1057213,130]
assert byop['manager']['FlushFileBuffers',True]==[4,0,0,4]
assert byop['manager']['ReadFile_capture_overlapped',True][:2]==[8639,8639*512]
from contextlib import ExitStack
from types import ModuleType
helper=doc(a['r56_V1229_to_V1232_grouped_comparison']['groups'])['helper']
assert helper['sha256']=='a7ad16614a70e755f96764a739521210d8cdb6fb7ed5695ca34acabe3316f92c'
readonly=ModuleType('_readback')
readonly.__file__=helper['path']
exec(compile(read(helper),helper['path'],'exec'),readonly.__dict__)
again={}
with ExitStack() as held:
    originals=[]
    for row in (batch['primary'],batch['secondary'],*batch['archives'].values()):
        p=Path(row['path'])
        assert p.parent==folder
        fd,h=readonly.original_source(held,p)
        fact,counts=readonly.check_body(fd,h,row)
        assert os.fstat(fd).st_nlink==1 and not os.fstat(fd).st_file_attributes&0x400
        originals.append((h,row))
        again[p.name]={**fact,**counts}
    for h,row in originals:assert readonly.file_id(h)==row['identity']
assert len(set(x['identity'] for x in again.values()))==4
assert sum(x['bytes'] for x in again.values())==joint['write_bytes']
# Split the observed clock using distinct intervals and operation counts. Pipe check and
# stimulus writes are not aliases of the production commands or registration checks.
shared=batch['api']['clock_reads']
reader_clocks=sum(r['clock_reads'] for r in usage.values())
assert reader_clocks==1278
charges=sum(row['charge_groups'] for row in meters.values())
clock_only=shared-charges
assert clock_only==18159
capture=batch['capture_end']['clock_reads']-batch['capture_start']['clock_reads']-2*(384+5)-2
assert capture==34547
ex=byop['manager']['GetOverlappedResultEx_capture',True][0]
sync=byop['manager']['GetOverlappedResult_capture',True][0]
assert ex+sync==8639 and clock_only==2+(128+2*126)+2*(128+126)+ex+8639
# The two EOF reads can be broken immediately, so no per-wait timeout count is inferred.
assert batch['after_report']['live_handles']==batch['preclose']['live_handles']==197
groups=dict(budget_start=2,ordinary_actor_with_close=15,original_source_intake_and_first_recheck=2784,
     supplementary_worktree=13,transport_sources=24,three_test_pipe_pairs=15,
     control_poll_loops=reader_clocks,capture_kernel_pairs=15,capture_reads_and_results=capture,
     release_test_writers=2,capture_handles=4,terminal_source_recheck=462,source_close=196,
     raw_storage=18,full_result=72,full_unknown=72)
assert sum(groups.values())==shared
assert batch['tail_recheck']['clock_reads']-batch['capture_end']['clock_reads']==groups['terminal_source_recheck']+groups['capture_handles']
assert batch['work_recheck']['clock_reads']-batch['control']['startup']['after']['clock_reads']==462+3
assert batch['source_window']['clock_reads']==2+13+2784-462
assert batch['api']['clock_reads']-batch['preclose']['clock_reads']==197+2+2
# Replace explicitly matched sites once. Retain the workspace pin AND the two extra code holds.
historical=clock['source_derived_and_measured_clock_rows']
old_caps=clock['cases']['guard_close_failure_and_full_unknown_cap']
assert sum(historical.values())==38400 and old_caps['fixed_clock_sum_before_polls']==38544
residual=dict(historical)
def matched(key,count):
    assert residual.pop(key)==count
for key,prior_amount in [('transport_budget_initial_clock',1),('manager_budget_and_clock_sample',3),
        ('ordinary_access_context_and_final_close',6),('runtime_bootstrap_and_first_recheck',2787),
        ('startup_minimum_two_positive_polls',6),('capture_reads_results_and_waits',34532),
        ('capture_kernel_and_two_pipe_pairs_with_descriptor_checks',23),
        ('capture_reader_and_event_closures',4),('final_source_identity_and_descriptor_checks',466),
        ('ordinary_source_and_bootstrap_closes',196),('two_nonempty_raw_archives_up_to_8192_each',18),
        ('management_result_fixed_charges_excluding_chunks',8)]:matched(key,prior_amount)
remove=dict(ordinary_actor_with_close=15,three_test_pipe_pairs=15,release_test_writers=2)
additional=dict(unpaired_clock_sample=2,model_access_and_close=6,intake_adjustment=3,tail_adjustment=4,
                capture_descriptor_calls=8,package_if_needed=old_caps['possible_package_charges'])
increase=sum(residual.values())+sum(additional.values())-sum(remove.values())
rebased=shared+increase
assert rebased==39868 and increase==349
wide=rebased-capture+4*8639
assert wide==account['clock_scenarios']['V1160_two_full_reserves']['all_pending_no_intermediate_timeout']['scenarios']['bounded']['selected_with_success']+24
projection=dict(removed_ordinary_only=remove,incremental_groups=additional,
    remaining_historical_terms=residual,net_other_delta=increase,
    selected_after_replacement=rebased,selected_signed_margin=40000-rebased,
    selected_if_all_pending_no_intermediate_timeout=wide,including_refusal_check=wide+1,
    conditional_room_after_one_refusal_check=40000-wide-1)
summary=dict(schema='g2-v1253-independent-recheck-of-joined-polls-archive/1',anchor=ledger,actual=joined,schedule=verified,
  state='OBSERVED_SHARED_SDK_AND_RETURNED_LOCAL_RECORDS_ONLY',physical_recheck=again,checker_input=helper,
  inventory=evidence,owners=meters,joint=joint,total_calls=joint['work_calls']+joint['tail_calls'],
  total_read_requests=joint['work_read_bytes']+joint['tail_read_bytes'],measurements=usage,
  charge_group_clocks=charges,other_clock_reads=clock_only,clock_components=groups,shared_clock=shared,remaining_clock=40000-shared,
  report_delta=diffs,notice_width=batch['notice']['bytes'],capacity=batch['retention'],transport_inputs=lengths,
  elapsed_through_closes_ns=batch['closed_ns']-(int(deadline['--work-until'])-35_000_000_000),
  elapsed_issuer_quiet_ns=quiet['elapsed_ns'],selected_clock_projection=projection,
  limitations=['One ordinary process only. All three local response bodies were fixed data and the two maximum records were explicitly labelled sizing controls. No role, activation, registration, authority, live decision, actual failure or authenticated grant.',
    'Earlier scope terms and the worktree are joint only under the named cost substitutions. The R2 limits belong solely to this ordinary SDK experiment. No global R1 to R8 approval.',
    'Complete source mapping, full real launch/closure and endpoints, late reads and independent outside-owner work require additional evidence. Retaining the old V1058 intake plus V1237 and two control holds is deliberate.',
    'Signal and stimulus calls, body readbacks outside the SDK, waiting interception and wire/notice recording belong to the harness. No durable external consumer or lifetime peak bound follows from the two budget ledgers.',
    'The group replacing the collection time has a single active budget per process. Sums across both owners would duplicate the shared clock. Case shapes with complete writes can be mutually exclusive with refusals.'],
  approved=a['formal_approved_resources'],protected_writes=0,automatic_retries=0,role_starts=0,formal_native_starts=0,
  formal_native_remaining=1,formal_dispatch_allowed=False,formal_R56='NOT_RUN',formal_28_54='NOT_RUN',
  formal_actual_overrun='UNKNOWN',ordinary_remaining=0)
target=HERE/'joint_sdk.actual.json'
body=encode(summary)
if target.exists():assert target.read_bytes()==body
else:create(target,body)
print(json.dumps([ref(target,body),ref(Path(__file__),Path(__file__).read_bytes()),shared,projection['net_other_delta'],wide,summary['elapsed_through_closes_ns']]))
