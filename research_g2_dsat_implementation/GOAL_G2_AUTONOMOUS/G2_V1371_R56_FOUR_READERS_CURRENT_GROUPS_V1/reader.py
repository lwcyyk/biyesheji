"""Ordinary local data consumer, no formal role, no execution of inflated bytes."""
from pathlib import Path
from _sha2 import sha256
from time import perf_counter_ns
import importlib.util,os,sys,json,types,_winapi
HERE=Path(__file__).resolve().parent
def protect(event,args):
    if event.startswith(('subprocess.','socket.','sqlite3.')) or event in ('os.remove','os.rename','os.link','os.symlink','os.mkdir','os.rmdir','os.exec','os.spawn','os.system'):
        raise RuntimeError(event)
    if event=='open' and args[2]&(os.O_CREAT|os.O_WRONLY|os.O_APPEND|os.O_RDWR|os.O_TRUNC):raise RuntimeError('READ_ONLY')
def wire(obj):return json.dumps(obj,sort_keys=True,ensure_ascii=True,separators=(',',':')).encode('ascii')
def sha(body):return sha256(body).hexdigest()
def require(flag,issue):
    if not flag:raise ValueError(issue)
def read(row):
    with Path(row['path']).open('rb',buffering=0) as f:raw=f.read(row['bytes']+1)
    require(len(raw)==row['bytes'] and sha(raw)==row['sha256'],'READER_INPUT')
    return raw

def module_origins(certificate):
    files = {r["path"] for r in certificate["files"]}
    for module in tuple(sys.modules.values()):
        origin = getattr(module, "__file__", None)
        if origin and Path(origin).is_absolute():
            require(str(Path(origin)) in files or str(Path(origin)) == SELF, "RUNTIME_ORIGIN_UNKNOWN")
        cached = getattr(module, "__cached__", None)
        if cached and io_call("cache.exists", Path(cached).exists):
            require(str(Path(cached)) in files, "CACHE_ORIGIN_UNKNOWN")

def verify_loaded_origins(runtime_lock):
    catalogue = {row["path"] for row in runtime_lock["files"]}
    for module in tuple(sys.modules.values()):
        origin = getattr(module, "__file__", None)
        if origin and Path(origin).is_absolute():
            require(str(Path(origin)) in catalogue or str(Path(origin)) == SELF,
                    "IMPORTED_ORIGIN_NOT_PINNED")
        cached = getattr(module, "__cached__", None)
        if cached and io_call("cache.exists", Path(cached).exists):
            require(str(Path(cached)) in catalogue, "CACHE_ORIGIN_NOT_PINNED")

def invoke(abi,op,*args):
    call=abi.Frame()
    key=abi.API_NAMES.index(op)
    abi.invoke(call,key,args)
    out=call.snapshot()
    require(out['stage']==2 and out['opcode']==key,'ABI_STATUS')
    call.ack()
    return out['raw_return']

def stamp(abi,h,pid):
    times=[bytearray(8) for _ in range(4)]
    require(invoke(abi,'GetProcessId',h)==pid and invoke(abi,'GetProcessTimes',h,*times)==1 and
            not any(times[1]),'LIVE_ORIGINAL')
    return dict(pid=pid,created=str(int.from_bytes(times[0],'little')))

origin_calls=[]
def io_call(op,f):
    require(op=='cache.exists' and f.__name__=='exists','CACHE_OPERATION')
    result=f()
    origin_calls.append((str(f.__self__),result))
    return result
SELF=''
def census(role,paths):
    fn=module_origins if role in ('ROOT','H') else verify_loaded_origins
    begin=len(origin_calls)
    snapshot=[[n,str(getattr(v,'__file__',None)or ''),str(getattr(v,'__cached__',None)or '')] for n,v in tuple(sys.modules.items()) if v is not None]
    fn({'files':[{'path':t}for t in paths]})
    require(len(origin_calls)-begin==sum(bool(t[2]) for t in snapshot),'CACHE_COUNT')
    return dict(rows=snapshot,cache=origin_calls[begin:])
def load(rec,key):
    require(key not in sys.modules,'READER_ALIAS')
    fresh=types.ModuleType(key)
    fresh.__file__=rec['path']
    sys.modules[key]=fresh
    exec(compile(read(rec),fresh.__file__,'exec',dont_inherit=True),fresh.__dict__)
    return fresh
def send(obj):
    blob=wire(obj)+b'\n'
    require(len(blob)<=200000 and sys.stdout.buffer.write(blob)==len(blob),'RECEIPT_SIZE')
    sys.stdout.buffer.flush()
def take():
    value=sys.stdin.buffer.readline(4097)
    require(0<len(value)<=4096 and value.endswith(b'\n'),'INTAKE_LIMIT')
    result=json.loads(value)
    require(wire(result)+b'\n'==value,'INTAKE_ENCODING')
    return result
