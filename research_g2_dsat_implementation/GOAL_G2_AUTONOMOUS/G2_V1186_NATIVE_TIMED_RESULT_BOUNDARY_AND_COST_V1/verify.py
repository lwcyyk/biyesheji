"""Verify existing receipts and exercise only inert byte and clock boundaries."""
import ast, ctypes, threading
from ctypes import wintypes
from types import SimpleNamespace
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
ledger=checked(ROOT/"G2_V1178_PARTIAL_LEDGER_V1.json","c03681416c35b545f5ebb9b0fa295d8d5439c5ece4bd11149cabcd3a6ae1cb7e")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1178'
assert prior['acceptance']['sha256']=='764d0e605f70879048bcc8c5d8327f7834b9307488db0e9b6394ad200ca19af6'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

if not __debug__:raise RuntimeError('run with assertions enabled')
inputs={}
def take(name,path,sha):
    inputs[name]=checked(ROOT/path,sha)
    return doc(inputs[name])
old=take('V1182_early','G2_V1182_NATIVE_MANAGER_CURRENT_LOCAL_LANE_FIXTURE_V1/early/actual.json',
         '0386084d32cf9b30afd1fc10d66b44965b2e1f0edd122f636594fc6e27c85955')
oldlate=take('V1182_late','G2_V1182_NATIVE_MANAGER_CURRENT_LOCAL_LANE_FIXTURE_V1/late/actual.json',
         '9008d739f791cade573370677da87708bb155c78cb92b1cd81196c75109881a0')
paced=take('V1184','G2_V1184_NATIVE_TIMED_RESULT_PACED_V1/fixture.actual.json',
         '149e6ba9c022ea0801611377765bffcde8fe6194c148b7572f757be3b3f5ebf7')
late=take('V1185','G2_V1185_NATIVE_TIMED_RESULT_CUTOFF_V1/late/actual.json',
         'd00c1375ff6de3e00abe6dc7770cf9ecf70956534b32e4a29942f7896488aec2')
for k,v in [('V1182_early',old),('V1182_late',oldlate),('V1184',paced),('V1185',late)]:
    assert v['formal_native_starts']==v['automatic_retries']==0 and not v['formal_dispatch_allowed']
    spec=doc(v['intent'])
    read(spec.get('checker',spec.get('source')))
    inputs[k+'_intent']=v['intent']
    if k!='V1184':
        assert spec['mode']==v['mode'] and v['observed_event_count']==1 and not v['late_events_accepted']
        assert v['meter']['live_handles']==v['meter']['process_starts']==0
        assert v['closed_ns']<v['tail_until_ns']
        assert len({o['identity'] for o in v['streams'].values()})==2
        assert v['archive_account']['normal_reserved']==sum(o['file']['bytes'] for o in v['streams'].values())
        assert v['meter']['created_files']==2
        for lane,o in v['streams'].items():
            assert o['thread_joined']
            prefix=b'{"event":"FIRST"}\n' if lane=='stdout' else b'error-prefix\n'
            raw=read(o['file'])
            if v['mode']=='early':
                assert raw==prefix and o['initial_eof'] and o['initial_issue'] is None
                continue
            cutoff=doc(v['original_cutoff'])
            assert cutoff['state']=='UNKNOWN_NO_RETRY' and cutoff['pending']==2
            assert not o['initial_eof'] and o['initial_issue']['message']=='CAPTURE_OVERLAPPED_DEADLINE'
            rr=o['late']
            assert rr['state']=='UNKNOWN_NO_RETRY' and rr['EOF'] and rr['first_issue']==o['initial_issue']
            assert rr['work_cutoff_ns']==v['work_until_ns']<=rr['observed_ns']<=cutoff['at']<rr['result_ns']<=rr['completed_ns']<=v['closed_ns']
            suffix=(b'{"event":"LATE_UNUSED","value":"'+b'X'*724+b'"}\n') if lane=='stdout' else bytes(range(256))*5+b'raw'
            assert raw==prefix+suffix and rr['original_returned']==512 and digest(suffix[:512])==rr['original_sha256']
            assert digest(raw)==rr['sha256'] and len(raw)==rr['bytes']
            assert rr['issuing_thread']==cutoff['live_threads'][0 if lane=='stdout' else 1]
            if k=='V1185':assert rr['result_source']=='ORIGINAL_STILL_PENDING'
