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

import msvcrt
from contextlib import contextmanager
# Load only pre-bound in-memory test definitions, not the matrix runner.
code46=read(r46['program']).decode()
assert digest(code46.encode())=='fa5d4b1f68cc665d41e86d941205f19eafb0aebd2066a29a34f82bd3fbdbe631'
exec(compile(code46[code46.index('harness=read('):code46.index("basecode,base_sig=")],'<held test definitions>','exec'))
subject,signature=definitions(x)
assert signature==r46['revised_tail']
def fid(f):
    info=api.GetFileInformationByHandleEx
    info.argtypes=(wintypes.HANDLE,ctypes.c_int,ctypes.c_void_p,ctypes.c_uint32)
    info.restype=wintypes.BOOL
    data=ctypes.create_string_buffer(24)
    assert info(msvcrt.get_osfhandle(f.fileno()),18,data,24)
    return f'{int.from_bytes(data.raw[:8],"little"):016x}'+data.raw[8:].hex()
class MarkerAdapter(Lab):
    def __init__(self,proc,data,terminal,result):
        super().__init__(subject,ordered=True,widths=(32768,8192))
        self.proc=proc
        self.expected=data
        self.root=HERE/'actual'
        self.env['DIRECTORY']=self.root
        self.env['print']=self.notice
        self.state.result.update(ordinary_data_only=True,observer_terminal=terminal,
            state='ORDINARY_ARCHIVE_PREFIX',observer_exit=proc.returncode)
        for f,body in zip(self.state.captures,data,strict=True):f.raw=body
        self.returned=result
        self.returned['sequence']=[]
        self.original_closed=False
        self.writes=0
        self.control=None
        self.source=None
    def event(self,name):
        self.returned['sequence'].append([name,time.perf_counter_ns()])
    def CloseHandle(self,h):
        name=self.byval[h]
        if name=='observer':
            assert not self.original_closed and stamp(self.proc)==self.returned['terminal']
            self.event('marker_handle_close_issued')
            self.returned['close_issued']=True
            self.proc._handle.Close()
            self.original_closed=True
            self.returned['original_close_returned']=True
            self.event('marker_handle_closed')
        if name=='source_B':
            assert self.original_closed and not self.source.closed and not self.control.closed
            self.source.close()
            assert self.source.closed
            self.event('actual_source_closed')
            self.closing.append(name)
            self.failures.append('INJECTED_AFTER_SOURCE_CLOSE')
            raise OSError('V1447_SOURCE_CLOSE_RETURN_NOT_DELIVERED')
        return super().CloseHandle(h)
    def wait(self,*args,**kw):
        raise AssertionError('NO_POST_RELEASE_WAIT_ALLOWED')
    @contextmanager
    def open(self,path,mode,**opts):
        assert path.parent==self.root and opts['create'] and path.name not in self.opens
        self.opens.append(path.name)
        assert path.name in ('management.observer.stdout.raw','management.observer.stderr.raw','management.unknown.json')
        item=dict(leaf=path.name,body=b'',flushed=False,closed=False,chunks=[])
        self.records[path.name]=item
        self.event('new:'+path.name)
        with path.open('xb',buffering=0)as f:
            assert os.fstat(f.fileno()).st_nlink==1 and f.tell()==0
            item['identity']=fid(f)
            yield NS(file=f,record=item)
        item['closed']=f.closed
        self.event('closed:'+path.name)
    def identity(self,h,path):
        assert h.record['leaf']==path.name and h.record['identity']==fid(h.file)
        return dict(bytes=os.fstat(h.file.fileno()).st_size,identity=h.record['identity'])
    def write(self,h,body):
        assert 0<len(body)<=8192 and self.writes+len(body)<=1089536
        self.writes+=len(body)
        n=h.file.write(body)
        h.record['chunks'].append([len(body),n])
        assert n==len(body)
        h.record['body']+=body
    def flush(self,h):
        h.file.flush()
        os.fsync(h.file.fileno())
        h.record['flushed']=True
        self.event('sync:'+h.record['leaf'])
    def notice(self,line,flush):
        assert flush and not self.reports and not self.control.closed
        assert len(line.encode('ascii'))+2<=1024
        self.reports.append(json.loads(line))
        self.event('notice')
    def inspect(self):
        assert self.original_closed and self.source.closed and not self.control.closed
        receipt={}
        for name,row in self.records.items():
            path=self.root/name
            assert row['closed'] and row['flushed']
            with path.open('rb',buffering=0)as f:
                identity=fid(f)
                assert identity==row['identity'] and os.fstat(f.fileno()).st_nlink==1
                body=f.read(len(row['body']))
                assert body==row['body'] and f.read(1)==b'' and fid(f)==identity
            receipt[name]=dict(**ref(path,body),identity=identity,chunks=row['chunks'],closed=f.closed,EOF=True)
        assert len(set(x['identity']for x in receipt.values()))==3
        for k,file in zip(('stdout','stderr'),self.expected,strict=True):
            assert (self.root/('management.observer.'+k+'.raw')).read_bytes()==file
        self.event('all_reopened_while_control_held')
        self.returned.update(files=receipt,write_requests=self.writes)
