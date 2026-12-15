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
ledger=checked(ROOT/"G2_V1415_PARTIAL_LEDGER_V1.json","3afd4d8b72ee18bc9c27963caacd6dc9244ba13853ae8b2abb961b19b6c5614c")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1415'
assert prior['acceptance']['sha256']=='15cde9b3132ecb251e9471e28b39918598b8c8028075a93aa22af288e33faa09'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

assert __debug__
idx=doc(a['thesis_V1414_R47_wait_and_headroom']['index'])
m7=idx['refs']['V1407']
r7=doc(m7)
updated=r7['candidate']
assert updated['sha256']=='e62a38292526caceb3669093314811e4cbd85fb23e36dff275c4027d758231cd'
scope=checked(HERE/'SCOPE.md','c170c1f158b9fde9226c9b63629bc416839e832ba4ea205328ce3e99198a684e')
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
import base64
data=(bytes(range(256))*64,bytes(reversed(range(256)))*32)
def run_case(name,mod):
    root=HERE/name
    producer=dict(writes=0,written=0,query=0,capacities=[])
    K=ctypes.WinDLL("kernel32.dll",use_last_error=True,winmode=0x00000800)
    U=ctypes.c_uint32
    P=ctypes.POINTER(U)
    info=K.GetNamedPipeInfo
    info.argtypes=[ctypes.c_void_p,P,P,P,P];info.restype=ctypes.c_int
    write=K.WriteFile
    write.argtypes=[ctypes.c_void_p,ctypes.c_void_p,U,P,ctypes.c_void_p];write.restype=ctypes.c_int
    def send(h,b):
        n=U()
        producer['writes']+=1
        buf=ctypes.create_string_buffer(b)
        if not write(h,buf,len(b),ctypes.byref(n),None):raise ctypes.WinError(ctypes.get_last_error())
        producer['written']+=n.value
        assert n.value==len(b)
    readers={}
    class Lane(mod['WindowsApi']):
        def call(self,method,*args,cleanup=False):
            if self.streaming and method=='PeekNamedPipe':
                i,writer=readers[args[0]]
                pos=positions[i]
                assert pos<230
                send(writer,data[i][pos:pos+1])
                positions[i]=pos+1
            return super().call(method,*args,cleanup=cleanup)
    win=Lane(12288)
    win.streaming=False
    start,f=ctypes.c_int64(),ctypes.c_int64()
    win.check('QueryPerformanceFrequency',ctypes.byref(f))
    win.check('QueryPerformanceCounter',ctypes.byref(start))
    clock=mod['DeadlineController'](win,start.value,f.value)
    win.deadline=clock
    io=mod['ExplicitIO']()
    cfg={'_explicit_io':io,'output_root':root,
        'observer':dict(pipe_buffer_bytes=16384,pipe_chunk_bytes=16384,max_drain_chunks=2),
        'evidence':dict(max_record_bytes=98304,witness_bytes=589824,failure_reserve_bytes=98304,
                        stdout_raw_bytes=16384,stderr_raw_bytes=8192,failure_stdout_bytes=1024)}
    stream=mod['OutputController'](win,clock,cfg)
    positions=[0,0]
    state=types.SimpleNamespace(process='fixture_flag_no_process',resumed=True,exited=False)
    case=dict(name=name,producer=producer,cycles=0,calls=win.counts,steps=[],clock_hz=f.value,source=updated)
    def observe(label):
        case['steps'].append(dict(stage=label,seq=stream.sequence,body=stream.raw_counts.copy(),eof=stream.eof.copy(),
               committed=stream.confirmed,api=win.counts.copy(),total=sum(win.counts.values())))
    try:
        stream.open()
        lanes=('stdout','stderr')
        for i,lane in enumerate(lanes):
            reader,writer=[stream.handles[lane+k] for k in ('_read','_write')]
            flags,outgoing,incoming=U(),U(),U()
            producer['query']+=1
            if not info(reader,ctypes.byref(flags),ctypes.byref(outgoing),ctypes.byref(incoming),None):
                raise ctypes.WinError(ctypes.get_last_error())
            producer['capacities'].append(dict(flags=flags.value,outgoing=outgoing.value,incoming=incoming.value))
            assert incoming.value>=len(data[i]) and not (flags.value & 4)
            readers[reader]=(i,writer)
        observe('open')
        if name=='paced':
            win.streaming=True
            for _ in range(115):
                stream.drain(state)
                case['cycles']+=1
            win.streaming=False
            assert positions==[230,230] and stream.sequence==460
        observe('before_last')
        for i,lane in enumerate(lanes):
            send(stream.handles[lane+'_write'],data[i][positions[i]:])
        stream.release_child_ends()
        state.exited=True
        observe('writers_closed')
        if name=='failure_tail':stream.drain_terminal_once(state)
        else:stream.drain(state)
        observe('settled')
        assert all(stream.eof.values())
        assert stream.sequence==(462 if name=='paced' else 2)
        assert stream.raw_counts==dict(stdout=16384,stderr=8192)
        assert [stream.raw_hashers[k].hexdigest() for k in lanes]==[digest(b)for b in data]
    except BaseException:
        import traceback
        case['issue']=traceback.format_exc()[-1200:]
    finally:
        win.streaming=False
        stream.close_pipes()
        stream.close_file()
        observe('closed')
        case.update(pipes_remaining=sorted(stream.handles),file_closed=stream.file_close_returned,
                    close_errors=stream.close_errors,io=io.snapshot(),prefix=stream.prefix_snapshot())
        witness=root/'SUPERVISOR_WITNESS.jsonl'
        if witness.exists():case['witness']=ref(witness,witness.read_bytes())
        put(name+'.actual.json',case)
    assert 'issue' not in case and not stream.handles and stream.file_close_returned and not stream.close_errors
    return ref(HERE/(name+'.actual.json'),(HERE/(name+'.actual.json')).read_bytes())
