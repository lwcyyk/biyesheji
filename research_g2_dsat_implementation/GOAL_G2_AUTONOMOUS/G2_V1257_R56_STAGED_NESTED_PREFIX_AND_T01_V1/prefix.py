from pathlib import Path
from _sha2 import sha256
import os,sys,json,types,time
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
LIVE=HERE/'actual'
def require(ok,msg):
    if not ok:raise RuntimeError(msg)
def ref(p):
    raw=p.read_bytes()
    return dict(path=str(p.resolve()),bytes=len(raw),sha256=sha256(raw).hexdigest())
def read(row):
    p=Path(row['path'])
    with p.open('rb',buffering=0) as fd:
        raw=fd.read(row['bytes']+1)
        require(len(raw)==row['bytes'] and sha256(raw).hexdigest()==row['sha256'],'PIN_'+p.name)
    return raw
def doc(row):return json.loads(read(row))
import _winapi,subprocess
ORDER=('ROOT','H','L','W')
def save(name,raw):
    p=LIVE/name
    with p.open('xb',buffering=0) as f:
        require(f.write(raw)==len(raw),'SHORT_FILE')
        os.fsync(f.fileno())
    require(p.read_bytes()==raw,'DISK')
    return ref(p)
def put(name,val):return save(name,(json.dumps(val,ensure_ascii=True,indent=2)+'\n').encode('ascii'))

def measure(backend,consumer,expected,root):
    counters={'acquisitions':0,'releases':0,'live':0}
    def acquire(n,row):
        require(n==counters['acquisitions']+1 and counters['live']==0,'ORDER')
        path=Path(row['path'])
        require(path in root and row['identity']==root[path]['identity'],'SOURCE')
        # A fresh local read-only file. The outer also keeps its own original.
        handle=_winapi.CreateFile(str(path),0x80000000,1,0,3,0x00200000,0)
        counters['live']=1
        counters['acquisitions']+=1
        return handle
    def released(n,row):
        require(n==counters['releases']+1 and counters['live']==1,'RELEASE')
        counters['live']=0
        counters['releases']+=1
    try:
        value=consumer.verify_serial_images(backend,os.path,expected,acquire,released)
    except ValueError as e:
        require(not counters['live'],'UNCONFIRMED')
        return {'state':'REFUSED','issue':str(e),'counters':counters}
    require(not counters['live'] and value['all_leases_closed'],'UNRELEASED')
    return dict(state='CONFIRMED_LOCAL_BACKING',proof=value,counters=counters)

def invoke(abi,op,*args):
    call=abi.Frame()
    key=abi.API_NAMES.index(op)
    abi.invoke(call,key,args)
    out=call.snapshot()
    require(out['stage']==2 and out['opcode']==key,'ABI_STATUS')
    call.ack()
    return out['raw_return']
def stamp(abi,ch):
    h=int(ch._handle)
    vals=[bytearray(8) for _ in range(4)]
    require(invoke(abi,'GetProcessId',h)==ch.pid and invoke(abi,'GetProcessTimes',h,*vals)==1,'PROCESS_INSTANCE')
    return dict(pid=ch.pid,created=str(int.from_bytes(vals[0],'little')),exited=str(int.from_bytes(vals[1],'little')))
def launch(cfg,role,ready,identity):
    require(role in ORDER and time.perf_counter_ns()<cfg['end'],'DEADLINE')
    cmd=[cfg['python'],'-I','-S','-B','-X','utf8',cfg['script']['path'],'--local-input-only',role,ready['sha256'],str(os.getpid())]
    env={'SystemRoot':r'C:\Windows','WINDIR':r'C:\Windows'}
    with subprocess.Popen(cmd,env=env,cwd=cfg['cwd'],stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE,close_fds=True,creationflags=8) as ch:
        birth=identity(ch)
        rec=put(role+'.birth.json',dict(owner=os.getpid(),stamp=birth,ready=ready,observed=time.perf_counter_ns()))
        late=False
        try:out,err=ch.communicate(timeout=max(.1,(cfg['end']-time.perf_counter_ns())/1e9))
        except subprocess.TimeoutExpired:
            late=True
            put(role+'.cutoff.json',dict(state='UNKNOWN_NO_RETRY',birth=rec))
            out,err=ch.communicate()
        last=identity(ch)
        code=ch.returncode
        eof=ch.stdout.closed and ch.stderr.closed
    ch._handle.Close()
    so=save(role+'.stdout.raw',out)
    se=save(role+'.stderr.raw',err)
    stop=time.perf_counter_ns()
    terminal=put(role+'.terminal.json',dict(birth=rec,terminal=last,exit=code,stdout=so,stderr=se,
        stdout_read_to_end=eof,stderr_read_to_end=eof,original_closed=True,late=late,observed=stop))
    require(birth['pid']==last['pid'] and birth['created']==last['created'] and int(last['exited'])>int(birth['created'])
        and int(birth['exited'])==0 and eof and stop<cfg['end'] and not late and not err and code==0,'TERMINAL_'+role)
    payload=json.loads(out)
    require(payload['role']==role and payload['pid']==ch.pid and payload['state']=='RECORDED_PREFIX_ONLY','REPLY')
    require(doc(payload['result'])['pid']==ch.pid,'SUMMARY_ID')
    return terminal
def names(abi):
    current=invoke(abi,'GetCurrentProcess')
    hs=bytearray(4096)
    num=bytearray(4)
    require(invoke(abi,'K32EnumProcessModulesEx',current,hs,len(hs),num,3)==1,'IMAGE_ENUM')
    size=int.from_bytes(num,'little')
    require(size>0 and size<=len(hs) and size%8==0,'WIDTH')
    paths=[]
    for i in range(0,size,8):
        h=int.from_bytes(hs[i:i+8],'little')
        path=bytearray(2048)
        n=invoke(abi,'K32GetModuleFileNameExW',current,h,path,1024)
        require(0<n<1024,'PATH_LENGTH')
        paths.append(bytes(path[:n*2]).decode('utf-16-le'))
    return paths

