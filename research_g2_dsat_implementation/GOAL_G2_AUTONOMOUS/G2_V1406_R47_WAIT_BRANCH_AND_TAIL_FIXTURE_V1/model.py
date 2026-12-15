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
ledger=checked(ROOT/"G2_V1403_PARTIAL_LEDGER_V1.json","a4591969a9b09ac526a9557462bc64fd9f7f7e516939e09a96342f4bd1974225")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1403'
assert prior['acceptance']['sha256']=='e6049477434b77b12c53e9e26a096d422c485563b71ebcd0f95cadd27658307c'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

import ast
def make(p):return ref(p,p.read_bytes())
def acc(term):
    x,=[v for k,v in a.items()if term in k];return x
def d(n):
    p,=[p for p in ROOT.glob(f'G2_V{n}_*')if p.is_dir()];return p
def at(n,name):return (d(n)/name).read_text('utf8')
def pick(t,k):return next(n for n in t.body if getattr(n,'name',None)==k)
def show(s,i,j):print('\n'.join(f'{n} {t[:180]}' for n,t in enumerate(s.splitlines(),1)if i<=n<=j))
def match(s,*terms):return [(n,t[:160]) for n,t in enumerate(s.splitlines(),1)if any(k in t for k in terms)]
prior_loop=acc('r47_V1358')
study=doc(prior_loop['current'])
price=doc(prior_loop['independent'])
sref=study['supervisor']
s=read(sref).decode('utf8')
source_tree=ast.parse(s)
driver_ref=study['driver']
drv=read(driver_ref).decode()
lock,roster,policy=map(doc,study['control'])
assert sref['sha256']==policy['supervisor_sha256']==roster['supervisor_sha256']
assert all(v['approved'] is False and v['execution_authorized'] is False for v in (policy,roster,lock))
assert not any(t['approved_maximum'] for t in policy['resources'])
assert study['formal_approved_resources']==a['formal_approved_resources']
assert not study['formal_dispatch_allowed']
numbers=doc(study['review'])['based_on_old_draft_except_these_two_fields']

mref=checked(d(1405)/'candidate.json','081ef9275c4ce59121d084ed3f6e1a169f6e130a04f0be0119438d8eeb35a312')
meta=doc(mref)
assert meta['anchor']==ledger and meta['reference']==sref
sep=read(meta['statement'])
t=read(meta['candidate']).decode()
tree=ast.parse(t)

# Execute the unmodified supervisor function with in-memory handles, streams and time.
# No real WinDLL, process/file launches, native bindings, policy admission or T20 files.
from types import SimpleNamespace as NS
from collections import Counter
import base64, ctypes, hashlib, stat, subprocess
F=10_000_000
W=90*F
R=115*F
START=12_000_000
class FakeDll:
    def __init__(self,lab): self.lab=lab
    def __getattr__(self,name):
        def f(*args):return self.lab.native(name,*args)
        return f
class Memory:
    def __init__(self,lab):
        self.closed=False
        self.lab=lab
        self.records=[]
    def __truediv__(self,name):return self
    def mkdir(self,**kw):pass
    def open(self,*args,**kw):return self
    def write(self,data):
        self.records.append(data)
        return len(data)
    def fileno(self):return 41
    def flush(self):pass
    def close(self):self.closed=True
def inert(node):
    return ast.Module([x for x in node.body if isinstance(x,(ast.Assign,ast.ClassDef,ast.FunctionDef))],type_ignores=[])
def kit(node):
    env=dict(Path=Path,ctypes=ctypes,stat=stat,subprocess=subprocess,hashlib=hashlib,base64=base64,json=json)
    exec(compile(inert(node),'<held-definitions>','exec'),env)
    return env
