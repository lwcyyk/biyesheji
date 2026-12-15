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
ledger=checked(ROOT/"G2_V1234_PARTIAL_LEDGER_V1.json","18be852ac10816f5fec1aecedf17a974d9a296304ec3ca457056d613b01d28ca")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1234'
assert prior['acceptance']['sha256']=='d86244b04ddbce8bc4872870d191566f5de0e492f1868dd3324a7fe0da9e3ac4'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

if not __debug__:raise RuntimeError('assertions required')
directory=ROOT/'G2_V1235_NATIVE_ASYMMETRIC_EOF_CUSTODY_V1'
live=directory/'actual'
launcher=checked(directory/'launcher.actual.json','6dbc7c819c89d57b877ace92794c28fb0985c56a9589bafd6b3f35e9b3e6673e')
t=doc(launcher)
born=doc(t['started'])
li=doc(born['intent'])
assert li['launches']==1 and li['formal_native_starts']==li['automatic_retries']==0
plan=doc(li['plan'])
assert plan['anchor']==ledger and plan['code']==li['code']
for key in ('code','launcher'):read(li[key])
for key in ('scope','binding','reader','preflight'):read(plan[key])
assert plan['reader']==a['native_V1193_to_V1195_quiet_and_full_fragment']['worktree']
assert plan['reader']['sha256']=='740e60f2adbaaa109199ddb6757ea8ba3f6a86d30327c1a47def2a84c852a6f1'
assert plan['max_attempts']==1 and plan['max_ordinary_children']==plan['max_own_fixture_dispositions']==2
assert t['original_close_returned'] and t['exit']==0 and t['streams_closed'] and not t['late'] and not read(t['stderr'])
start,last=born['birth'],t['terminal']
assert start['pid']==last['pid'] and start['created']==last['created']<last['exited'] and not start['exited']
message=doc(t['stdout'])
assert message['receipt']['sha256']=='ea3ea840a45cea46c3c5c4b54cd833877a7dc4a8641847ba84d7a50b2a327d57'
o=doc(message['receipt'])
f=doc(message['final_readback'])
assert f['within'] and f['result']==message['receipt']
assert message['state']==o['state']=='ASYMMETRIC_FAILURE_ARCHIVE_AND_BOTH_TERMINALS_CONFIRMED'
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
  'BOTH_ALIVE_AT_CUTOFF','DISPOSE_OWN_FIXTURE','TERMINAL','STREAMS_AND_UNKNOWN_VERIFIED','DISPOSE_OWN_FIXTURE','TERMINAL',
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
for k,idx,j,code in [('writer',1,7,184),('collector',2,10,185)]:
    row=o['original_processes'][k]
    assert row['birth']==row['before_disposition']==first['live'][k]==sources[k]==e[idx]['birth']==e[j]['verified']
    assert row['original']==e[idx]['process_original']
    assert row['requested_exit']==row['observed_exit']==e[j]['requested_exit']==e[j+1]['code']==code
    assert e[j]['name']==e[j+1]['name']==k
    final=row['terminal']
    assert final['same_original_handle'] and final['exited']>final['created'] and row['birth']['exited']==0
    assert all(final[n]==row['birth'][n] for n in ('pid','created','image','in_job'))
assert before['writer']==o['original_processes']['writer'] and before['collector']==sources['collector']
assert o['original_processes']['writer']['terminal']['exited']<o['original_processes']['collector']['terminal']['exited']<=last['exited']
assert all(v['closed'] and v['EOF'] for v in o['streams'].values()) and read(o['streams']['stderr']['file'])==b''
notice,retained=map(json.loads,read(o['streams']['stdout']['file']).splitlines())
assert notice=={'cutoff':first['received']}
assert retained=={'state':'UNKNOWN_RETAINED_NO_RETRY','reason':'MANAGEMENT_FIRST_FAILURE'}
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
assert x['inflight_at_cutoff']==1 and x['pending']==0 and x['joined']==2
assert s['meter']['live_handles']==4 and x['pre_report_meter']['live_handles']==o['outer_sdk']['live_handles']==0
assert o['outer_sdk']['process_starts']==2 and x['pre_report_meter']['process_starts']==0
partial=b'{"event":"INERT_INCOMPLETE","part":'
expected={'stdout':b'{"event":"BEGIN_ONLY","fixture":1235}\n'+partial,'stderr':bytes(range(256))*32}
assert x['delivered_events']==['BEGIN_ONLY'] and x['fragment_unconsumed']==digest(partial)
assert first['received']==dict(files['cutoff.json']['file'],identity=files['cutoff.json']['identity'])
assert before['observed']['cutoff.json']['checked_ns']<=e[6]['at']
assert e[7]['at']<=x['reader_close_ns']<=files['management.unknown.json']['checked_ns']<=e[9]['at']
for lane,body in expected.items():
    pre=s['lanes'][lane]
    post=x['failure_capture']['lanes'][lane]
    file=files['management.observer.'+lane+'.raw']
    assert file['identity']==post['identity'] and file['file']==ref(Path(post['path']),body)
    assert read(file['file'])==read(post)==body and len(body)==pre['prefix_bytes'] and pre['prefix_sha256']==digest(body)
    assert pre['pipe']==cfg['readers'][lane] and post['EOF'] and post['state']=='UNKNOWN_NO_RETRY'
    assert work<post['archive_return_ns']<=x['reader_close_ns']
    if lane=='stderr':
        assert pre['EOF'] and pre['joined'] and pre['observed']<work and pre['initial'] is None and 'late' not in post
        early=pre['observed']
    else:
        assert not pre['EOF'] and pre['requested']==512 and pre['partial']==digest(partial)
        late=post['late']
        assert late['EOF'] and late['state']=='UNKNOWN_NO_RETRY' and late['work_cutoff_ns']==work
        assert late['first_issue']==pre['initial']==dict(type='HostUnknown',message='CAPTURE_OVERLAPPED_DEADLINE')
        assert late['issuing_thread']==pre['thread'] and late['observed_ns']==pre['observed']
        assert late['result_source']=='ORIGINAL_STILL_PENDING' and late['original_requested']==512
        assert late['original_returned']==late['subsequent_reads']==0 and late['original_sha256']==digest(b'')
        assert late['prefix_sha256']==late['sha256']==post['sha256'] and late['bytes']==late['prefix_bytes']==73
        assert work<=late['observed_ns']<=e[6]['at']<=e[7]['at']<=late['result_ns']<=late['completed_ns']<=post['archive_return_ns']
