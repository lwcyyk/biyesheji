"""Read-only verification of V1191's original events, raw data and two process meters."""
from copy import deepcopy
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
ledger=checked(ROOT/"G2_V1187_PARTIAL_LEDGER_V1.json","dd5dada41a04ce63a1ee7cc8968957ef646924f04adbae29ab7a45f456144718")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1187'
assert prior['acceptance']['sha256']=='d7c2f22c8d815cfa0c7a445301bfd758628be4484dc3c7fbb6ebdadad254331f'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

if not __debug__:raise RuntimeError('assertions required')
d=ROOT/'G2_V1191_NATIVE_OUTSIDE_POSITIVE_ARCHIVE_CONTROL_V1'
launcher=checked(d/'launcher.actual.json','5afdd11da4c59f2b7f3546c122f3ea59e13e08d82c379ffba5a093e3d3880778')
launch=doc(launcher)
started=doc(launch['started'])
plan=doc(launch['intent'])
assert launch['original_wait_return']==0 and read(launch['stderr'])==b''
envelope=json.loads(read(launch['stdout']))
r=doc(envelope['receipt'])
end=doc(envelope['final_readback'])
assert end['result']==envelope['receipt'] and end['within']
assert r['state']==envelope['state']=='PASS_ORDINARY_TWO_ORIGINALS_AND_EXTERNAL_READBACK_ONLY'
frozen=doc(plan['plan'])
assert frozen['code']==plan['script'] and frozen['anchor']==ledger
preflight=doc(frozen['preflight'])
assert preflight['normal']['pre_creation_api'] and preflight['negative_pid']=='ORIGINAL_PID_CHANGED'
assert preflight['final']['live_handles']==preflight['final']['process_starts']==0
assert preflight['state']=='PASS_REAL_CURRENT_HOST_PRECREATE_AND_SOURCE_SCOPE_ONLY'
spec=doc(r['intent'])
actor=r['actor']
assert started['pid']==actor['pid']==spec['owner_pid']
assert spec['writer_sha']==frozen['writer_sha'] and spec['code']==frozen['code']
assert spec['scope']==frozen['scope'] and spec['manager']==doc(frozen['binding'])['worktree']
start=spec['start_ns']
work=r['work_until_ns']
hard=r['tail_until_ns']
assert work-start==10**10 and hard-work==15*10**9
assert started['begin']<started['created_return']<start<r['observed_close_ns']<end['readback_return_ns']<launch['end']<hard
assert hard-end['readback_return_ns']==envelope['margin_ns']
birth=doc(r['birth_scope'])
sources=doc(birth['source_list'])
check=doc(r['independent_archive'])
config=doc(r['configuration'])
assert check['born']==r['birth_scope'] and check['confirmed']==r['observed']
assert sources['actor']==actor and config['intent']==r['intent'] and config['clock']==spec['clock']
assert r['source_rechecked_through_both_terminals'] and sources['current_window_count']==167
assert sources['total_held']==check['held']==r['source_handles']==203
assert sources['refs']['current_reader']==spec['manager']
for refitem,original in zip(sources['refs'].values(),sources['original_identities'],strict=True):
    assert len(read(refitem))==original['bytes']
assert len({j['identity'] for j in sources['original_identities']})==7
assert r['forced_dispositions']==r['formal_role_starts']==r['automatic_retries']==r['formal_native_starts']==0
outer=r['streams']
for stream in outer.values():
    assert stream['EOF'] and stream['closed']
assert not read(outer['stderr']['file'])
offer,summary,ack=[json.loads(line) for line in read(outer['stdout']['file']).splitlines()]
assert [f['stage'] for f in (offer,summary,ack)]==['EVENTS_SEEN','CHECK_ARCHIVE','ACK_RECEIVED']
entries=r['observed']
assert len({n['identity'] for n in entries.values()})==len(entries)==3
reference=summary['summary']
assert reference['identity']==entries['fixture.reader.json']['identity']
assert all(reference[k]==v for k,v in entries['fixture.reader.json']['file'].items())
measured=doc(entries['fixture.reader.json']['file'])
assert measured['intent_digest']==r['intent']['sha256'] and measured['outside_pid']==actor['pid']
assert measured['events']==offer['events']==['FIXTURE_OFFER','FIXTURE_TERMINAL']
assert measured['meter']['live_handles']==0 and measured['formal_native_starts']==0
assert ack['meter']==r['collector_sdk_at_ack'] and ack['retention']==r['collector_R7']
old_paced=doc(a['native_V1181_to_V1186_worktree_timed_read_and_retention']['ordinary_evidence']['V1184'])
def check_payload(name,item):
    cell=entries['management.observer.'+name+'.raw']
    assert item['EOF'] and item['thread_joined'] and item['identity']==cell['identity']
    assert all(item[k]==val for k,val in cell['file'].items())
    raw=read(cell['file'])
    assert raw==read(old_paced['lanes'][name])
    assert item['archive_return_ns']<=measured['reader_closed_ns']<=cell['checked_ns']
    return len(raw)