current,previous=map(kit,(tree,source_tree))
class Lab:
    def __init__(self,key,mode='exit',signal_at=1,offset=1,pre=5191,cap=8192,raw=(0,0),
            chunks=4096,correct=0,legacy=False,late_signal=False,exit_code=0,lag=0):
        self.key=key
        self.mode=mode
        self.signal_at=signal_at
        self.now=offset
        self.raw=[bytes([97+i])*n for i,n in enumerate(raw)]
        self.source=self.raw.copy()
        self.limit=chunks
        self.state=previous if legacy else current
        self.pre,self.cap=pre,cap
        self.correct,self.late_signal,self.exit_code=correct,late_signal,exit_code
        self.lag=lag
        self.log=[]
        self.clean=[]
        self.closes=[]
        self.waits=[]
        self.cuts=[]
        self.error=0
        self.exit=False
        self.pipes=0
        self.t20=0
        self.failure=[]
        self.memory=Memory(self)
        self.active_ctl=None
    def native(self,name,*args):
        self.log.append(name)
        self.error=0
        if name=='QueryPerformanceCounter':
            args[0]._obj.value=START+self.now
            self.now+=1
        elif name=='QueryPerformanceFrequency':args[0]._obj.value=F
        elif name=='GetCurrentProcess':return 100
        elif name=='GetCurrentProcessId':return 17
        elif name=='IsProcessInJob':args[2]._obj.value=int(args[0]==31)
        elif name=='CreatePipe':
            args[0]._obj.value=21+2*self.pipes
            args[1]._obj.value=22+2*self.pipes
            self.pipes+=1
        elif name=='CreateJobObjectW':return 11
        elif name=='CreateFileW':return 20
        elif name=='SetInformationJobObject':self.jlim=args[2]._obj.BasicLimitInformation.LimitFlags
        elif name=='QueryInformationJobObject':
            if args[1]==9:
                obj=args[2]._obj.BasicLimitInformation
                obj.LimitFlags=self.jlim
                obj.ActiveProcessLimit=1
        elif name=='InitializeProcThreadAttributeList' and args[0] is None:
            args[3]._obj.value=128
            self.error=122
            return 0
        elif name=='CreateProcessW':
            pi=args[-1]._obj
            pi.hProcess=31
            pi.hThread=32
            pi.dwProcessId=91
        elif name=='QueryFullProcessImageNameW':args[2].value=str(self.state['PYTHON'])
        elif name=='TerminateJobObject':
            self.cuts.append(self.now)
            if self.mode=='cuterror':
                self.error=5
                return 0
        elif name=='CloseHandle':
            assert args[0] not in self.closes
            self.closes.append(args[0])
        elif name=='PeekNamedPipe':
            i={21:0,23:1}[args[0]]
            if self.mode=='peekerr' and self.log.count(name)==1:
                self.error=5
                return 0
            if self.exit and not self.raw[i] and self.mode!='stall':
                self.error=109
                return 0
            args[4]._obj.value=min(self.limit,len(self.raw[i]))
        elif name=='ReadFile':
            i={21:0,23:1}[args[0]]
            v=self.raw[i][:args[2]] if self.mode!='zero' else b''
            self.raw[i]=self.raw[i][len(v):]
            args[1].raw=v
            args[3]._obj.value=len(v)
        elif name in ('NtWaitForSingleObject','WaitForSingleObject'):
            assert args[0]==31
            nth=len(self.waits)+1
            high=name.startswith('Nt')
            if high:
                units=-args[2]._obj.value
                assert args[1]==0 and 0<units<=F
                assert units<=((R if self.cuts else W)-(self.now-1))
            else:units=args[1]*10_000
            self.waits.append((name,units,self.now))
            if high and self.mode=='waiterr':
                return -1073741816
            if self.mode=='noexit':
                self.now+=units
                return 258
            if nth==self.signal_at or (self.cuts and self.mode!='longcut'):
                if self.late_signal:self.now=W
                elif self.lag:self.now+=self.lag
                self.exit=True
                return 0
            if self.correct and high and nth%2:
                self.now+=units//2
            elif self.mode!='twice':self.now+=units
            return 258
        elif name=='GetExitCodeProcess':
            assert self.exit and args[0]==31
            args[1]._obj.value=self.exit_code if not self.cuts else 1
        elif name=='K32GetProcessMemoryInfo' and self.mode=='memerr' and self.exit:
            self.error=5
            return 0
        elif name not in ('GetProcessTimes','SetHandleInformation','InitializeProcThreadAttributeList',
               'UpdateProcThreadAttribute','DeleteProcThreadAttributeList','ResumeThread',
               'GetProcessIoCounters','K32GetProcessMemoryInfo'):
            raise AssertionError(name)
        return 1
    def t20fake(self,_root,meter):
        self.t20+=1
        for _ in range(270):meter.call('readback-control','metadata',lambda:True)
        meter.admit()
        return {'state':'SIMULATED_270_PLUS_ONE_ONLY'}
    def sync(self,_fd):
        if self.mode=='syncerr' and len(self.memory.records)==5:
            raise OSError('SYNTHETIC_SYNC')
    def failure_write(self,fd,buf):
        self.failure.append(json.loads(buf))
        return len(buf)
    def run(self):
        lab=self
        env=self.state
        orig=env['WindowsApi']
        class Api(orig):
            def __init__(self,*args):
                super().__init__(*args)
                lab.active_ctl=self
            def call(self,name,*args,cleanup=False):
                start=len(lab.log)
                try:return super().call(name,*args,cleanup=cleanup)
                finally:
                    if cleanup and len(lab.log)>start:lab.clean.append(name)
        class Bind:
            @staticmethod
            def WinDLL(name,**opts):
                assert name in ('ntdll.dll','kernel32.dll')
                return FakeDll(lab)
            @staticmethod
            def set_last_error(value):lab.error=value
            @staticmethod
            def get_last_error():return lab.error
            def __getattr__(self,k):return getattr(ctypes,k)
        env.update(WindowsApi=Api,ctypes=Bind(),checked_path=lambda *args,**kwargs:self.memory,
            sys=NS(getwindowsversion=lambda:NS(major=10,build=12345)),
            os=NS(name='nt',O_BINARY=0,fsync=self.sync,write=self.failure_write,
                fstat=lambda fd:NS(st_mode=stat.S_IFREG,st_nlink=1,st_size=0,st_dev=21,st_ino=31)),
            msvcrt=NS(setmode=lambda *args:0),read_t20_terminal_evidence=self.t20fake)
        io=env['ExplicitIO']()
        cfg=dict(_explicit_io=io,_windows_build=12345,output_root='memory',_t20_driver_output_root='memory',
            observer=dict(max_samples=128,max_drain_chunks=4,poll_ms=1000,pipe_chunk_bytes=4096,
                pipe_buffer_bytes=16384,max_api_calls=self.cap,attribute_buffer_bytes=4096),
            evidence=dict(witness_bytes=524288,failure_reserve_bytes=98304,max_record_bytes=98304,
                stdout_raw_bytes=16384,stderr_raw_bytes=8192,failure_stdout_bytes=1024),
            t20_parent_readback_limits=dict(calls=270,read_requested_bytes=131081),
            resources=[None]*4+[dict(approved_maximum=numbers['R5'])],job=dict(commit_limits_enabled=False),
            _source_lock_sha256='0'*64,_policy_sha256='1'*64,_validated_reads=0,_pre_qpc_cost={},
            _source_read_records=[],child_argv=['simulation'])
        try:
            status=env['supervise'](cfg,START,F,dict(QueryPerformanceCounter=self.pre-1,QueryPerformanceFrequency=1))
        finally:env['WindowsApi']=orig
        parsed=[]
        lanes={'CHILD_STDOUT':b'','CHILD_STDERR':b''}
        for idx,buf in enumerate(self.memory.records,1):
            rec=json.loads(buf)
            assert idx==rec['seq']
            if idx>1:assert rec['previous_sha256']==parsed[-1]['sha256']
            h=rec.pop('sha256')
            assert digest(env['canonical'](rec))==h
            rec['sha256']=h
            parsed.append(rec)
            if rec['stage'] in lanes:
                b=base64.b64decode(rec['value']['base64'],validate=True)
                assert len(b)==rec['value']['raw_bytes']
                lanes[rec['stage']]+=b
        final=parsed[-1]['value'] if parsed and parsed[-1]['stage']=='FINAL_RECEIPT' else {}
        err=final.get('primary_error') or {}
        counts=Counter(self.log)
        assert sum(self.active_ctl.counts.values())==len(self.log)+self.pre<=self.cap
        assert len(self.cuts)<=1 and len(self.clean)<=32
        assert self.memory.closed
        assert sum(map(len,self.memory.records))<=524288
        assert self.closes and set(self.closes)=={11,20,21,22,23,24,31,32},(self.key, self.closes,err)
        for v,x in zip(lanes.values(),self.source):assert x.startswith(v)
        if status==0:
            assert not self.failure and self.t20==1 and not self.cuts and not err
            assert list(lanes.values())==self.source and all(final['stdio_eof_confirmed'].values())
        return dict(case=self.key,result=status,error=err.get('message'),calls=len(self.log)+self.pre,post_preflight=len(self.log),
            api=dict(counts),cleanup_flags=len(self.clean),cleanup_by_name=dict(Counter(self.clean)),samples=sum(
                r['stage'].startswith('RESOURCE_') for r in parsed),waits=len(self.waits),zero=sum(w[1]==0 for w in self.waits),
            first_ticks=self.waits[0][1] if self.waits else None,last_ticks=self.waits[-1][1] if self.waits else None,
            cut_tick=self.cuts,terminal=self.exit,exit_query=counts['GetExitCodeProcess'],t20=self.t20,
            eof=final.get('stdio_eof_confirmed'),raw=list(map(len,lanes.values())),witness_bytes=sum(map(len,self.memory.records)),
            chain_end=parsed[-1]['sha256'],final=bool(final),fallback=len(self.failure),fallback_record=self.failure,
            cleanup_errors=[r['operation'] for r in final.get('cleanup_errors',[])],closed=len(self.closes))