def main():
    assert sys.argv[1:]==['--one-source-close-report'] and not (HERE/'inside.intent.json').exists()
    outside=doc(ref(HERE/'outside.intent.json',(HERE/'outside.intent.json').read_bytes()))
    assert outside['anchor']==ledger and outside['owner_pid']==os.getppid() and outside['marker']==marker
    assert outside['experiment']==make(Path(__file__)) and outside['staging']==m45 and outside['controls']==m46
    (HERE/'actual').mkdir()
    launch=put('inside.intent.json',dict(marker=marker,subject=xm,scope=scope,ordinary_pid=os.getpid(),max_markers=1,
        formal_native_starts=0,automatic_retries=0))
    report=dict(state='UNKNOWN_NO_RETRY',start=launch,ordinary_pid=os.getpid(),ordinary_remaining=0,close_issued=False,
        original_close_returned=False,formal_native_starts=0,automatic_retries=0,protected_writes=0,formal_credit=0)
    child=None
    try:
        with subprocess.Popen([sys.executable,'-I','-S','-B','-u','-X','utf8',marker['path'],'--ordinary-stream-markers'],
                    stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,close_fds=True) as child:
            before=stamp(child)
            report['birth']=put('marker.birth.json',dict(original=before,at=time.perf_counter_ns(),start=launch))
            try:out,err=child.communicate(input=b'G',timeout=10)
            except subprocess.TimeoutExpired:
                report['late']=True
                out,err=child.communicate()
            term=stamp(child)
            report.update(terminal=term,stdout_eof=child.stdout.closed,stderr_eof=child.stderr.closed,
                exit=child.returncode,terminal_at=time.perf_counter_ns(),stdout=save('marker.stdout.raw',out),stderr=save('marker.stderr.raw',err))
            assert {**term,'exited':'0'}==before and int(term['exited'])>int(term['created'])
            assert report['exit']==0 and report['stdout_eof'] and report['stderr_eof'] and 'late'not in report
            assert out==bytes(range(256))*128 and err==bytes(reversed(range(256)))*32
            lab=MarkerAdapter(child,[out,err],term,report)
            with Path(scope['path']).open('rb',buffering=0)as guard:
                lab.control=guard
                f=Path(marker['path']).open('rb',buffering=0)
                lab.source=f
                try:
                    assert digest(f.read(marker['bytes']+1))==marker['sha256']
                    report['held_source_id']=fid(f)
                    report['control_id']=fid(guard)
                    result=lab.run()
                    report['test']=result
                    assert result['outcome']=='PARK_REQUESTED' and result['events']==['INJECTED_AFTER_SOURCE_CLOSE']
                    assert not result['waits'] and not result['charged_waits'] and result['confirmed']==[True,True]
                    assert result['unknown']['extra']['issue']==dict(type='OSError',message='V1447_SOURCE_CLOSE_RETURN_NOT_DELIVERED',release_step='sources')
                    assert result['unknown']['extra']['ordinary_data_only'] is True and f.closed
                    report['source_close_returned']=True
                    lab.inspect()
                    assert fid(guard)==report['control_id']
                finally:
                    if not f.closed:f.close()
            lab.event('fixture_guard_returned')
            report['guard_closed']=guard.closed
        report['state']='OBSERVED_SINGLE_SOURCE_CONFIRMATION_FAULT_AND_RAW_CUSTODY'
    except BaseException:
        import traceback
        report['issue']=traceback.format_exc()[-1800:]
    finally:
        if child is not None and child.returncode is not None and not report['close_issued']:
            report['close_issued']=True
            child._handle.Close()
            report['original_close_returned']=True
            report['fixture_fallback']=True
    receipt=put('inside.actual.json',report)
    print(json.dumps(dict(state=report['state'],receipt=receipt)))
    return 2 if 'issue'in report else 0
if __name__=='__main__':raise SystemExit(main())
