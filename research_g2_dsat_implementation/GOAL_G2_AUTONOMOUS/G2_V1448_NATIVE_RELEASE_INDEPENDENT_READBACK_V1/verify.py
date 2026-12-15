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
ledger=checked(ROOT/"G2_V1443_PARTIAL_LEDGER_V1.json","f184c12cdcbb7f30893c60e98865643751e30d87f5720443e4fff37250d91396")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1443'
assert prior['acceptance']['sha256']=='9cb6374ced193b0dbf46fce9d902e6665c15cc3159258cf3826d5e6fe90b7ef7'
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
assert paired["anchor"]["sha256"]=="918ea82ca61d1e296a5adab61458eae06054b4779ea7eb53c0f3d17e53986655" and paired['inputs']==block['input_data']
gg=paired['groups']

m22=checked(d(1422)/'frontier.json','f31b677e54a99e71f2f2f102b6e8cccdf402b3f420e85327c0dd2d8197812018')
frontier=doc(m22)
obsref=acc('native_V1306')['independent']
ob=doc(obsref)
price1352=doc(fields['independent'])

current=doc(acc("native_V1422")['other'])
producer=read(z['installed']['Manager']).decode()
binder=read(z['installed']['Binder']).decode()
observer=read(z['installed']['Observer']).decode()
driver=read(plan['driver']).decode()
model=doc(fields['envelope'])
cand=doc(order['candidate'])

m0=cand['components']['PositiveManager']
b0=cand['components']['LateManagerPlan']
mp=read(m0['local']).decode()
bp=read(b0['local']).decode()
vp=read(model['program']).decode()

sdkref=model['sources']['WindowsHostSDK']
sdktext=read(sdkref).decode()
assert model['sources']['PositiveManager']==m0['previous']==z['installed']['Manager']
assert model['sources']['LateManagerPlan']==b0['previous']==z['installed']['Binder']

m44=checked(d(1444)/'baseline.json','c34edb55f7fb12126fd6ff19ec6c257dcc28015e20207cb20b5d63bd6c038a9b')
r44=doc(m44)
assert r44['anchor']==ledger and r44['worktree']==m0['local'] and r44['installed']==m0['previous']
read(r44['statement'])
assert r44['source_sdk']==sdkref and r44['escaped']==18

m45=checked(d(1445)/'candidate.json','a692120b11a77675dbea5db1e42c4169a7f2f550b144bcbe1f05a59785e6dbc8')
r45=doc(m45)
assert r45['proof']==m44 and r45['anchor']==ledger and not r45['approved']
xm,xb=[r45['components'][k]['local']for k in ('PositiveManager','LateManagerPlan')]
x=read(xm).decode()
y=read(xb).decode()

m46=checked(d(1446)/'controls.json','e8b12fd1b52508ae11bced5f621724de632e0c894e4eb4aa37803c29b5e43aa9')
r46=doc(m46)
assert r46['candidate']==m45 and r46['prior']==m44 and r46['anchor']==ledger

m47=checked(d(1447)/'outside.actual.json','08c2c9900666f9c7f2d7fb448135306b0349169d768ff6735c7fefc10c7d78da')
outer=doc(m47)
inside=doc(outer['receipt'])
scope=doc(outer['intent'])
experiment=inside['test']

import ctypes,msvcrt
def physical(handle):
    func=ctypes.WinDLL('kernel32.dll',use_last_error=True).GetFileInformationByHandleEx
    func.argtypes=[ctypes.c_void_p,ctypes.c_int,ctypes.c_void_p,ctypes.c_uint32]
    func.restype=ctypes.c_int
    buf=ctypes.create_string_buffer(24)
    assert func(msvcrt.get_osfhandle(handle.fileno()),18,buf,24)
    return f'{int.from_bytes(buf.raw[:8],"little"):016x}'+buf.raw[8:].hex()