cases=[Lab('baseline',legacy=True,offset=W-9999,signal_at=999),Lab('residual',offset=W-9999,signal_at=999),
    Lab('normal'),Lab('raw_max',raw=(16384,8192)),Lab('long',signal_at=90),Lab('long_raw',signal_at=90,raw=(16384,8192)),
    Lab('early',correct=1,signal_at=180),Lab('twice',mode='twice',signal_at=999),Lab('nt_status',mode='waiterr'),
    Lab('late',late_signal=True,raw=(8192,4096)),Lab('cut',signal_at=999),Lab('delayed_exit',mode='longcut',signal_at=115),
    Lab('noexit',mode='noexit',signal_at=999),Lab('correct_noexit',mode='longcut',correct=1,signal_at=999),
    Lab('failed_terminate',mode='cuterror',signal_at=999),Lab('memory',mode='memerr'),
    Lab('silent_tail',mode='stall'),Lab('short',mode='zero',raw=(1,1)),Lab('first_peek',mode='peekerr',raw=(4,9)),
    Lab('first_sync',mode='syncerr',raw=(4,9)),Lab('nonzero',exit_code=5)]

cases+= [Lab(f'head_{k}',cap=k) for k in (5609,5610,5611,5612,5613,5614)]
cases+= [Lab(f'mixed_{k}',mode='longcut',signal_at=230,raw=(16384,8192),correct=1,cap=k)for k in (8192,8245,8246)]
cases+= [Lab('fragmented',raw=(2048,91),chunks=51),Lab('max_tail_fragmented',raw=(16384,8192),chunks=1)]
rows=[c.run()for c in cases]
by={r['case']:r for r in rows}