base=doc(paced['intent'])['evidence']
bind=doc(base['binding'])
inputs['binding']=base['binding']
assert bind['anchor']==ledger and bind['worktree']==paced['worktree_input']==base['reader_source']
assert not bind['protected_published'] and not bind['formal_dispatch_allowed']
assert bind['old']['sha256']==doc(bind['route'])['selected_components']['PositiveManager']['sha256']
assert doc(late['intent'])['binding']==base['binding'] and doc(oldlate['intent'])['binding']==bind['prior_binding']
read(bind['scope'])
assert paced['all_capture_handles_closed'] and paced['worktree_handle_stat_stable']
assert paced['manager']['live_handles']==paced['transport']['live_handles']==paced['manager']['process_starts']==0
assert paced['event_order']==['FIXTURE_OFFER','FIXTURE_TERMINAL']
historical=a['native_V1157_V1158_source_window_and_registration_clock']
inputs['V1157']=historical['actual_fixture']
prior_fixture=doc(inputs['V1157'])
for k in ('stdout','stderr'):
    lane=paced['lanes'][k]
    assert lane['thread_joined'] and lane['EOF'] and lane['issue'] is None
    assert read(lane)==read(prior_fixture['lanes'][k])
    assert read(oldlate['streams'][k]['file'])==read(late['streams'][k]['file'])
assert paced['fixture_write_calls_outside_sdk']=={'stdout':445,'stderr':8192}
def capture_rows(record):
    return {row[0]:row[2:] for row in record['manager_charges']['rows'] if row[1] and 'capture' in row[0]}