amounts={k:v['file']['bytes'] for k,v in files.items()}
normal=sum(v for k,v in amounts.items() if k!='management.unknown.json')
unknown=amounts['management.unknown.json']
reserve=x['pre_report_retention']
assert normal==x['pre_report_meter']['tail_write_requests']==reserve['normal_reserved']==9666
assert reserve['unknown_reserved']==0 and unknown==3755 and unknown<=reserve['unknown_ceiling']
assert normal<=reserve['ceiling']-reserve['unknown_ceiling']
storage=dict(confirmed_files=amounts,pre_report_reserved=normal,unknown_written_after_snapshot=unknown,
    confirmed_four_files=sum(amounts.values()),normal_room=reserve['ceiling']-reserve['unknown_ceiling']-normal,
    unknown_room=reserve['unknown_ceiling']-unknown)
durations=dict(early_EOF_before_work_fence=work-early,first_cutoff_lag=late['observed_ns']-work,
  pending_result_after_work_fence=late['result_ns']-work,reader_closed_after_work_fence=x['reader_close_ns']-work,
  writer_disposed_after_work_fence=e[8]['at']-work,collector_disposed_after_work_fence=e[11]['at']-work,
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
result=dict(schema='g2-v1236-ordinary-asymmetric-independent-readback/1',anchor=ledger,
  state='OBSERVED_ONE_PENDING_ORIGINAL_AND_ONE_FULL_EARLY_EOF_WITH_PRESERVED_FAILURE',inventory=inventory,
  first=s['state'],final_failure=u['state'],outer_exit=t['exit'],actor_terminal=t['terminal'],owner=o['actor'],
  originals=o['original_processes'],peaks_before_disposition=o['peaks_before_disposition'],
  work_until_ns=work,tail_until_ns=hard,durations_ns=durations,source_handles=o['source_handles'],
  program=plan['reader'],unchanged_published=a['native_V1193_to_V1195_quiet_and_full_fragment']['unchanged_protected_manager'],
  ordinary_telemetry=dict(before_cutoff_record=s['meter'],before_last_report=x['pre_report_meter'],outside_owner=o['outer_sdk']),
  delivered_events=x['delivered_events'],unconsumed_bytes=len(partial),full_stderr_bytes=8192,stdout_bytes=73,
  raw_byte_differences=0,inflight_at_cutoff=1,original_thread=late['issuing_thread'],late_return_bytes=0,
  stream_EOF=[True,True],threads_joined=2,live_reader_handles_before_last_report=0,retention=storage,
  limitations=['A held, ordinary owner with two inert children. No formal roles, authorized decision or bound admin process.',
    'The deadline failure stands. Both nonzero status codes are intentional fixture dispositions. No normal exit inferred.',
    'A single stdout read remained pending. No claim about two pending lanes, another process tree or blocked kernel/storage calls.',
    'R7 includes only four reread files. Final report calls, launcher, outer archives and implicit I/O are not in the collector snapshot.',
    'R8 durations are measurements at the observed schedule. The last readback precedes its own receipt and final launcher output.',
    'V1188 remains UNKNOWN. The protected manager is still V1058. The V1193 workspace functions are not a formal manager run.'],
  formal_native_starts=0,formal_native_remaining=1,formal_dispatch_allowed=False,formal_R56='NOT_RUN',formal_28_54='NOT_RUN',
  formal_approved_resources=a['formal_approved_resources'],credential_reads=0,protected_writes=0,
  automatic_retries=0,ordinary_attempts_remaining=0)
read(result['unchanged_published'])
target=HERE/'asymmetric.actual.json'
raw=encode(result)
if target.exists():assert target.read_bytes()==raw
else:create(target,raw)
print(json.dumps([ref(target,raw),ref(Path(__file__),Path(__file__).read_bytes()),storage,durations]))