def isolated():
    lab=Lab('residual5000',signal_at=999)
    x=lab.state
    class Tick:
        frequency=F
        def elapsed_ticks(self):
            v=lab.now
            lab.now+=1
            return v
    api=NS(call=lambda k,*xs:(lab.native(k,*xs),0))
    child=x['ChildProcessController'](api,None,Tick())
    child.process=31
    lab.now=W-5000
    end=child.wait_period(1000,90)
    assert end>=W and lab.waits==[('NtWaitForSingleObject',5000,W-4999)]
    return dict(initial_remaining=5000,after_decision_clock_reads=lab.now-end,additional_waits=len(lab.waits),
        observed_tick=end,integer_ms_baseline_minimum=5000,saved=4998)
assert by['baseline']['zero']==126 and by['baseline']['error']=='SUPERVISOR_API_BUDGET_EXCEEDED'
assert by['residual']['cut_tick'][0]>=W and by['residual']['samples']==4
assert by['normal']['calls']==5594 and by['long_raw']['calls']==7695
assert by['early']['waits']==180 and by['early']['samples']==92 and not by['early']['result']
assert by['mixed_8192']['error']=='SUPERVISOR_API_BUDGET_EXCEEDED'
assert by['mixed_8245']['cleanup_errors']==['FINAL_JOB_QUERY'] and not by['mixed_8246']['cleanup_errors']
assert by['mixed_8246']['result']==1 and by['mixed_8246']['calls']==8227
assert by['head_5609']['error']=='T20_PARENT_QPC_ALLOWANCE' and not by['head_5609']['t20']
for j in range(5610,5614):
    r=by['head_'+str(j)]
    assert r['result']==r['t20']==1 and r['cleanup_errors']==['FINAL_JOB_QUERY']