meter=capture_rows(paced)
reads= meter['ReadFile_capture_overlapped'][0]
timed=meter['GetOverlappedResultEx_capture'][0]
immediate=meter['GetOverlappedResult_capture'][0]
assert reads==timed+immediate==8639 and timed==8633 and immediate==6
window=read(bind['worktree'])
assert len(window)+1==paced['worktree_read_outside_sdk']
clock_delta=paced['capture_end']['clock_reads']-paced['capture_start']['clock_reads']
assert clock_delta==2+4*timed+3*immediate==34552
assert paced['capture_end']['tail_read_requests']-paced['capture_start']['tail_read_requests']==reads*512+4*(timed+immediate)
assert paced['manager']['clock_reads']==paced['transport']['clock_reads']==38031
assert paced['capture_end']['tail_calls']-paced['capture_start']['tail_calls']==reads+timed+immediate+2
# Compare the explicit reader operations on the same all-signalled schedule. An actual
# timeout poll would add a result attempt, so do not extrapolate these counts to all tails.
timing=doc(a['native_V1169_V1170_conditional_finalization_cost']['result_readback'])
before=historical['selected_clock_composition']['capture_read_result_and_wait_clock_reads']
projection={}
for label,case in timing['clock_scenarios'].items():
    rest=case['at_256_each']-before
    changed=rest+clock_delta-2
    full=rest+4*reads
    projection[label]=dict(replace_only_previous_capture_term=changed,remaining=40000-changed,
        all_pending_success_no_timeout=full,all_pending_remaining=40000-full,
        extra_timeout_queries_fitting_if_only_change=(40000-full)//2)
assert [projection[k]['remaining'] for k in ('positive','positive_then_guard_close_failure')]==[32,23]

# Simulate a signal that returns exactly on the boundary. The original operation
# has completed, so no second GetOverlappedResult or replay is permitted.
names={'OverlappedPacket','OverlappedByteReader','ERROR_BROKEN_PIPE','ERROR_IO_PENDING','require','settle_manager_pending_read'}
tree=ast.parse(window)
rows=[n for n in tree.body if getattr(n,'name',None) in names or isinstance(n,ast.Assign)
      and any(getattr(t,'id',None) in names for t in n.targets)]
assert len(rows)==len(names)
class Boundary(Exception):pass
class Errors:
    code=0
    def get_last_error(self):return self.code
    def __getattr__(self,k):return getattr(ctypes,k)
errors=Errors()
ns=dict(ctypes=errors,wintypes=wintypes,threading=threading,sha256=sha256)
exec(compile(ast.Module(body=rows,type_ignores=[]),bind['worktree']['path'],'exec'),ns)
def control(body,at,mutate=False):
    clock=[99]
    charges=[]
    width_seen=[]
    writes=[]
    def charge(name,**kw):charges.append(name)
    def read_pipe(handle,buffer,size,unused,packet):
        writes.append(size)
        if len(writes)>1:
            errors.code=109
            return False
        buffer.raw=body+b'\0'*(size-len(body))
        errors.code=997
        return False
    def receive(handle,packet,width,ms,alert):
        assert not width_seen and not alert
        width_seen.append(ms)
        width._obj.value=len(body)
        clock[0]=at
        errors.code=0 if body else 109
        return bool(body)
    reader=object.__new__(ns['OverlappedByteReader'])
    reader.pending=reader.first_cutoff=reader.late=reader.late_error=reader.unarchived=None
    reader.sdk=SimpleNamespace(moment_ns=lambda:clock[0],WAIT_TIMEOUT=258,need=ns['require'],HostUnknown=Boundary)
    budget=SimpleNamespace(charge=charge,tail_until_ns=300,work_until_ns=100,retained=[])
    reader.api=SimpleNamespace(budget=budget,ReadFile=read_pipe)
    reader.kernel=SimpleNamespace(GetOverlappedResultEx=receive)
    reader.work_fence=100
    reader.event=SimpleNamespace(value=12,closed=False)
    reader.pipe=SimpleNamespace(value=13,closed=False)
    try:ret=reader.read(reader.pipe,512,tail=True)
    except Boundary as exc:
        assert at>=100 and str(exc)=='CAPTURE_OVERLAPPED_DEADLINE'
        c=SimpleNamespace(handle=reader.pipe,issue=dict(message=str(exc)),cap=8192,raw=bytearray())
        if mutate:
            reader.first_cutoff['thread']+=1
            try:ns['settle_manager_pending_read'](c,reader)
            except ValueError as error:
                assert str(error)=='CAPTURE_ORIGINAL_READ_REQUIRED' and budget.retained==[reader]
                return dict(boundary=at,refused=str(error),retained=True)
            raise AssertionError('accepted wrong owner')
        ns['settle_manager_pending_read'](c,reader)
        assert bytes(c.raw)==body and reader.late['result_source']=='SAVED_COMPLETION'
        assert reader.late['EOF'] and reader.late['state']=='UNKNOWN_NO_RETRY'
        state='SAVED_COMPLETION_UNKNOWN'
    else:
        assert ret==body and at<100 and reader.first_cutoff is None
        state='WORK_RETURN'
    assert reader.pending is None and not budget.retained and len(width_seen)==1
    assert len(writes)==1+int(at>=100 and bool(body))
    assert not any('same_read' in k or 'GetOverlappedResult_capture' in k for k in charges)
    return dict(boundary=at,returned=len(body),state=state,read_attempts=len(writes),timed_queries=len(width_seen))
controls=[control(body,at) for body in (b'abc',b'') for at in (99,100,101)]+[control(b'abc',100,True)]
record=dict(schema='g2-v1186-timed-result-ordinary-controls/1',state='VERIFIED_WORKTREE_COMPONENT_ONLY',
    anchor=ledger,inputs=inputs,manager=bind['worktree'],ordinary_paced=dict(read_attempts=reads,timed_result_calls=timed,
        immediate_result_calls=immediate,reader_clock_cost=clock_delta-2,writer_close_clock_cost=2,
        fixture_shared_clock=paced['manager']['clock_reads'],remaining=paced['remaining_clock_reads'],
        outside_sdk_worktree_read=paced['worktree_read_outside_sdk'],
        V1181_same_signals_conditional_clocks=5*timed+2*immediate,
        selected_V1183_fixture_clock_scenarios=projection),
    late=dict(state=late['state'],first=late['original_cutoff'],streams=late['streams'],final_live_handles=late['meter']['live_handles'],
              closure_after_work_ns=late['closed_ns']-late['work_until_ns'],late_events_accepted=late['late_events_accepted']),
    simulated_boundaries=controls,formal_approved_resources=a['formal_approved_resources'],
    scope=['Current worktree byte reader with V1058 original protected roster; no protected publication or formal qualification.',
           'A comparison using previous registration and serialization terms is conditional arithmetic, not a same-build upper bound.',
           'The two local pipe cases do not test manager exit, a nonreturning writer or an independent live custodian.',
           'The last 7 boundary cases use simulated clocks and memory. No physical kernel timing is inferred from these cases.'],
    formal_native_starts=0,formal_native_remaining=1,formal_dispatch_allowed=False,formal_R56='NOT_RUN',formal_28_54='NOT_RUN',
    role_starts=0,protected_writes=0,automatic_retries=0,actual_formal_overrun='UNKNOWN')

target=HERE/'timed_result.actual.json'
body=encode(record)
if target.exists():assert target.read_bytes()==body
else:create(target,body)
print(json.dumps([ref(target,body),ref(Path(__file__),Path(__file__).read_bytes()),record['ordinary_paced']]))
