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
def locate(source,key):
    return next(n for n in ast.parse(source).body if getattr(n,'name',None)==key)
scope=checked(HERE/'SCOPE.md','685ffc09faddfb3337d49a94d4283b9fde548b96d8b25d93820b43b92d848686')
script=checked(HERE/'probe.py','c48ce4dc699276a1fc60e432eafa1ad1b827afc97b3518439353b2e2ac01b571')
compile(read(script),'probe.py','exec')
control=checked(ROOT/'G2_V1366_NATIVE_PIPE_ORIGINALS_AND_ALLOCATION_READBACK_V1'/'independent.json','8c4e020fda9d8fad6ecfeddc1daf30e586c4d4bdf56faf4c256b0446b84f6706')
audit=doc(control)
causal=audit['causal']
state=doc(causal)
old=doc(state['source'])
stage=doc(a['native_V1283_to_V1285_simultaneous_P14_source_views']['inputs'])
py=stage['program_inputs'][0]
assert py==doc(stage['updated'][2])['python'] and audit['anchor']==ledger
assert audit['ordinary_remaining']==0 and state['P14']==old['P14']==stage['P14']
for item in stage['program_inputs']:read(item)
old_slots=a['native_joint_bh_owner_reservation']['actual']
keeper=doc(old_slots)['conditional_current_build_account']['existing_native_fixed_slots']['outer_stderr.raw']
assert keeper==409600

fixed=checked(HERE/'vectors.json','5ab9ba113e12f762c2e2cb58c43dcd1c5d105c5abe999fdcea30f0ac3dfac2d1')
info=doc(fixed)
assert info['fixture_only'] and not info['approved'] and info['script']==script and info['scope']==scope and info['anchor']==ledger
assert info['reader']==stage['P14'] and info['control']==control and info['ordinary_quota_each']==1
assert list(info['vectors'])==['captured','corner']
for vector in info['vectors'].values():read(vector['data'])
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
    assert __debug__ and not live.exists() and sys.argv[1:]==['--one-per-fixed-vector'] and not ctypes.windll.shell32.IsUserAnAdmin()
    owner=take(Path(__file__))
    self_id=stamp(types.SimpleNamespace(pid=os.getpid(),_handle=-1))
    begin=time.perf_counter_ns()
    deadline=begin+90_000_000_000
    live.mkdir()
    intent=keep('intent.json',dict(anchor=ledger,owner=owner,holder=self_id,plan=fixed,helper=helper,control=prior_ops['owner'],start=begin,
        end=deadline,quota_each=1,automatic_retries=0,formal_native_starts=0))
    run=dict(intent=intent,anchor=ledger,state='UNKNOWN_NO_RETRY',formal_native_starts=0,formal_native_remaining=1,
        formal_dispatch_allowed=False,protected_writes=0,role_starts=0,ordinary_remaining=0,automatic_retries=0,terminals={})
    stack=Handles();held=[]
    try:
        try:
            with stack:
                refs=[*stage['program_inputs'],info['reader'],fixed,info['preparation'],control,helper,prior_ops['owner'],scope,owner,script,
                    *[v['data']for v in info['vectors'].values()],*[audit['lanes'][k]['original']for k in ('H_to_P','P_to_H','H_error')]]
                unique={q['path']:q for q in refs}
                for item in unique.values():guard(stack,held,Path(item['path']),item)
                assert len(held)==len({v['identity'] for _,_,v in held})==22
                recheck(held)
                run['held_records']=keep('originals.json',[v for _,_,v in held])
                run['ready']=time.perf_counter_ns()
                for key,v in info['vectors'].items():
                    start=time.perf_counter_ns()
                    assert start<deadline
                    cmd=[py['path'],'-I','-S','-B','-u','-X','utf8',script['path']]
                    with subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,close_fds=True,
                          env={'SystemRoot':r'C:\Windows','WINDIR':r'C:\Windows'},creationflags=8,cwd=HERE) as ch:
                        original=stamp(ch)
                        request=dict(pid=ch.pid,parent=os.getpid(),case=key,plan=fixed)
                        born=keep(key+'.birth.json',dict(original=original,request=request,intent=intent,start=start,at=time.perf_counter_ns()))
                        late=False
                        try:out,err=ch.communicate(encode(request),timeout=max(.1,min(30,(deadline-time.perf_counter_ns())/1e9)))
                        except subprocess.TimeoutExpired:
                            late=True;keep(key+'.cutoff.json',dict(state='UNKNOWN_NO_RETRY',born=born,at=time.perf_counter_ns()))
                            out,err=ch.communicate()
                        terminal=stamp(ch);rc=ch.returncode
                        ends=dict(stdout=ch.stdout.closed,stderr=ch.stderr.closed)
                    ch._handle.Close()
                    run['terminals'][key]=keep(key+'.terminal.json',dict(birth=born,original=terminal,exit=rc,closed=True,eof=ends,late=late,
                        at=time.perf_counter_ns(),stdout=keep(key+'.stdout.raw',out),stderr=keep(key+'.stderr.raw',err)))
                    recheck(held)
                    assert {**terminal,'exited':'0'}==original and int(terminal['exited'])>int(terminal['created']) and not late
                    assert all(ends.values()) and max(len(out),len(err))<=1048576 and rc==1 and out,err[-410:]
                    note=json.loads(out)
                    assert note['request']==request and note['terminal_attempts']==1 and note['last']=='PROBE_RECEIPT.json'
                    assert note['total']==v['modeled_file_requests'] and all(t['closed'] and t['same'] for t in note['files'].values())
                    assert b'V1367_INJECTED_RECEIPT_SYNC_FAILURE' in err and b'AVAILABLE_ROLE_CHANNEL_PREFIX' in err
                    assert len(err)>=v['diagnostic_content_floor']
                recheck(held)
                run['last_check']=time.perf_counter_ns()
        finally:run.update(held=len(held),released=len(stack.closed),closed_ns=time.perf_counter_ns())
        assert run['held']==run['released']==22 and run['closed_ns']<deadline
        run['state']='ORDINARY_TWO_EXPECTED_RECEIPT_SYNC_FAILURES_ARCHIVED'
    except BaseException:
        import traceback
        run['issue']=traceback.format_exc()[-1650:]
    answer=keep('outside.actual.json',run)
    print(json.dumps([answer,run['state'],{k:doc(t)['stderr']['bytes']for k,t in run['terminals'].items()},run.get('issue')]))
    return int('issue' in run)*2
if __name__=='__main__':raise SystemExit(main())