assert by['head_5614']['result']==0
for label,msg in {'twice':'WAIT_INTERVAL_UNCONFIRMED','nt_status':'PROCESS_NTWAIT_STATUS_C0000008',
     'late':'WORK_EXIT_NOT_CONFIRMED_IN_TIME','silent_tail':'TERMINAL_PIPE_STALLED','memory':'TERMINAL_MEMORY_INCOMPLETE',
     'short':'PIPE_NO_PROGRESS','max_tail_fragmented':'SUPERVISOR_API_BUDGET_EXCEEDED'}.items():
    assert by[label]['error']==msg and by[label]['result']==1 and by[label]['t20']==0
assert by['noexit']['terminal']==False and not by['noexit']['final']
assert by['first_sync']['fallback_record'][0]['witness_uncertain']>0
assert all(r['fallback']==r['result'] and r['exit_query']==int(r['terminal']) for r in rows)
assert not any(r['zero'] for r in rows[1:])
assert max(r['cleanup_flags']for r in rows)==30
assert max(r['samples']for r in rows[1:])==117
report=dict(schema='g2-r47-r1405-model/1',anchor=ledger,inputs=mref,program=make(Path(__file__)),
    scope='Memory replacements for process, pipe, filesystem and native API. Original functions include WindowsApi.call, supervise, drain, sample, append, termination, cleanup and failure frame. Clock starts with 5191 charged preflight calls. Readback replaced with 270 metered controls plus a clock. Draft 128 samples, poll 1000, four pairs per drain.',
    samples_are_simulated=True,site_observations=0,relative=isolated(),
    cases=len(rows),results=rows,
    caveats=['The ordinary guard compares all prior debits, including cleanup-marked debits. The two readers close after T20 but before final ordinary Job queries, with four debits missing from the inherited guard.',
      'Stress splits, early wakes, short streams and upper preflight are selected synthetic inputs. Some post-exit fragments may be impossible on a particular pipe. These are budget obligations, not observed Windows overruns.',
      'SHA chains cover simulated in-memory writes, even a write whose following fsync failed. Only the prefix at a returned sync is considered confirmed. No persistence of simulated frames claimed.',
      'No role or suite executed. Historical UNKNOWN and approved slots unchanged.'],
    formal_dispatch_allowed=False,formal_native_starts=0,formal_native_remaining=1,formal_R47_starts=0,protected_writes=0,automatic_retries=0)
create(HERE/'branches.json',encode(report))
print(make(HERE/'branches.json'),report['cases'],report['relative'])
