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
ledger=checked(ROOT/"G2_V1361_PARTIAL_LEDGER_V1.json","7e307271f5a480f9d87e78d13a773e8a6bed699b2bac2f37950583d05d95679b")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1361'
assert prior['acceptance']['sha256']=='ffdb53bf8b4365c02fd73da677d0837ecbba26bf14bf5229bc71e684bcab43a1'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

import ast,sys
def take(p):return ref(p,p.read_bytes())
scope=checked(HERE/'SCOPE.md','943f66a0b264239a06203c5059403bf4c770dba0a2d588fa2f96c908743b974e')
script=checked(HERE/'reader.py','52d61b57a60eb682ef6569668f34b2289bc14f63dc6b4e8bef462a22b486bb80')
compile(read(script),'reader.py','exec')
causal=checked(ROOT/'G2_V1364_P14_CAUSAL_PREFIX_WIDTH_AND_FRAGMENT_BOUNDS_V1'/'causal.json','9e6c1c45e1d60e2eb41e2f40ee78d2d2aedd47cf58efe0913486728522e48621')
state=doc(causal)
old=doc(state['source'])
stage=doc(a['native_V1283_to_V1285_simultaneous_P14_source_views']['inputs'])
assert stage['P14']==state['P14']==old['P14'] and state['anchor']==ledger
py=stage['program_inputs'][0]
assert py==doc(stage['updated'][2])['python']
for f in stage['program_inputs']:read(f)
def locate(source,key):
    return next(n for n in ast.parse(source).body if getattr(n,'name',None)==key)

fixed=checked(HERE/'pipe_inputs.json','35fc1f106b1f863d1fa294b355af1ef829b68b6b8183b4537c0397a75754e598')
info=doc(fixed)
assert info['scope']==scope and info['anchor']==ledger and info['script']==script and info['causal']==causal
assert info['fixture_only'] and not info['approved'] and not info['automatic_retries']
assert info['fixed_inputs']==stage['program_inputs'] and info['reader']==stage['P14']
assert len(read(info['fixture']))==105669 and len(info['cases'])==11 and info['ordinary_processes']==1
prior_ops=doc(a['r56_V1310_to_V1312_ordinary_nested_job_and_same_W']['inputs'])
helper=prior_ops['helper']
assert helper['sha256']=='a7ad16614a70e755f96764a739521210d8cdb6fb7ed5695ca34acabe3316f92c'
assert prior_ops['owner']['sha256']=='e0feed5c58d7abce2d7689d5e2c5c604282f83e2dd8b17eb4ee2e2bf750f4beb'
import ctypes,types,time,subprocess
from ctypes import wintypes
from contextlib import ExitStack
mod=types.ModuleType('_ordinary_source_hold')
mod.__file__=helper['path']
exec(compile(read(helper),mod.__file__,'exec',dont_inherit=True),mod.__dict__)
exec(compile(ast.Module([locate(read(prior_ops['owner']),n) for n in ('Handles','guard','recheck','stamp')],type_ignores=[]),'<original guard>','exec'),globals())
api=ctypes.WinDLL('kernel32.dll',use_last_error=True)
api.GetProcessTimes.argtypes=[wintypes.HANDLE]+[ctypes.POINTER(ctypes.c_ulonglong)]*4
api.GetProcessTimes.restype=wintypes.BOOL
api.GetProcessId.argtypes=[wintypes.HANDLE];api.GetProcessId.restype=wintypes.DWORD
live=HERE/'actual'
def keep(name,data):
    raw=data if type(data)==bytes else encode(data)
    dest=live/name
    create(dest,raw)
    return ref(dest,raw)
def main():
    assert __debug__ and not live.exists() and sys.argv[1:]==['--once-data-only'] and not ctypes.windll.shell32.IsUserAnAdmin()
    owner=take(Path(__file__))
    self_id=stamp(types.SimpleNamespace(pid=os.getpid(),_handle=-1))
    begin=time.perf_counter_ns()
    deadline=begin+90_000_000_000
    live.mkdir()
    intent=keep('intent.json',dict(anchor=ledger,owner=owner,holder=self_id,plan=fixed,helper=helper,control=prior_ops['owner'],start=begin,
        end=deadline,quota=1,automatic_retries=0,formal_native_starts=0))
    run=dict(intent=intent,state='UNKNOWN_NO_RETRY',anchor=ledger,ordinary_remaining=0,role_starts=0,formal_R56_starts=0,
        formal_native_starts=0,formal_native_remaining=1,protected_writes=0,formal_dispatch_allowed=False,automatic_retries=0)
    stack=Handles();held=[]
    try:
        try:
            with stack:
                refs={v['path']:v for v in [*stage['program_inputs'],info['reader'],helper,prior_ops['owner'],fixed,info['fixture'],
                    info['preparation'],script,scope,owner,causal,old['verifier']]}
                for item in refs.values():guard(stack,held,Path(item['path']),item)
                assert len(held)==len({v['identity']for _,_,v in held})==19
                recheck(held)
                run['originals']=keep('originals.json',[v for _,_,v in held])
                run['ready']=time.perf_counter_ns()
                assert run['ready']<deadline
                cmd=[py['path'],'-I','-S','-B','-u','-X','utf8',script['path']]
                with subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                        env={'SystemRoot':r'C:\Windows','WINDIR':r'C:\Windows'},creationflags=8,close_fds=True,cwd=HERE) as ch:
                    birth=stamp(ch)
                    request=dict(plan=fixed,pid=ch.pid,parent=os.getpid(),end=deadline)
                    rec=keep('birth.json',dict(intent=intent,original=birth,request=request,at=time.perf_counter_ns()))
                    late=False
                    try:out,err=ch.communicate(encode(request),timeout=max(.1,(deadline-time.perf_counter_ns())/1e9))
                    except subprocess.TimeoutExpired:
                        late=True;keep('cutoff.json',dict(state='UNKNOWN_NO_RETRY',birth=rec,at=time.perf_counter_ns()))
                        out,err=ch.communicate()
                    term=stamp(ch);status=ch.returncode
                    drained=dict(stdout=ch.stdout.closed,stderr=ch.stderr.closed)
                ch._handle.Close()
                run['terminal']=keep('terminal.json',dict(original=term,birth=rec,exit=status,eof=drained,late=late,closed=True,
                    stdout=keep('child.stdout.raw',out),stderr=keep('child.stderr.raw',err),at=time.perf_counter_ns()))
                recheck(held)
                run['last_original_check']=time.perf_counter_ns()
                assert {**term,'exited':'0'}==birth and int(term['exited'])>int(term['created'])
                assert not late and all(drained.values()) and len(out)<=262144 and not err,err[-1400:]
                note=json.loads(out)
                run['inner']=note['child']
                inside=doc(note['child'])
                assert status==0 and inside['job']==request and inside['state']==note['state']=='DATA_PIPE_OBSERVATIONS_ONLY',note.get('issue')
                run['counts']=inside['sums']
        finally:run.update(held=len(held),released=len(stack.closed),end=time.perf_counter_ns())
        assert run['held']==run['released'] and run['end']<deadline
        run['state']='ORDINARY_WINDOWS_PIPE_DATA_CAPTURED'
    except BaseException:
        import traceback
        run['issue']=traceback.format_exc()[-2100:]
    answer=keep('outside.actual.json',run)
    print(json.dumps([answer,run['state'],run.get('counts'),run.get('issue')]))
    return int('issue' in run)*2
if __name__=='__main__':raise SystemExit(main())