def confirm(row):
    path=Path(row['path'])
    assert path.resolve()==path
    with path.open('rb',buffering=0)as f:
        head=physical(f)
        assert os.fstat(f.fileno()).st_nlink==1 and head==row['identity']
        body=f.read(row['bytes'])
        assert f.read(1)==b'' and physical(f)==head and len(body)==row['bytes'] and digest(body)==row['sha256']
    assert f.closed
    return body
def stamp(first,last):
    assert first=={**last,'exited':'0'}and int(first['created'])>0
    assert int(last['exited'])>int(first['created'])
    return int(last['created']),int(last['exited'])
assert outer['anchor']==scope['anchor']==ledger and outer['state']=='ORDINARY_REAL_MARKER_ARCHIVE_CLOSED'
assert scope['source']['sha256']=='d7cd855af5ced89906c862e52ed1d75582626587b31619a9d4b2b95750ed7d41'
assert scope['experiment']['sha256']=='602b51d678fb307ddba7efa642a7add924fd8ca92f070e03b4a325aa3a891f86'
assert scope['staging']==m45 and scope['controls']==m46 and scope['before']==m44
assert scope['ordinary_test_count']==1 and not scope['formal_starts'] and not scope['automatic_retries']
for row in (outer,inside):
    assert not(row['ordinary_remaining']or row['automatic_retries']or row['formal_native_starts'])
assert outer['exit']==0 and not outer['late'] and outer['pipes_read_to_end'] and outer['original_close_returned']
assert not read(outer['stderr']) and doc(outer['stdout'])==dict(state=inside['state'],receipt=outer['receipt'])
assert inside['state']=='OBSERVED_SINGLE_SOURCE_CONFIRMATION_FAULT_AND_RAW_CUSTODY'
assert inside['close_issued'] and inside['original_close_returned'] and inside['guard_closed'] and inside['source_close_returned']
assert not any(k in inside for k in ('late','issue','fixture_fallback'))
assert inside['exit']==0 and inside['stdout_eof'] and inside['stderr_eof']
start=doc(outer['start']);marker_start=doc(inside['birth'])
A,B=stamp(start['original'],outer['terminal'])
C,D=stamp(marker_start['original'],inside['terminal'])
assert A<C<D<B and outer['terminal']['pid']==inside['ordinary_pid']!=inside['terminal']['pid']
assert doc(inside['start'])['subject']==xm and marker_start['start']==inside['start']
pins=doc(outer['guard'])
originals={entry['path']:entry for entry in pins['records']}
assert len(originals)==len(set(row['identity']for row in originals.values()))==18
for orig in originals.values():
    confirm(orig)
    assert orig['body_and_EOF_requested']==orig['bytes']+1
assert all(row['path'] in originals and originals[row['path']]['sha256']==row['sha256']for row in
            (m44,m45,m46,xm,xb,m0['previous'],m0['local'],sdkref,scope['experiment'],r44['program'],r46['program']))
assert originals[scope['marker']['path']]['identity']==inside['held_source_id']
assert originals[scope['scope']['path']]['identity']==inside['control_id']
timeline,clock=zip(*inside['sequence'],strict=True)
names=['management.observer.stdout.raw','management.observer.stderr.raw','management.unknown.json']
phases=lambda k:['new:'+k,'sync:'+k,'closed:'+k]
assert list(timeline)==phases(names[0])+phases(names[1])+['marker_handle_close_issued','marker_handle_closed','actual_source_closed']+phases(names[2])+['notice','all_reopened_while_control_held','fixture_guard_returned']
assert list(clock)==sorted(clock)
assert pins['held_at']<start['observed']<marker_start['at']<inside['terminal_at']<clock[0]<=clock[-1]<outer['verified_after_terminal']<=outer['guard_returned']
assert set(inside['files'])==set(names)=={p.name for p in (d(1447)/'actual').iterdir()}
assert experiment['events']==['INJECTED_AFTER_SOURCE_CLOSE'] and experiment['outcome']=='PARK_REQUESTED'
assert not experiment['waits'] and not experiment['charged_waits'] and not experiment['escaped'] and experiment['confirmed']==[True,True]
assert experiment['opens']==names and experiment['closes']==['issuer','entry','observer','pipe_write','pipe_read','source_B']
assert len({q['identity']for q in inside['files'].values()})==3
objects={}
for name,rec in inside['files'].items():
    objects[name]=confirm(rec)
    assert rec['closed'] and rec['EOF'] and all(n==m and 0<n<=8192 for n,m in rec['chunks'])
    assert sum(n for n,_ in rec['chunks'])==len(objects[name])==rec['bytes']
    assert experiment['files'][name]['closed'] and experiment['files'][name]['sync']