widths={k:check_payload(k,t) for k,t in measured['files'].items()}
assert widths=={'stdout':445,'stderr':8192}
assert offer['event_body']==measured['files']['stdout']['sha256']
def confirm(proof):
    events=proof['events']
    expected=['SOURCE_RECHECK','BORN','BORN','PARENT_ENDPOINTS_CLOSED','RESUMED','RESUMED',
              'EVENTS_SEEN_BOTH_LIVE','BEFORE_RELEASE','RELEASE_RETURN','TERMINAL','ARCHIVE_VERIFIED_WHILE_READER_LIVE',
              'BEFORE_RELEASE','RELEASE_RETURN','TERMINAL','BOTH_ORIGINALS_AND_OUTER_EOFS_CLOSED','SOURCE_FINAL_CLOSE']
    assert [e['stage'] for e in events]==expected
    assert birth['events']==events[:4] and check['events']==events[:11]
    ticks=[x['at'] for x in events]
    assert ticks==sorted(ticks) and start<=ticks[0] and ticks[-1]<=proof['observed_close_ns']<hard
    assert max(e['checked_ns'] for e in entries.values())<=ticks[10]<ticks[11]<=ack['at']<ticks[13]<work
    handles=set()
    per_role={}
    for name,j,k in (('writer',1,7),('collector',2,11)):
        rec=proof['original_processes'][name]
        before=rec['birth']
        assert events[j]['name']==name and events[j]['process_original']==rec['original']
        assert before==events[j]['birth']==sources[name]==measured[name]==rec['at_release']==events[k]['verified']==proof['live'][name]
        assert before['pid']==offer[name] and not before['exited']
        assert rec['exit']==events[k+2]['code']==0 and rec['terminal']['same_original_handle']
        assert all(e['name']==name for e in events[k:k+3])
        assert all(rec['terminal'][tag]==before[tag] for tag in ('pid','created','image','in_job'))
        assert rec['terminal']['exited']>before['created']
        assert events[k]['peak']==proof['peaks_before_release'][name]
        handles.add(rec['original'])
        per_role[name]=dict(birth=before,terminal=rec['terminal'],exit=rec['exit'],
                  observed_peak_before_release=events[k]['peak'],elapsed_filetime_ticks=rec['terminal']['exited']-before['created'])
    assert len(handles)==2 and len({actor['pid'],offer['writer'],offer['collector']})==3
    assert check['writer']==proof['original_processes']['writer']
    assert ack['collector']==check['collector']['pid']==events[10]['reader']['pid']
    assert events[10]['reader']==measured['collector']==check['collector']
    return per_role
verified=confirm(r)
rejections=[]
for fault in ('pid','creation','nonzero','release_before_readback','EOF','alias','content_digest','short'):
    trial=deepcopy(r)
    term=trial['original_processes']['collector']
    stream=deepcopy(measured['files']['stdout'])
    if fault=='pid':term['terminal']['pid']+=1
    if fault=='creation':term['terminal']['created']+=1
    if fault=='nonzero':term['exit']=2
    if fault=='release_before_readback':trial['events'][11]['at']=trial['events'][10]['at']-1
    if fault=='EOF':stream['EOF']=False
    if fault=='alias':stream['identity']=measured['files']['stderr']['identity']
    if fault=='content_digest':stream['sha256']='0'*64
    if fault=='short':stream['bytes']-=1
    try:
        confirm(trial)
        check_payload('stdout',stream)
    except AssertionError:rejections.append(fault)
    else:raise AssertionError('invalid witness accepted')
cost={}
for key,values in [('controller',r['outer_sdk']),('collector_at_ack',ack['meter'])]:
    assert values['live_handles']==0
    cost[key]={k:values[k]+values['tail_'+k] for k in ('calls','read_requests','write_requests')}
    cost[key].update(clock_reads=values['clock_reads'],peak_handles=values['peak_handles'],
                     process_starts=values['process_starts'],live_handles=values['live_handles'])
total={k:sum(c[k] for c in cost.values()) for k in ('calls','read_requests','write_requests','clock_reads','process_starts')}
assert total['process_starts']==2
assert cost['collector_at_ack']['write_requests']==sum(widths.values())+reference['bytes']==ack['retention']['normal_reserved']
assert sum(widths.values())==measured['meter']['write_requests']
assert cost['controller']['write_requests']==2
files=sorted(x for x in (d/'actual').iterdir() if x.is_file())
files+=sorted(x for x in d.glob('launcher.*') if x.is_file())
inventory=[ref(x,x.read_bytes()) for x in files]
assert len(files)==18
summary=dict(schema='g2-v1192-independent-positive-archive/1',state='VERIFIED_TWO_ORDINARY_ORIGINALS_READER_LIVE_DURING_EXTERNAL_READBACK',
    anchor=ledger,launcher=launcher,scope=plan['plan'],receipt=envelope['receipt'],readback=end,actor=actor,originals=verified,
    source_count=167,held_with_extra_sources=r['source_handles'],inner=measured['files'],outer=outer,
    artifact_inventory=inventory,retained_bytes=sum(f['bytes'] for f in inventory),
    collector_archive_bytes=ack['retention']['normal_reserved'],R2_by_process=cost,selected_R2_and_clock_totals=total,
    controller_observation_ns=r['observed_close_ns']-start,final_readback_ns=end['readback_return_ns']-start,
    controller_exit_observed_ns=launch['end']-start,remaining_work_at_final_readback_ns=work-end['readback_return_ns'],
    remaining_hard_at_controller_exit_ns=hard-launch['end'],negative_controls=rejections,ordinary_remaining=0,
    scope_limits=r['limits']+['The clocks belong to two processes. The sum is not a per-process ceiling. Inventory excludes the three inputs and this external audit.',
    'The external receipt is written after return from the harness. Nested original process bindings are stronger than this final launcher observation.',
    'The V1188 timeout fixture is separate and remains unverified.'],
    formal_role_starts=0,formal_native_starts=0,formal_native_remaining=1,formal_dispatch_allowed=False,
    formal_R56='NOT_RUN',formal_28_54='NOT_RUN',goal_complete=False)

out=HERE/'normal_pair.actual.json'
body=encode(summary)
if out.exists():assert out.read_bytes()==body
else:create(out,body)
print(json.dumps([ref(out,body),ref(Path(__file__),Path(__file__).read_bytes()),total,summary['retained_bytes']]))