def main():
    require(__debug__ and sys.version_info[:2]==(3,12) and sys.dont_write_bytecode and sys.flags.isolated and sys.flags.no_site and sys.flags.utf8_mode,'INTERPRETER')
    sys.addaudithook(protect)
    init=take()
    role,config,process=init['role'],init['config'],init['process']
    require(sys.argv[1:]==['--one-reader',role,config['sha256']] and process['holder']['pid']==os.getppid() and
        process['recipient']['pid']==os.getpid(),'PROCESS')
    deadline=init['end']
    require(perf_counter_ns()<deadline and config['bytes']<=49152,'CONTROL_WINDOW')
    blob=read(config);doc=json.loads(blob)
    require(doc['fixture_only'] and doc['holder']==process['holder'] and doc['reader']['path']==str(Path(__file__).resolve()) and
        doc['python']==sys.executable and doc['cwd']==str(Path.cwd()) and doc['end']==deadline,'BOUND_SCOPE')
    table=load(doc['checker'],'_ordinary_ab_data_checks')
    abi_ref=doc['abi']
    read(abi_ref)
    spec=importlib.util.spec_from_file_location('g2_platform_abi',abi_ref['path'])
    abi=importlib.util.module_from_spec(spec)
    sys.modules[spec.name]=abi
    spec.loader.exec_module(abi)
    require(Path(abi.__file__)==Path(abi_ref['path']),'ABI_ORIGIN')
    observations=[]
    def observe():
        require(perf_counter_ns()<deadline and process['holder']['pid']==os.getppid(),'WINDOW')
        h=_winapi.OpenProcess(0x1000,False,os.getppid())
        try:owner=stamp(abi,h,os.getppid())
        finally:_winapi.CloseHandle(h)
        own=stamp(abi,invoke(abi,'GetCurrentProcess'),os.getpid())
        state=dict(holder=owner,recipient=own)
        require(state==process,'INCARNATION')
        observations.append(dict(at=perf_counter_ns(),process=state))
        return state
    require(len(init['ticket'])==64 and sha(wire([role,config['sha256'],process,deadline]))==init['ticket'],'BIRTH_BINDING')
    machine=table.SourceBatch(role,table,blob,config['sha256'],deadline,abi)
    outcome=machine.run(observe)
    require(machine.state=='BODIES_VERIFIED_ORIGINALS_HELD','PREFIX')
    sample=b'G\x002\x00'.decode('utf-16-le')
    enc=sys.modules['encodings.utf_16_le']
    require(sample=='G2' and enc.__file__==doc['codec']['path'] and not Path(enc.__cached__).exists(),'ENCODING_SOURCE')
    require(sha(read(doc['codec']))==doc['codec']['sha256'],'CODEC_DIGEST')
    allowed=[doc['paths'][i] for i in doc['indexes'][role]]+[doc['reader']['path'],doc['checker']['path']]
    require(len(set(allowed))==len(allowed),'CATALOGUE_ALIAS')
    verified=census(role,allowed)
    start=len(origin_calls)
    try:census(role,[t for t in allowed if t!=enc.__file__])
    except ValueError as e:
        denial=str(e)
        require(denial==('RUNTIME_ORIGIN_UNKNOWN' if role in ('H','ROOT')else 'IMPORTED_ORIGIN_NOT_PINNED'),'ORIGIN_NEGATIVE')
    else:raise RuntimeError('MISSING_ENCODER_NOT_REFUSED')
    rejected_probes=len(origin_calls)-start
    ready=dict(role=role,process=process,proof=outcome,ticket=init['ticket'],at=perf_counter_ns(),state=machine.state)
    send(ready)
    final=take()
    require(final['ticket']==init['ticket'] and final['role']==role and final['members'][role]==outcome and set(final['members'])==set(table.MEMBERS)
            and final['observed']>=ready['at'] and final['observed']<deadline and final['data_release_only'] is True,'GROUP_WINDOW')
    again=census(role,allowed)
    require(verified==again,'MODULE_DRIFT')
    ack=machine.finish(observe,process)
    require(machine.state=='DATA_VERIFIED_ONLY','TERMINAL')
    try:machine.run(observe)
    except ValueError as error:require(str(error)=='SOURCE_BATCH_SPENT','SECOND_USE')
    else:raise RuntimeError('SECOND_USE_ACCEPTED')
    answer=dict(role=role,ticket=init['ticket'],process=process,config=config,proof=outcome,release=final,parts=machine.parts,
        status=machine.state,observations=observations,origin=verified,origin_second_equal=True,denial=denial,missing_cache_calls=rejected_probes,
        data_only=True,body_identity_order=ack,calls_cache=len(origin_calls),role_starts=0,formal_R56_starts=0,at=perf_counter_ns())
    send(answer)
if __name__=='__main__':main()
