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
ledger=checked(ROOT/"G2_V1241_PARTIAL_LEDGER_V1.json","ae7406d2b0d5d85ca0adaab465cd0342f674fb9ed1e9e019896fadcc86e060a6")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1241'
assert prior['acceptance']['sha256']=='6a13655190b7466eb4b5e96b113d706cf9eb282f699a699eadaba1c90b7c6a87'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

if not __debug__:raise RuntimeError('assertions required')
directory=ROOT/'G2_V1242_NATIVE_DUAL_LATE_BODY_REPORT_WINDOW_V1'
live=directory/'actual'
launcher=checked(directory/'launcher.actual.json','822a851fa1d508937ccb0b53ab8b2d6fd4a49ae471f5e1608be0cbc1a278c4aa')
t=doc(launcher)
born=doc(t['started'])
li=doc(born['intent'])
assert li['launches']==1 and li['formal_native_starts']==li['automatic_retries']==0
plan=doc(li['plan'])
assert plan['anchor']==ledger and plan['code']==li['code']
for key in ('code','launcher'):read(li[key])
for key in ('scope','binding','reader','preflight'):read(plan[key])
assert plan['reader']==a['native_V1237_to_V1239_return_notice']['worktree']
assert plan['reader']['sha256']=='916ffc1e22f4c4dd3114c47d822c9b9be403cc23fec512b22074bc469ad47862'
assert plan['max_attempts']==1 and plan['max_ordinary_children']==2 and plan['max_own_fixture_dispositions']==1
assert t['original_close_returned'] and t['exit']==0 and t['streams_closed'] and not t['late'] and not read(t['stderr'])
start,last=born['birth'],t['terminal']
assert start['pid']==last['pid'] and start['created']==last['created']<last['exited'] and not start['exited']
message=doc(t['stdout'])
assert message['receipt']['sha256']=='9fda6f21012d8080d414d1d058d5994dc878e34223a6e92c07692e7e9625428d'
o=doc(message['receipt'])
f=doc(message['final_readback'])
assert f['within'] and f['result']==message['receipt']
assert message['state']==o['state']=='DUAL_LATE_BODY_AND_LIVE_REPORT_RETURN_OBSERVED'
assert o['formal_native_remaining']==1 and not o['formal_dispatch_allowed']
for k in ('formal_native_starts','automatic_retries','formal_role_starts','credential_reads','protected_writes','ordinary_attempts_remaining'):assert o[k]==0
intent=doc(o['intent'])
cfg=doc(o['configuration'])
assert intent['owner_pid']==cfg['owner_pid']==start['pid']==o['actor']['pid']
assert o['actor']['created']==start['created']
assert intent['scope']==plan['scope'] and intent['code']==plan['code'] and intent['writer_sha']==plan['writer_sha']
assert intent['manager']==cfg['manager']==plan['reader'] and cfg['intent']==o['intent']
first=doc(o['first'])
before=doc(o['before_last_disposition'])
sources=doc(first['source_list'])
assert len(sources['refs'])==len(sources['original_identities'])==8
assert sources['current_window_count']==167 and sources['refs']['current_reader']==plan['reader']
for x,identity in zip(sources['refs'].values(),sources['original_identities'],strict=True):
    assert x['bytes']==identity['bytes'] and not identity['directory']
    read(x)
assert sources['total_held']==first['held']==o['source_handles']==204 and o['source_rechecked_through_both_terminals']
assert before['first']==o['first'] and before['readers_closed']
assert [x['stage'] for x in o['events']]==['SOURCE_RECHECK','BORN','BORN','PARENT_ENDPOINTS_CLOSED','RESUMED','RESUMED',
  'BOTH_ALIVE_AT_CUTOFF','AUTHORIZE_FIXED_LATE_BYTES_ONLY','TERMINAL','STREAMS_AND_UNKNOWN_VERIFIED','DISPOSE_OWN_FIXTURE','TERMINAL',
  'BOTH_ORIGINALS_AND_OUTER_EOFS_CLOSED','SOURCE_FINAL_CLOSE']
