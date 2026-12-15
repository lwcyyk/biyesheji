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

assert __debug__
m7=checked(ROOT/'G2_V1407_R47_T20_FINAL_JOB_HEADROOM_V1'/'boundary.json','7e53989fa760d22af452ef2ef7923049c38f7c2730d7f7da28085fbcccd71d30')
r7=doc(m7)
assert r7['anchor']==ledger and r7['headroom']['total']==282
updated=r7['candidate']
assert updated['sha256']=='e62a38292526caceb3669093314811e4cbd85fb23e36dff275c4027d758231cd'
marker=checked(HERE/'marker.py','b1096f5aa53cd80ea20f27618708919bdfca87bb36c8f0235ad0e5e12687c7a7')
scope=checked(HERE/'SCOPE.md','94ed1fe953450e36833366578c9aa0509288a4d9b26c358e52e7699ef7c7bfae')
base=doc(a['r47_V1200_R997_resource_decision_inputs']['review'])
program=doc(base['refs']['R812_width'])['input_refs']['executable']
assert program['sha256']=='50f885251e42eb8cd1fbf5d4fbcc01efdbe8b9f4d4379e16664d4d0f3d4a9869'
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

import ast
def main():
    assert sys.argv[1:]==['--local-wait-only'] and Path(sys.executable)==Path(program['path'])
    assert sys.version_info[:2]==(3,12)
    outside=json.loads((HERE/'outside.intent.json').read_bytes())
    assert outside['anchor']==ledger and outside['experiment']['sha256']==digest(Path(__file__).read_bytes())
    assert marker==outside['marker'] and scope==outside['scope'] and m7==outside['staging']
    node=ast.parse(read(updated).decode())
    allowed={'AdmissionError','require','WindowsApi','DeadlineController','ChildProcessController',
        'SECURITY_ATTRIBUTES','IO_COUNTERS','FILETIME','STARTUPINFOW','STARTUPINFOEXW','PROCESS_INFORMATION',
        'JOBOBJECT_BASIC_LIMIT_INFORMATION','JOBOBJECT_EXTENDED_LIMIT_INFORMATION','JOBOBJECT_BASIC_ACCOUNTING_INFORMATION',
        'JOBOBJECT_BASIC_AND_IO_ACCOUNTING_INFORMATION','PROCESS_MEMORY_COUNTERS_EX'}
    group=[n for n in node.body if (isinstance(n,ast.Assign) and 44<=n.lineno<=60) or getattr(n,'name',None) in allowed]
    assert {n.name for n in group if hasattr(n,'name')}==allowed
    ns={'os':os,'ctypes':ctypes}
    exec(compile(ast.Module(body=group,type_ignores=[]),updated['path'],'exec',dont_inherit=True),ns)
    cls=ns['WindowsApi']
    events=[]
    class Traced(cls):
        def call(self,name,*args,cleanup=False):
            v=super().call(name,*args,cleanup=cleanup)
            if name=='NtWaitForSingleObject':
                events.append(dict(api=name,handle=args[0],relative_100ns=args[2]._obj.value,status=v[0]))
            elif name in ('QueryPerformanceCounter','QueryPerformanceFrequency'):
                events.append(dict(api=name,observed=args[0]._obj.value))
            else:events.append(dict(api=name,handle=args[0],result=v[0]))
            return v
    win=Traced(128)
    freq,zero=ctypes.c_int64(),ctypes.c_int64()
    win.check('QueryPerformanceFrequency',ctypes.byref(freq))
    win.check('QueryPerformanceCounter',ctypes.byref(zero))
    timed=ns['DeadlineController'](win,zero.value,freq.value)
    ctl=ns['ChildProcessController'](win,None,timed)
    start=put('inside.intent.json',dict(ordinary_pid=os.getpid(),marker=marker,source=updated,
        python=program,role='fixed marker',child_max=1,automatic_retries=0,official_starts=0,frequency=timed.frequency,
        origin=timed.start,projected_residual_ticks=timed.frequency*95//100000))
    result=dict(state='UNKNOWN_NO_RETRY',ordinary_pid=os.getpid(),start=start,events=events,
        cap=128,counts=win.counts,ordinary_remaining=0,formal_starts=0,automatic_retries=0)
    try:
        with subprocess.Popen([program['path'],'-I','-S','-B','-u','-X','utf8',marker['path'],'--blocked-marker-only'],
            stdout=subprocess.PIPE,stderr=subprocess.PIPE,stdin=subprocess.PIPE,close_fds=True) as child:
            try:
                ctl.process=int(child._handle)
                result.update(birth=stamp(child),original_handle=ctl.process,version=sys.version)
                F=timed.frequency
                origin=timed.now()
                timed.start=origin-90*F+F*95//100000
                result.update(projected_origin=timed.start,residual_start=origin)
                result['residual_end']=ctl.wait_period(1000,90)
                result.update(residual_terminal=ctl.exited,residual_after=stamp(child))
            except BaseException as exc:
                result['first_issue']=str(exc)[:256]
            finally:
                try:
                    child.stdin.write(b'G')
                    child.stdin.flush()
                    child.stdin.close()
                    child.stdin=None
                    result['released']=True
                    if not ctl.exited and 'first_issue' not in result:
                        result['release_end']=ctl.wait_period(1000,115)
                except BaseException as exc:
                    result['release_issue']=str(exc)[:256]
                try:out,err=child.communicate(timeout=10)
                except subprocess.TimeoutExpired:
                    result['late']=True
                    out,err=child.communicate()
                result.update(terminal=stamp(child),wait_code=ctl.exit_code,independent_exit=child.returncode,
                    stdout_eof=child.stdout.closed,stderr_eof=child.stderr.closed)
        child._handle.Close()
        result.update(original_close_returned=True,stdout=save('marker.stdout.raw',out),stderr=save('marker.stderr.raw',err))
        assert not result.keys() & {'first_issue','release_issue','late'}
        assert result['birth']==result['residual_after'] and result['birth']['exited']=='0'
        assert not result['residual_terminal'] and result['residual_end']>=90*F
        assert result['birth']['created']==result['terminal']['created'] and int(result['terminal']['exited'])>int(result['birth']['created'])
        assert ctl.exited and ctl.exit_code==child.returncode==0 and result['stdout_eof'] and result['stderr_eof']
        assert out==b'R1407-original-out\n' and err==b'R1407-original-err\n'
        waits=[e for e in events if e['api']=='NtWaitForSingleObject']
        assert 2<=len(waits)<=4 and -10000<waits[0]['relative_100ns']<0
        assert waits[0]['status']==258 and waits[-1]['status']==0 and all(e['handle']==ctl.process for e in waits)
        result['state']='OBSERVED_RESIDUAL_AND_ORIGINAL_TERMINAL'
    except BaseException:
        import traceback
        result['issue']=traceback.format_exc()[-1300:]
    ref=put('inside.actual.json',result)
    print(json.dumps(dict(receipt=ref,state=result['state'])))
    return 0 if result['state']=='OBSERVED_RESIDUAL_AND_ORIGINAL_TERMINAL' else 2
if __name__=='__main__': raise SystemExit(main())
