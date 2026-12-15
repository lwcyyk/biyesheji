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
def main():
    assert sys.argv[1:]==['--one-ordinary-t20-tail'] and not (HERE/'actual').exists() and not (HERE/'outside.intent.json').exists()
    test=checked(HERE/'local.py','10086fddb9b5bbe002f9228c4917b3ea2ce2f14f8e6afb15812d6a9805f75993')
    anchor=scope
    keeper=doc(a['r56_V1229_to_V1232_grouped_comparison']['groups'])['helper']
    guard=types.ModuleType('_regular_held_files')
    guard.__file__=keeper['path']
    exec(compile(read(keeper),keeper['path'],'exec'),guard.__dict__)
    stmt=put('outside.intent.json',dict(staging=m7,copies=bundle,anchor=ledger,program=program,experiment=test,scope=anchor,
         source=ref(Path(__file__),Path(__file__).read_bytes()),owner_pid=os.getpid(),ordinary_test_count=1,helper=keeper,
         automatic_retries=0,formal_starts=0))
    record=dict(anchor=ledger,intent=stmt,state='UNKNOWN_NO_RETRY',ordinary_remaining=0,formal_native_starts=0,
         formal_native_remaining=1,formal_R47_starts=0,formal_dispatch_allowed=False,automatic_retries=0)
    try:
        with ExitStack() as stack:
            objects=[]
            for item in (program,bundle,m7,updated,test,anchor,stmt,keeper,r7["statement"],*pack['copies']):
                path=Path(item['path'])
                fd,h=guard.original_source(stack,path)
                facts,meter=guard.check_body(fd,h)
                assert all(facts[k]==item[k] for k in ('sha256','bytes')) and os.fstat(fd).st_nlink==1
                objects.append((fd,h,dict(path=str(path),**facts,**meter)))
            assert len({r['identity'] for _,_,r in objects})==18
            record['guard']=put('outside.guard.json',dict(records=[r for _,_,r in objects],held_at=time.perf_counter_ns()))
            t=time.perf_counter_ns()
            with subprocess.Popen([program['path'],'-I','-S','-B','-u','-X','utf8',test['path'],'--read-nine-ordinary'],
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
            assert result['state']==control['state']=='OBSERVED_282_WITH_EMPTY_JOB_AND_NINE_COPIES'
            record['receipt']=control['receipt']
            for fd,h,row in objects:
                assert guard.file_id(h)==row['identity'] and os.fstat(fd).st_size==row['bytes']
            record['verified_after_terminal']=time.perf_counter_ns()
        record.update(state='ORDINARY_T20_JOB_ORIGINALS_CLOSED',guard_returned=time.perf_counter_ns())
    except BaseException:
        import traceback
        record.update(issue=traceback.format_exc()[-1300:])
    saved=put('outside.actual.json',record)
    print(json.dumps([saved,record['state'],record.get('issue')]))
    return 2 if 'issue' in record else 0
if __name__=='__main__':raise SystemExit(main())