assert len(objects[names[-1]])==1448 and sum(map(len,objects.values()))==inside['write_requests']==42408
record=json.loads(objects[names[-1]])
assert record==experiment['unknown'] and record['state']=='UNKNOWN_RETAINED_NO_RETRY'
assert record['reason']=='MANAGEMENT_HANDLE_RETURN_OR_CLOSE_UNKNOWN' and record['extra']['ordinary_data_only']
assert record['extra']['observer_terminal']==inside['terminal'] and record['extra']['observer_exit']==0
assert record['extra']['issue']==dict(type='OSError',message='V1447_SOURCE_CLOSE_RETURN_NOT_DELIVERED',release_step='sources')
assert record['formal_native_starts']==0 and record['automatic_retries']==0
for lane,name,source in zip(['stdout','stderr'],names[:2],[bytes(range(256))*128,bytes(reversed(range(256)))*32],strict=True):
    assert objects[name]==read(inside[lane])==read(record['extra'][lane])==source
    assert all(record['extra'][lane][k]==inside['files'][name][k] for k in ('path','identity','sha256','bytes','EOF'))
notice,=experiment['announcements']
assert notice['archive']['record_returned'] and all(notice['archive'][k]==inside['files'][names[-1]][k]for k in ('identity','bytes','sha256'))
# The preserved classifier is unknown even though the fixture independently knows which handle closed.
assert experiment['remaining']==3==notice['archive']['meter_after_record']['live_handles']
inventory=[make(r)for r in sorted(d(1447).rglob('*'))if r.is_file()]
assert len(inventory)==18
receipt=dict(schema='g2-v1448-ordinary-close-confirmation/1',state='CONFIRMED_ORDINARY_CLOSE_INJECTION_AND_RECOVERY_ONLY',
    anchor=ledger,source=m47,proof=m44,controls=m46,program=make(Path(__file__)),scope=scope['scope'],candidate=m45,inventory=inventory,
    originals=[outer['terminal'],inside['terminal']],exits=[0,0],outputs_EOF=4,original_closes=2,held_inputs=18,outside_confirmed=18,
    archive=inside['files'],final_record=record['state'],phase=record['extra']['issue']['release_step'],
    events=list(timeline),interval_from_marker_exit_observed_to_guard_close_ns=clock[-1]-inside['terminal_at'],
    file_requests=inside['write_requests'],data_chunks=sum(len(q['chunks']) for q in inside['files'].values()),post_release_waits=0,
    limits=['The two real processes are ordinary data measurement and marker processes. Issuer and Entry are placeholders, not executed roles.',
      'The ordinary source file closed successfully. The injected error represents loss of its confirmation, not an observed native CloseHandle failure. The held notice is intercepted in the fixture.',
      'A wait request was intercepted, then the independent fixture verified and released real held inputs. The three outstanding model slots are not a live OS handle observation or proof of long-term custody.',
      'Measured payload excludes fixture logs and the independent marker copies. No new authority binding, protected publication, approval or execution grant.'],
    ordinary_remaining=0,automatic_retries=0,protected_writes=0,formal_native_starts=0,formal_native_remaining=1,
    formal_dispatch_allowed=False,formal_approved_resources=a['formal_approved_resources'],actual_formal_overrun='UNKNOWN')
create(HERE/'verified.json',encode(receipt))
print(make(HERE/'verified.json'),len(inventory),receipt['data_chunks'],receipt['originals'])
