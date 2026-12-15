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
ledger=checked(ROOT/"G2_V1264_PARTIAL_LEDGER_V1.json","2b838f9613b3212db5e900c87a4b3be43cb00fc12efa3b3a1cd23d3a8d6077f9")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1264'
assert prior['acceptance']['sha256']=='88036955cd32c9c8f6dbd490f723f3ae65722a21a1eaf763869e1ee17ea29d5e'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

import ast
if not __debug__:raise RuntimeError('assertions required')
review=a['r47_V1200_R997_resource_decision_inputs']['review']
base=doc(review)
source=base['refs']['driver']
supervisor=base['refs']['R997']
program=doc(base['refs']['R812_width'])['input_refs']['executable']
assert source['sha256']=='a22408e1a22562dea7e5aafd373e41f6a49e5d0dc90dd035b42776ecf4a25760'
assert supervisor['sha256']=='e7a4d60304e613f710bceaf03a354f0384cf0533447e6621c607dd9fdeb4dd59'
assert program['sha256']=='50f885251e42eb8cd1fbf5d4fbcc01efdbe8b9f4d4379e16664d4d0f3d4a9869'
original=read(source)
assert source['sha256'] in read(supervisor).decode()
assert all(x is None for x in base['approved'].values()) if 'approved' in base else not base['execution_authorized']
previous=checked(ROOT/'G2_V1265_R47_OUTPUT_LAST_CALL_AND_CLOSE_V1'/'actual'/'files.actual.json','86dae51297d9e5b07a8db8e5df5f9bd86e545b51a3288222d356677a21a9bbb5')
failed=doc(previous)
baseline=doc(failed['intent'])
assert failed['anchor']==ledger and baseline['program']==program and baseline['source']==source
assert failed['ordinary_remaining']==failed['driver_main_starts']==failed['runner_starts']==failed['automatic_retries']==0
assert baseline['code']['sha256']=='9efeda27fb2b12375dc1be17aaa859936f3badb15437e11c5acb7e5d00cb7c82'
read(baseline['code']);read(baseline['scope'])
for label,row in failed['cases'].items():
    x=doc(row['before'])
    expected=label not in ('exact','cannot_open')
    assert x['live_after_driver']==expected and row['fixture_only_closes']==int(expected) and row['all_closed']
    if expected:
        assert x['close_marked'] and x['branch_line']==1129 and x['source_close_line']==1130
        assert x['unclosed_file']['size']==64 and read(row['after'])==read(failed['cases']['exact']['after'])
        assert [e['op'] for e in x['events']]==['open/create','write','flush','fsync']
staging=checked(ROOT/'G2_V1266_R47_PREOPEN_COST_AND_ORIGINAL_RETURNS_V1'/'staged_pair.json','e9cd55f2c3a537db769be300441c1595e7c6a9fc39e3c5e5ea1b9ad1c0f6b142')
pair=doc(staging)
assert pair['anchor']==ledger and pair['original_control']==previous and not pair['protected_publication']
candidate=pair['pairs']['driver']['local']
updated=pair['pairs']['supervisor']['local']
assert candidate['sha256'] in read(updated).decode() and digest(read(candidate))==candidate['sha256']
for k in ('patch','build_program','frozen_runner','previous_policy','previous_runtime','previous_execution_lock'):read(pair[k])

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
    assert sys.argv[1:]==['--one-ordinary-payload-batch'] and not (HERE/'actual').exists() and not (HERE/'outside.intent.json').exists()
    test=checked(HERE/'local.py','5e67e50cd9c8a1ca749f4424ff0fb40ac1fc5eb247bc96fd509cf0b199c480b9')
    anchor=ref(HERE/'SCOPE.md',(HERE/'SCOPE.md').read_bytes())
    keeper=doc(a['r56_V1229_to_V1232_grouped_comparison']['groups'])['helper']
    guard=types.ModuleType('_regular_held_files')
    guard.__file__=keeper['path']
    exec(compile(read(keeper),keeper['path'],'exec'),guard.__dict__)
    stmt=put('outside.intent.json',dict(staging=staging,anchor=ledger,program=program,experiment=test,scope=anchor,
         source=ref(Path(__file__),Path(__file__).read_bytes()),owner_pid=os.getpid(),ordinary_test_count=1,helper=keeper,
         automatic_retries=0,formal_starts=0))
    record=dict(anchor=ledger,intent=stmt,state='UNKNOWN_NO_RETRY',ordinary_remaining=0,formal_native_starts=0,
         formal_native_remaining=1,formal_R47_starts=0,formal_dispatch_allowed=False,automatic_retries=0)
    try:
        with ExitStack() as stack:
            objects=[]
            for item in (program,source,supervisor,staging,candidate,updated,test,anchor,stmt):
                path=Path(item['path'])
                fd,h=guard.original_source(stack,path)
                facts,meter=guard.check_body(fd,h)
                assert all(facts[k]==item[k] for k in ('sha256','bytes')) and os.fstat(fd).st_nlink==1
                objects.append((fd,h,dict(path=str(path),**facts,**meter)))
            assert len({r['identity'] for _,_,r in objects})==9
            record['guard']=put('outside.guard.json',dict(records=[r for _,_,r in objects],held_at=time.perf_counter_ns()))
            t=time.perf_counter_ns()
            with subprocess.Popen([program['path'],'-I','-S','-B','-u','-X','utf8',test['path'],'--local-output-only'],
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
            assert control['cases']==len(result['cases'])==111 and result['ordinary_pid']==end['pid']
            assert result['state']==control['state']=='RECORDED_SINGLE_AND_CUMULATIVE_OUTPUT_BOUNDARIES'
            record['receipt']=control['receipt']
            for fd,h,row in objects:
                assert guard.file_id(h)==row['identity'] and os.fstat(fd).st_size==row['bytes']
            record['verified_after_terminal']=time.perf_counter_ns()
        record.update(state='ORDINARY_PAYLOAD_BOUNDARY_FILES_CLOSED',guard_returned=time.perf_counter_ns())
    except BaseException:
        import traceback
        record.update(issue=traceback.format_exc()[-1300:])
    saved=put('outside.actual.json',record)
    print(json.dumps([saved,record['state'],record.get('issue')]))
    return 2 if 'issue' in record else 0
if __name__=='__main__':raise SystemExit(main())