def main():
    assert sys.argv[1:]==['--ordinary-two-lanes'] and Path(sys.executable)==Path(program['path'])
    assert sys.version_info[:2]==(3,12) and not (HERE/'inside.intent.json').exists()
    intent=json.loads((HERE/'outside.intent.json').read_bytes())
    assert intent['staging']==m7 and intent['experiment']['sha256']==digest(Path(__file__).read_bytes())
    assert intent['scope']==scope and intent['anchor']==ledger
    node=ast.parse(read(updated).decode())
    definitions=[n for n in node.body if isinstance(n,(ast.Assign,ast.Import,ast.ImportFrom,ast.ClassDef,ast.FunctionDef)) and getattr(n,'name',None) not in ('supervise','main')]
    mod={'__name__':'ordinary_drain'}
    exec(compile(ast.Module(body=definitions,type_ignores=[]),updated['path'],'exec',dont_inherit=True),mod)
    order=['bulk','paced','failure_tail']
    put('inside.intent.json',dict(pid=os.getpid(),source=updated,scope=scope,order=order,
        body_sha256=[digest(b)for b in data],formal_starts=0,automatic_retries=0))
    result=dict(ordinary_pid=os.getpid(),source=updated,scope=scope,state='UNKNOWN_NO_RETRY',
        cases=[],formal_starts=0,ordinary_remaining=0,automatic_retries=0)
    try:
        for k in order:result['cases'].append(run_case(k,mod))
        result['state']='OBSERVED_RAW_SPLITS_AND_TERMINAL_SINGLE_DRAIN'
    except BaseException:
        import traceback
        result['issue']=traceback.format_exc()[-1200:]
    receipt=put('inside.actual.json',result)
    print(json.dumps(dict(receipt=receipt,state=result['state'])))
    return 2 if 'issue' in result else 0
if __name__=='__main__':raise SystemExit(main())