e=o['events']
assert first['events']==e[:7] and before['events']==e[:10]
assert all(x['at']<=y['at'] for x,y in zip(e,e[1:]))
work=o['work_until_ns'];hard=o['tail_until_ns']
assert intent['clock']==cfg['clock']==first['clock']=={'--work-until':str(work),'--tail-until':str(hard)}
assert work-intent['start_ns']==10_000_000_000 and hard-work==15_000_000_000
assert e[5]['at']<work<=e[6]['at']<e[13]['at']<=o['observed_close_ns']<=f['readback_return_ns']<hard
assert hard-f['readback_return_ns']==message['margin_ns']
assert len({x['original'] for x in o['original_processes'].values()})==2
assert len({sources[k]['pid'] for k in ('writer','collector','actor')})==3
for k,idx,j,code in [('writer',1,7,73),('collector',2,10,185)]:
    row=o['original_processes'][k]
    assert row['birth']==row['before_release' if k=='writer' else 'before_disposition']==first['live'][k]==sources[k]==e[idx]['birth']==e[j]['verified']
    assert row['original']==e[idx]['process_original']
    assert row['observed_exit']==e[j+1]['code']==code
    assert row['requested_exit']==(None if k=='writer' else e[j]['requested_exit'])
    assert e[j+1]['name']==k and (k=='writer' or e[j]['name']==k)
    final=row['terminal']
    assert final['same_original_handle'] and final['exited']>final['created'] and row['birth']['exited']==0
    assert all(final[n]==row['birth'][n] for n in ('pid','created','image','in_job'))
assert before['writer']==o['original_processes']['writer'] and before['collector']==sources['collector']
assert o['original_processes']['writer']['terminal']['exited']<o['original_processes']['collector']['terminal']['exited']<=last['exited']
assert all(v['closed'] and v['EOF'] for v in o['streams'].values()) and read(o['streams']['stderr']['file'])==b''
notice,retained=map(json.loads,read(o['streams']['stdout']['file']).splitlines())
assert notice=={'cutoff':first['received']}
assert retained==before['confirmed_notice']=={'state':'UNKNOWN_RETAINED_NO_RETRY','reason':'MANAGEMENT_FIRST_FAILURE','archive':o['final_record']}
files=o['observed']
assert len(files)==len({x['identity'] for x in files.values()})==4
for name,info in files.items():
    assert Path(info['file']['path'])==live/name and info['checked_ns']<e[10]['at']
    assert before['observed'][name]['file']==info['file'] and before['observed'][name]['identity']==info['identity']
    read(info['file'])
