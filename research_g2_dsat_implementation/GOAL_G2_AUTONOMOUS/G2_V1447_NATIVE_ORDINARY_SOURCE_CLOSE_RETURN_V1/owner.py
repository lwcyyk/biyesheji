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

scope=checked(HERE/'SCOPE.md','aefc48efe4a7458b16f5adc1e026951dbc36f6517e213f027f492e717edd2ba6')
marker=checked(HERE/'marker.py','2a1ee08d24bb955dbb6ac0f159d8183c9b391e5ade3d98ed3810ea0aaad3b73b')
program,=[item for item in plan['runtime_sources'] if Path(item['path']).name.lower()=='python.exe']
assert program['sha256']=='467014615a5255aca450ae88100dd2caf887da87657f00e3c2171ec44a685aec'
import sys,time,subprocess,ctypes,types
from ctypes import wintypes
from contextlib import ExitStack
api=ctypes.WinDLL('kernel32.dll',use_last_error=True)
api.GetProcessTimes.argtypes=[wintypes.HANDLE]+[ctypes.POINTER(ctypes.c_ulonglong)]*4
api.GetProcessTimes.restype=wintypes.BOOL
api.GetProcessId.argtypes=[wintypes.HANDLE]
api.GetProcessId.restype=wintypes.DWORD
def stamp(child):
 times=[ctypes.c_ulonglong() for _ in range(4)]
 h=wintypes.HANDLE(int(child._handle))
 assert api.GetProcessTimes(h,*(ctypes.byref(t) for t in times))
 assert api.GetProcessId(h)==child.pid
 return dict(pid=child.pid,created=str(times[0].value),exited=str(times[1].value))


def save(name,raw):
    q=HERE/name
    create(q,raw)
    return ref(q,raw)
def put(name,v):return save(name,encode(v))

assert Path(sys.executable)==Path(program['path']) and sys.version_info[:2]==(3,14)
assert __debug__ and not ctypes.windll.shell32.IsUserAnAdmin()
def main():
    assert sys.argv[1:]==['--ordinary-source-close-once'] and not (HERE/'actual').exists() and not (HERE/'outside.intent.json').exists()
    test=checked(HERE/'local.py','602b51d678fb307ddba7efa642a7add924fd8ca92f070e03b4a325aa3a891f86')
    anchor=scope
    keeper=doc(a['r56_V1229_to_V1232_grouped_comparison']['groups'])['helper']
    guard=types.ModuleType('_regular_held_files')
    guard.__file__=keeper['path']
    exec(compile(read(keeper),keeper['path'],'exec'),guard.__dict__)
    stmt=put('outside.intent.json',dict(staging=m45,before=m44,controls=m46,marker=marker,anchor=ledger,program=program,experiment=test,scope=anchor,
         source=ref(Path(__file__),Path(__file__).read_bytes()),owner_pid=os.getpid(),ordinary_test_count=1,helper=keeper,
         automatic_retries=0,formal_starts=0))
    record=dict(anchor=ledger,intent=stmt,state='UNKNOWN_NO_RETRY',ordinary_remaining=0,formal_native_starts=0,
         formal_native_remaining=1,formal_R47_starts=0,formal_dispatch_allowed=False,automatic_retries=0)
    try:
        with ExitStack() as stack:
            objects=[]
            for item in (program,m44,m45,m46,xm,xb,test,marker,anchor,stmt,keeper,r44['statement'],r44['program'],r46['program'],sdkref,m0['previous'],m0['local'],order['candidate']):
                path=Path(item['path'])
                fd,h=guard.original_source(stack,path)
                facts,meter=guard.check_body(fd,h)
                assert all(facts[k]==item[k] for k in ('sha256','bytes')) and os.fstat(fd).st_nlink==1
                objects.append((fd,h,dict(path=str(path),**facts,**meter)))
            assert len({r['identity'] for _,_,r in objects})==18
            record['guard']=put('outside.guard.json',dict(records=[r for _,_,r in objects],held_at=time.perf_counter_ns()))
            t=time.perf_counter_ns()
            with subprocess.Popen([program['path'],'-I','-S','-B','-u','-X','utf8',test['path'],'--one-source-close-report'],
                stdout=subprocess.PIPE,stderr=subprocess.PIPE,stdin=subprocess.DEVNULL,close_fds=True) as child:
                birth=stamp(child)
                record['start']=put('outside.start.json',dict(original=birth,observed=time.perf_counter_ns()))
                late=False
                try:out,err=child.communicate(timeout=30)
                except subprocess.TimeoutExpired:
                    late=True
                    put('outside.cutoff.json',dict(state='UNKNOWN_NO_RETRY',start=record['start']))
                    out,err=child.communicate()
                end=stamp(child)
                eof=child.stdout.closed and child.stderr.closed
                code=child.returncode
            child._handle.Close()
            record.update(terminal=end,elapsed_ns=time.perf_counter_ns()-t,original_close_returned=True,
                stdout=save('outside.stdout.raw',out),stderr=save('outside.stderr.raw',err),
                pipes_read_to_end=eof,exit=code,late=late)
            assert int(birth['created'])<int(end['exited']) and birth['created']==end['created'] and birth['pid']==end['pid']
            assert birth['exited']=='0' and code==0 and not late and not err and eof
            control=json.loads(out)
            result=doc(control['receipt'])
            assert result['ordinary_pid']==end['pid']
            assert result['state']==control['state']=='OBSERVED_SINGLE_SOURCE_CONFIRMATION_FAULT_AND_RAW_CUSTODY'
            record['receipt']=control['receipt']
            for fd,h,row in objects:
                assert guard.file_id(h)==row['identity'] and os.fstat(fd).st_size==row['bytes']
            record['verified_after_terminal']=time.perf_counter_ns()
        record.update(state='ORDINARY_REAL_MARKER_ARCHIVE_CLOSED',guard_returned=time.perf_counter_ns())
    except BaseException:
        import traceback
        record.update(issue=traceback.format_exc()[-1300:])
    saved=put('outside.actual.json',record)
    print(json.dumps([saved,record['state'],record.get('issue')]))
    return 2 if 'issue' in record else 0
if __name__=='__main__':raise SystemExit(main())