def controlled_import(target,charge,deadline):
    budget=target.Budget.__new__(target.Budget)
    budget.limits=dict(io=10000,win32=512,handles=16)
    budget.used=dict.fromkeys(budget.limits,0)
    budget.take('io',charge['io'])
    budget.take('win32',charge['win32'])
    start=time.monotonic()
    budget.deadline=min(start+20,deadline-10)
    budget.read_deadline=min(start+25,deadline-5)
    budget.hard_deadline=min(start+30,deadline)
    budget.current_row=None
    budget.attempt_witnesses=[]
    target.ACTIVE_BUDGET=budget
    native=target.Native(budget,{'_capacity':{'successor_native_cleanup_reserve':88}})
    before=dict(target.PRE_IO)
    finder,consumed=target.make_t01_source_finder(native)
    sys.meta_path.insert(0,finder)
    try:
        import shutil,bz2,lzma
    finally:
        sys.meta_path.remove(finder)
    require(set(consumed)==set(target.T01_PYTHON_MODULES),'T01_FOUR_SOURCES')
    observed=target.observe_t01_loaded_paths()
    images=target.verify_t01_extension_images(native)
    ownership=target.worker_native_custody(native)
    require(ownership['state']=='RELEASE_CONFIRMED','W_ORIGINALS')
    return dict(python=consumed,observed=observed,extensions=images,custody=ownership,
        before=before,after=dict(target.PRE_IO),budget=budget.used)
def main():
    require(len(sys.argv)==5 and sys.argv[1]=='--local-input-only' and sys.argv[2] in ORDER,'ARGS')
    role=sys.argv[2]
    ready=ref(LIVE/'ready.json')
    require(ready['sha256']==sys.argv[3] and os.getppid()==int(sys.argv[4]),'FIXTURE_PARENT')
    cfg=doc(ready)
    require(cfg['script']==ref(Path(__file__)) and Path(sys.executable)==Path(cfg['python']) and
        Path.cwd()==Path(cfg['cwd']) and cfg['formal_role_starts']==0 and cfg['mode']=='ordinary_component_only','SCOPE')
    require(sys.version_info[:2]==(3,12) and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
        and sys.flags.utf8_mode,'RUNTIME')
    require(time.perf_counter_ns()<cfg['end'],'FIRST_DEADLINE')
    issued=put(role+'.intent.json',dict(role=role,parent=os.getppid(),host=os.getpid(),ready=ready,start=time.perf_counter_ns()))
    result=dict(role=role,pid=os.getpid(),parent=os.getppid(),issued=issued,state='UNKNOWN_NO_RETRY',
        formal_native_starts=0,formal_R56_starts=0,driver_calls=0,formal_roles=0,automatic_retries=0)
    try:
        inputs={Path(x['path']):x for x in cfg['records']}
        source=cfg['loader']
        directory=Path(source['path']).parent
        require(directory==ROOT/'G2_V1223_R56_TERMINAL_WINDOW_CLOSED_BUILD_V1'/'STAGED','TEST_LOCATION')
        loader=types.ModuleType('_component_prefix')
        loader.__file__=source['path']
        exec(compile(read(source),source['path'],'exec',dont_inherit=True),loader.__dict__)
        require(loader._QUALIFIED_LOADER_READY is False and Path(loader._ROOT)==Path(source['future_path']).parent,'GATE')
        for leaf,n,h in loader._SPECS.values():
            r=inputs[directory/leaf]
            require(r['bytes']==n and r['sha256']==h,'LOADER_INPUT')
        loader._ROOT=str(directory)
        target,charge=loader.prepare(role)
        target.runtime()
        require(loader._QUALIFIED_LOADER_READY is False and not target._prepared_role_arguments,'NO_DISPATCH')
        result['loader_charge']=charge
        result['target']=target.__file__
        abi=target._DIRECT_COMPONENTS['backend']
        require(Path(abi.__file__)==Path(cfg['abi']),'STAGED_ABI')
        verifier=sys.modules['serial_image_consumer']
        require(Path(verifier.__file__)==directory/'serial_image_consumer.py','STAGED_CHECK')
        result['initial']=names(abi)
        result['already_loaded_T01']=sorted(set(('bz2','lzma','shutil','_compression','_bz2','_lzma')).intersection(sys.modules))
        require(not result['already_loaded_T01'],'EXPECTED_COLD_T01')
        for label in ('fixed_17','fixed_18'):
            result[label]=measure(abi,verifier,cfg[label],inputs)
        result['initial_time']=time.perf_counter_ns()
        if role=='W':
            target.verify_t01_runtime_catalogue(cfg['t01'])
            result['imports']=controlled_import(target,charge,time.monotonic()+(cfg['end']-time.perf_counter_ns())/1e9)
        else:
            result['child']=launch(cfg,ORDER[ORDER.index(role)+1],ready,lambda ch:stamp(abi,ch))
        result['last']=names(abi)
        result['last_time']=time.perf_counter_ns()
        require(result['last_time']<cfg['end'],'END_DEADLINE')
        result['state']='RECORDED_PREFIX_ONLY'
    except BaseException as exc:
        result['error']=dict(type=type(exc).__name__,message=str(exc)[:380])
    reported=put(role+'.local.json',result)
    print(json.dumps(dict(role=role,pid=os.getpid(),result=reported,state=result['state'],issue=result.get('error'))),flush=True)
    return 0 if result['state']=='RECORDED_PREFIX_ONLY' else 2
if __name__=='__main__':raise SystemExit(main())