s=doc(first['received'])
u=doc(files['management.unknown.json']['file'])
assert u['state']==retained['state'] and u['reason']==retained['reason'] and u['formal_native_starts']==u['automatic_retries']==0
x=u['extra']
assert x['first']==first['received'] and s['attempt']==x['attempt']==o['intent']['sha256']
assert x['writer']==cfg['writer']==sources['writer'] and x['collector']==s['collector_pid']==sources['collector']['pid']
assert x['parent']==s['outside_pid']==o['actor']['pid'] and (s['work'],s['hard'])==(work,hard)
assert x['state']==s['state']==first['state']==o['first_state']=='UNKNOWN_NO_RETRY'
assert x['inflight_at_cutoff']==2 and x['pending']==0 and x['joined']==2
assert s['meter']['live_handles']==4 and x['pre_report_meter']['live_handles']==o['outer_sdk']['live_handles']==0
assert o['outer_sdk']['process_starts']==2 and x['pre_report_meter']['process_starts']==0
partial=b'{"event":"ARCHIVE_ONLY","part":'
prefix={'stdout':b'{"event":"BEGIN_ONLY","fixture":1242}\n'+partial,'stderr':b'\x00\xffstderr:\x00'}
suffix={'stdout':b'2}\n','stderr':bytes(range(251))+b'\x00\xff'}
assert x['delivered_events']==['BEGIN_ONLY'] and x['fragment_unconsumed']==digest(partial)
assert first['received']==dict(files['cutoff.json']['file'],identity=files['cutoff.json']['identity'])
assert before['observed']['cutoff.json']['checked_ns']<=e[6]['at']
assert e[7]['at']<=x['reader_close_ns']<=files['management.unknown.json']['checked_ns']<=e[9]['at']
proof={}
for lane,begin in prefix.items():
    end=suffix[lane]
    body=begin+end
    pre=s['lanes'][lane]
    post=x['failure_capture']['lanes'][lane]
    file=files['management.observer.'+lane+'.raw']
    assert file['identity']==post['identity'] and file['file']==ref(Path(post['path']),body)
    assert read(file['file'])==read(post)==body and len(begin)==pre['prefix_bytes'] and pre['prefix_sha256']==digest(begin)
    assert pre['pipe']==cfg['readers'][lane] and post['EOF'] and post['state']=='UNKNOWN_NO_RETRY'
    assert work<post['archive_return_ns']<=x['reader_close_ns']
    late=post['late']
    assert late['EOF'] and late['state']=='UNKNOWN_NO_RETRY' and late['work_cutoff_ns']==work
    assert late['first_issue']==pre['initial']==dict(type='HostUnknown',message='CAPTURE_OVERLAPPED_DEADLINE')
    assert late['issuing_thread']==pre['thread'] and late['observed_ns']==pre['observed']
    assert late['result_source']=='ORIGINAL_STILL_PENDING' and late['original_requested']==pre['requested']==512
    assert late['original_returned']==len(end) and late['subsequent_reads']==1 and late['original_sha256']==digest(end)
    assert late['prefix_sha256']==digest(begin) and late['sha256']==post['sha256'] and late['bytes']==len(body)
    assert work<=late['observed_ns']<=e[6]['at']<=e[7]['at']<=late['result_ns']<=late['completed_ns']<=post['archive_return_ns']
    proof[lane]=dict(prefix_bytes=len(begin),late_bytes=len(end),total_bytes=len(body),raw=file['file'],
      original_thread=late['issuing_thread'],additional_reads=late['subsequent_reads'],EOF=True,
      elapsed_to_result_ns=late['result_ns']-work,elapsed_to_EOF_ns=late['completed_ns']-work)
for key in ('original_read_address','buffer_address','thread','pipe','event'):
    assert len({item[key] for item in s['lanes'].values()})==2
assert [json.loads(line)['event'] for line in read(proof['stdout']['raw']).splitlines()]==['BEGIN_ONLY','ARCHIVE_ONLY']
receipt=o['final_record']
unknown=files['management.unknown.json']
before_meter=x['pre_report_meter']
after=receipt['meter_after_record']
assert receipt['record_returned'] is True and receipt['identity']==unknown['identity']
assert all(receipt[k]==unknown['file'][k] for k in ('sha256','bytes'))
assert after==o['collector_after_final_report'] and before_meter==o['collector_before_last_report']
assert before_meter['live_handles']==after['live_handles']==after['process_starts']==0
delta={k:n-before_meter[k] for k,n in after.items() if type(n) is int and n!=before_meter[k]}
assert delta==dict(tail_calls=10,tail_read_requests=1080,tail_write_requests=4730,clock_reads=9,created_files=1)
assert delta['tail_write_requests']==receipt['bytes']
amounts={k:v['file']['bytes'] for k,v in files.items()}
normal=sum(v for k,v in amounts.items() if k!='management.unknown.json')
reserve=x['pre_report_retention']
assert normal==before_meter['tail_write_requests']==reserve['normal_reserved']==1825
assert reserve['unknown_reserved']==0 and receipt['bytes']<=reserve['unknown_ceiling']
assert normal<=reserve['ceiling']-reserve['unknown_ceiling']
assert sum(amounts.values())==after['tail_write_requests']==6555
line1,line2=read(o['streams']['stdout']['file']).splitlines(keepends=True)
assert len(line2)<=1024 and line2.endswith(b'\r\n') and json.loads(line2)==retained
storage=dict(confirmed_files=amounts,pre_report_reserved=normal,unknown_record=receipt['bytes'],
    confirmed_four_files=sum(amounts.values()),normal_room=reserve['ceiling']-reserve['unknown_ceiling']-normal,
    unknown_room=reserve['unknown_ceiling']-receipt['bytes'],cutoff_notice_bytes=len(line1),final_notice_bytes=len(line2))
