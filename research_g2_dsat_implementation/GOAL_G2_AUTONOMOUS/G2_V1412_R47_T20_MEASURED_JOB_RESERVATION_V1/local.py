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
bundle=checked(ROOT/'G2_V1411_R47_CURRENT_T20_NINE_FILE_COPIES_V1'/'copies.json','100474e3a43e77730acb599e359d48f7d115601747d4c81cc736de0141900017')
pack=doc(bundle)
assert pack['candidate']==m7 and len(pack['copies'])==9
scope=pack['scope']
assert scope['sha256']=='d1891a34f14e52a3c037d817966a38675dbbeb30b73b8326b419962ee23bc3cb'
read(scope)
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
    assert sys.argv[1:]==['--read-nine-ordinary'] and not (HERE/'inside.intent.json').exists()
    assert Path(sys.executable)==Path(program['path']) and sys.version_info[:2]==(3,12)
    intent=json.loads((HERE/'outside.intent.json').read_bytes())
    assert intent['staging']==m7 and intent['experiment']['sha256']==digest(Path(__file__).read_bytes())
    assert intent['copies']==bundle and intent['scope']==scope and intent['anchor']==ledger
    node=ast.parse(read(updated).decode())
    definitions=[n for n in node.body if isinstance(n,(ast.Assign,ast.Import,ast.ImportFrom,ast.ClassDef,ast.FunctionDef)) and getattr(n,'name',None) not in ('supervise','main')]
    mod={'__name__':'r1407_ordinary_slice'}
    exec(compile(ast.Module(body=definitions,type_ignores=[]),updated['path'],'exec',dont_inherit=True),mod)
    put('inside.intent.json',dict(pid=os.getpid(),scope=scope,empty_job=True,api_cap=335,reserve=32,
        readback_calls=270,read_requested_bytes=131081,source=updated,copies=bundle,automatic_retries=0,formal_starts=0))
    result=dict(state='UNKNOWN_NO_RETRY',ordinary_pid=os.getpid(),formal_starts=0,automatic_retries=0,
        source=updated,copies=bundle,ordinary_remaining=0,python=sys.version)
    steps=[]
    try:
        win=mod['WindowsApi'](335)
        freq,origin=ctypes.c_int64(),ctypes.c_int64()
        win.check('QueryPerformanceFrequency',ctypes.byref(freq))
        win.check('QueryPerformanceCounter',ctypes.byref(origin))
        clock=mod['DeadlineController'](win,origin.value,freq.value)
        win.deadline=clock
        io=mod['ExplicitIO']()
        policy=dict(_explicit_io=io,output_root=HERE/'actual',observer=dict(pipe_buffer_bytes=16384),
            evidence=dict(witness_bytes=524288,failure_reserve_bytes=98304,max_record_bytes=98304))
        out=mod['OutputController'](win,clock,policy)
        job=mod['JobController'](win)
        meter=mod['T20ReadbackBudget'](io,clock.admit,dict(calls=270,read_requested_bytes=131081))
        def mark(name):
            steps.append(dict(stage=name,total=sum(win.counts.values()),calls=win.counts.copy(),
                handles=sorted(out.handles),file_meter=meter.calls))
        result['steps']=steps
        try:
            out.open()
            job.create(dict(commit_limits_enabled=False))
            out.release_child_ends()
            mark('before')
            assert steps[-1]['total']==21 and set(out.handles)=={'stdout_read','stderr_read'}
            snapshot=types.SimpleNamespace(counts=win.counts.copy(),max_calls=334)
            try:mod['require_t20_terminal_api_headroom'](snapshot,270)
            except mod['AdmissionError'] as exc:
                assert str(exc)=='T20_PARENT_QPC_ALLOWANCE'
                result['minus_one']=str(exc)
            else:raise RuntimeError('MINUS_ONE_ACCEPTED')
            mod['require_t20_terminal_api_headroom'](win,270)
            mark('admit')
            summary=mod['read_t20_terminal_evidence'](Path(bundle['path']).parent/'files',meter)
            mark('nine')
            out.append('T20_PHASE_READBACK',summary)
            mark('append')
            out.close_pipes()
            mark('pipe_closes')
            clock.admit()
            result['job_at_last_query']=job.accounting()
            mark('job')
            assert result['job_at_last_query']['total_processes']==0
            assert [v['total'] for v in steps]==[21,21,292,296,300,303]
            assert summary['file_io_calls']==270 and summary['read_requested_bytes']==72433
            result['summary']=summary
        finally:
            if out.handles:out.close_pipes()
            try:job.close()
            finally:out.close_file()
            mark('closed')
            result.update(io=io.snapshot(),job_closed=job.closed_confirmed,file_closed=out.file_close_returned,
                remaining_handles=sorted(out.handles),close_errors=out.close_errors,custody=meter.custody())
        assert job.closed_confirmed and out.file_close_returned and not out.handles and not out.close_errors
        assert meter.close_returns==9 and not meter.live and steps[-1]['total']==306
        witness=HERE/'actual'/'SUPERVISOR_WITNESS.jsonl'
        result.update(witness=ref(witness,witness.read_bytes()),state='OBSERVED_282_WITH_EMPTY_JOB_AND_NINE_COPIES')
    except BaseException:
        import traceback
        result['issue']=traceback.format_exc()[-1400:]
    receipt=put('inside.actual.json',result)
    print(json.dumps(dict(receipt=receipt,state=result['state'])))
    return 0 if 'issue' not in result else 2
if __name__=='__main__':raise SystemExit(main())
