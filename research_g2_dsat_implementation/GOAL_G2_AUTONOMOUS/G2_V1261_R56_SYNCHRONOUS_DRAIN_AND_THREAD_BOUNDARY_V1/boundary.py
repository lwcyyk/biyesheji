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

def main():
    require(__debug__ and len(sys.argv)==5 and sys.argv[1:3]==['--local-input-only','H'],'SCOPE')
    ready=ref(LIVE/'ready.json')
    require(ready['sha256']==sys.argv[3] and os.getppid()==int(sys.argv[4]),'PARENT')
    cfg=doc(ready)
    require(cfg['mode']=='ordinary_thread_control' and cfg['script']==ref(Path(__file__)) and Path.cwd()==Path(cfg['cwd']),'SOURCE')
    require(Path(sys.executable)==Path(cfg['python']) and sys.version_info[:2]==(3,12) and sys.flags.isolated and
        sys.flags.no_site and sys.dont_write_bytecode and sys.flags.utf8_mode and time.perf_counter_ns()<cfg['end'],'TIME')
    issued=put('H.intent.json',dict(pid=os.getpid(),parent=os.getppid(),ready=ready,begin=time.perf_counter_ns()))
    result=dict(state='UNKNOWN_NO_RETRY',issued=issued,pid=os.getpid(),parent=os.getppid(),samples=[],
        formal_R56_starts=0,formal_native_starts=0,role_mains=0,automatic_retries=0)
    try:
        source=cfg['loader']
        directory=Path(source['path']).parent
        require(directory==ROOT/'G2_V1223_R56_TERMINAL_WINDOW_CLOSED_BUILD_V1'/'STAGED','LOCAL_ONLY')
        loader=types.ModuleType('_test_module')
        loader.__file__=source['path']
        exec(compile(read(source),source['path'],'exec',dont_inherit=True),loader.__dict__)
        require(loader._QUALIFIED_LOADER_READY is False and Path(loader._ROOT)==Path(source['future_path']).parent,'GATE')
        inputs={Path(x['path']):x for x in cfg['records']}
        for leaf,size,h in loader._SPECS.values():
            row=inputs[directory/leaf]
            require((row['bytes'],row['sha256'])==(size,h),'INPUT_DIGEST')
        loader._ROOT=str(directory)
        actor,charge=loader.prepare('H')
        actor.runtime()
        abi=actor._DIRECT_COMPONENTS['backend']
        consumer=sys.modules['serial_image_consumer']
        require(Path(abi.__file__)==Path(cfg['abi']) and Path(consumer.__file__)==directory/'serial_image_consumer.py','MODE')
        result['loader_charge']=charge
        def sample(label):
            begin=time.perf_counter_ns()
            paths=names(abi)
            result['samples'].append(dict(step=label,begin=begin,end=time.perf_counter_ns(),paths=paths))
        sample('runtime_ready')
        result['entry']=measure(abi,consumer,cfg['before'],inputs)
        sample('entry_backing_checked')
        payload="import sys; value=sys.stdin.buffer.read(1); sys.stdout.buffer.write(b'OK' if value==b'Q' else b'ERR'); sys.stdout.buffer.flush(); raise SystemExit(0 if value==b'Q' else 3)"
        cmd=[cfg['python'],'-I','-S','-B','-X','utf8','-c',payload]
        env={'SystemRoot':r'C:\Windows','WINDIR':r'C:\Windows'}
        result['child_code_sha256']=sha256(payload.encode()).hexdigest()
        sample('before_child')
        with subprocess.Popen(cmd,env=env,cwd=cfg['cwd'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,
                       stderr=subprocess.PIPE,close_fds=True,creationflags=8) as ch:
            sample('after_create')
            b=stamp(abi,ch)
            result['birth']=put('inert.birth.json',dict(original=b,parent=os.getpid(),observed=time.perf_counter_ns()))
            sample('after_creation_stamp')
            require(ch.stdin.write(b'Q')==1,'FIXED_STIMULUS')
            ch.stdin.close()
            late=False
            sample('after_stdin_close')
            try:
                ch.wait(timeout=max(.1,(cfg['end']-time.perf_counter_ns())/1e9))
            except subprocess.TimeoutExpired:
                late=True
                put('inert.cutoff.json',dict(state='UNKNOWN_NO_RETRY',birth=result['birth']))
                ch.wait()
            sample('after_synchronous_wait')
            out=ch.stdout.read(3)
            err=ch.stderr.read(1)
            eof=ch.stdout.read(1)==b'' and ch.stderr.read(1)==b''
            ch.stdout.close()
            ch.stderr.close()
            sample('after_synchronous_eof')
            terminal=stamp(abi,ch)
            eof=eof and ch.stdout.closed and ch.stderr.closed
            code=ch.returncode
        ch._handle.Close()
        sample('after_original_close')
        result.update(child=dict(stdout=save('inert.stdout.raw',out),stderr=save('inert.stderr.raw',err),
                terminal=terminal,exit=code,closed=True,streams_ended=eof,late=late))
        require(eof and code==0 and out==b'OK' and not err and not late and b['exited']=='0' and b['pid']==terminal['pid']
            and b['created']==terminal['created'] and int(terminal['exited'])>int(b['created']),'ORIGINAL')
        sample('after_two_raw_archives')
        result['synchronous_at_end']=measure(abi,consumer,cfg['before'],inputs)
        sample('after_synchronous_backing_check')
        import threading
        started,release=threading.Event(),threading.Event()
        def single():
            started.set()
            release.wait(3)
        test_thread=threading.Thread(target=single)
        sample('thread_constructed')
        try:
            test_thread.start()
            require(started.wait(2) and test_thread.is_alive(),'THREAD_NOT_READY')
            sample('single_thread_active')
            require(test_thread.is_alive(),'THREAD_ALREADY_DONE')
            result['observed_thread']=test_thread.native_id
        finally:
            release.set()
            if test_thread.ident is not None:test_thread.join(timeout=2)
        require(not test_thread.is_alive(),'THREAD_NOT_JOINED')
        result['thread_joined']=True
        sample('after_thread_join')
        result['prior_at_end']=measure(abi,consumer,cfg['before'],inputs)
        result['expanded_at_end']=measure(abi,consumer,cfg['later'],inputs)
        result['end']=time.perf_counter_ns()
        require(result['end']<cfg['end'],'TOTAL_TIME')
        result['state']='RECORDED_PREFIX_ONLY'
    except BaseException as error:
        result['error']=dict(kind=type(error).__name__,message=str(error)[:400])
    summary=put('H.local.json',result)
    print(json.dumps(dict(role='H',pid=os.getpid(),state=result['state'],result=summary,issue=result.get('error'))),flush=True)
    return 0 if not result.get('error') else 2
if __name__=='__main__':raise SystemExit(main())