durations=dict(reader_closed_after_work_fence=x['reader_close_ns']-work,
  fixed_late_release_after_work_fence=e[7]['at']-work,writer_terminal_after_work_fence=e[8]['at']-work,
  independent_verification_after_work_fence=e[9]['at']-work,collector_disposed_after_work_fence=e[11]['at']-work,
  source_final_after_work_fence=e[13]['at']-work,owner_final_readback_after_work_fence=f['readback_return_ns']-work,
  remaining_after_readback=message['margin_ns'])
inventory={p.relative_to(directory).as_posix():ref(p,p.read_bytes()) for p in sorted(directory.rglob('*')) if p.is_file()}
assert {name for name in inventory if '/' not in name}=={'compare.py','outside.py','scope.frozen.json','SCOPE.md',
    'launcher.intent.json','launcher.actual.json','launcher.started.json','launcher.stdout.raw','launcher.stderr.raw'}
assert {name for name in inventory if '/' in name}=={'actual/'+x for x in ('collector-input.json','collector.once',
    'outside.first.json','outside.intent.json','sources-held.json','outside.before-collector-disposition.json',
    'outside.actual.json','outside.final-readback.json','outside.collector.stdout.raw','outside.collector.stderr.raw',*files)}
assert inventory['actual/outside.actual.json']==message['receipt'] and inventory['launcher.actual.json']==launcher
assert inventory['actual/outside.final-readback.json']==message['final_readback']
previous=a['native_V1235_V1236_asymmetric_custody']
assert previous['old_report_flush_close_return']=='UNKNOWN' and previous['remaining']==0
earlier=doc(previous['audit'])
ordinary_payload=sum(item['bytes'] for name,item in inventory.items() if name.startswith(('actual/','launcher.')))
assert ordinary_payload>sum(amounts.values())
result=dict(schema='g2-v1243-dual-late-and-last-report/1',anchor=ledger,
  state='DUAL_LATE_BYTES_ARCHIVED_NO_LATE_DELIVERY_FINAL_REPORT_RETURN_OBSERVED',inventory=inventory,
  first=s['state'],final_failure=u['state'],outer_exit=t['exit'],actor_terminal=t['terminal'],owner=o['actor'],
  originals=o['original_processes'],peaks_before_disposition=o['peaks_before_disposition'],
  work_until_ns=work,tail_until_ns=hard,durations_ns=durations,source_handles=o['source_handles'],
  program=plan['reader'],unchanged_published=earlier['unchanged_published'],
  ordinary_telemetry=dict(before_cutoff_record=s['meter'],before_last_report=before_meter,after_report=after,outside_owner=o['outer_sdk']),
  final_report=receipt,report_delta=delta,streams=proof,observed_written_sizes_by_inventory=ordinary_payload,
  delivered_events=x['delivered_events'],late_deliveries=0,raw_byte_differences=0,inflight_at_cutoff=2,
  threads_joined=2,retention=storage,
  limitations=['Each pending read returned a positive suffix only after the owner acknowledged the original work cutoff. One further EOF read per stream. No guarantee on other fragmentation schedules.',
    'Owner had the two original child handles and ordinary source guards. Only the retained reporter was stopped. The first deadline status remains UNKNOWN_NO_RETRY.',
    'File return and meter precede the final notice. Inventory sizes are file lengths, not an overall payload bound. No permanent storage or global time bound is inferred.',
    'No formal or elevated process, decision, credential, approval or publication. V1235 final return stays UNKNOWN.'],
  formal_native_starts=0,formal_native_remaining=1,formal_dispatch_allowed=False,formal_R56='NOT_RUN',formal_28_54='NOT_RUN',
  formal_approved_resources=a['formal_approved_resources'],credential_reads=0,protected_writes=0,
  automatic_retries=0,ordinary_attempts_remaining=0)
read(result['unchanged_published'])
target=HERE/'dual_late.actual.json'
raw=encode(result)
if target.exists():assert target.read_bytes()==raw
else:create(target,raw)
print(json.dumps([ref(target,raw),ref(Path(__file__),Path(__file__).read_bytes()),storage,durations,ordinary_payload]))
