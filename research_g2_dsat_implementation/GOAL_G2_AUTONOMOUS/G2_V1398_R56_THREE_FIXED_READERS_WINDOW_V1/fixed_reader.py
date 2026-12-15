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
    require(sys.argv[1:]==['--fixed-digests-once',role,config['sha256']] and process['holder']['pid']==os.getppid() and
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

    import ast,hashlib,stat
    from types import SimpleNamespace as NS
    helper=read(doc['extractor'])
    measure=next(t for t in ast.parse(helper).body if getattr(t,'name',None)=='instrument')
    env=dict(ast=ast,hashlib=hashlib,os=os,stat=stat,Path=Path,NS=NS)
    exec(compile(ast.Module([measure],type_ignores=[]),'<pinned-reader-meter>','exec'),env)
    subject=read(doc['host'] if role=='H'else doc['validator'])
    original=env['instrument'](subject,role)
    local=env['instrument'](subject,role)
    digest_rows=[]
    fixed=doc['fixed']
    def measure_original():
        for row in fixed:
            offset=len(original.calls)
            before=original.counter['read_bytes']
            contents=original.read(row)
            require(len(contents)==row['bytes']and sha(contents)==row['sha256']==doc['expected'][row['path']],'BASELINE')
            digest_rows.append(dict(path=row['path'],bytes=len(contents),sha256=sha(contents),
                requests=original.counter['read_bytes']-before,calls=len(original.calls)-offset))
            del contents
    timeline=[]
    def probe(path,first):
        p=Path(path)
        if first:
            answer=local.check(path) if role=='H'else local.check(path,access='input')
            require(answer==p,'SAME_PATH')
        st=local.context['io_call']('stat',p.stat)
        require(stat.S_ISREG(st.st_mode) and st.st_nlink==1 and not st.st_file_attributes&0x400,'REGULAR')
        timeline.append(dict(path=path,at=perf_counter_ns(),first=first))
        return st.st_dev,st.st_ino,st.st_size,st.st_mtime_ns,st.st_nlink
    cert=wire(dict(schema='g2-v1396-data-digests/1',role=role,data_only=True,process=process,batch=config['sha256'],fixed=fixed))
    require(sha(cert)==init['fixed_pin'],'SESSION_BINDING')
    if role!='L':measure_original()
    machine=table.SourceBatch(role,table,blob,config['sha256'],deadline,abi)
    session=table.FixedDataSession(machine,role,cert,process,fixed,init['fixed_pin'],probe)
    coordination={}
    def observation():
        if len(observations)==3:
            require(machine.state=='UNKNOWN_NO_RETRY' and session.state=='VERIFYING','CHECK_ORDER')
            require(len(timeline)==8,'PREDICATE_COUNT')
            digest_raw=sha(wire(dict(role=role,parts=machine.parts,ticket=init['ticket'],fixed_pin=init['fixed_pin'])))
            ready=dict(role=role,process=process,ticket=init['ticket'],proof=digest_raw,at=perf_counter_ns(),state='BODIES_VERIFIED_ORIGINALS_HELD')
            send(ready)
            event=take()
            require(event['observed']>=ready['at'] and event['ticket']==init['ticket']and event['role']==role
                and event['data_release_only'] is True and event['members'][role]==digest_raw and set(event['members'])=={'H','L','W'},'RELEASE_SCOPE')
            coordination['release']=event
        return observe()
    receipt=session.check_once(observation)
    require(receipt['verified']==fixed and receipt['process']==process and receipt['channel']==init['fixed_pin'] and receipt['formal_credit']==0,'OUTCOME')
    if role=='L':measure_original()
    require(len(digest_rows)==4 and all(x['requests']==x['bytes']+1 for x in digest_rows),'BASELINE_COMPLETE')
    for pos,r in enumerate(receipt['verified']):
        require(all(digest_rows[pos][field]==r[field]for field in ('path','bytes','sha256')),'BODY_AGREEMENT')
    require(session.state=='COMPLETE_DATA_ONLY'and machine.state=='DATA_VERIFIED_ONLY'and local.counter['read_bytes']==0,'CONTROL_SCOPE')
    calls_before=len(observations)
    try:session.check_once(observation)
    except ValueError as err:require(str(err)=='FIXED_ONCE','SECOND_CALL')
    else:raise RuntimeError('DOUBLE_CONSUMPTION')
    require(calls_before==len(observations)==4,'RETRY_EFFECT')
    result=dict(role=role,process=process,release=coordination['release'],status=machine.state,body_identity_order=receipt['last'],
        evidence=receipt,parts=machine.parts,ticket=init['ticket'],pair_checks=observations,original_first=role!='L',
        baseline=digest_rows,baseline_counters=original.counter,additional_counters=local.counter,
        guard_calls=[dict(site=r['site'],path=r['object'],ok=r['ok']) for r in local.calls],timeline=timeline,
        data_only=True,formal_dispatched=False,at=perf_counter_ns())
    send(result)
if __name__=='__main__':main()
