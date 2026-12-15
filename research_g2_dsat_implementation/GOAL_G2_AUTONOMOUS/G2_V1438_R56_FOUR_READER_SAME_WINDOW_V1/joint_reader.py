"""Single-source verification only. No execution or import of the transported SDK bytes."""
from contextlib import contextmanager
from pathlib import Path
from _sha2 import sha256
import importlib.util
import sys,os,json,types,threading,time

def fetch(rec):
    with Path(rec['path']).open('rb',buffering=0)as f:data=f.read(rec['bytes']+1)
    assert len(data)==rec['bytes'] and sha256(data).hexdigest()==rec['sha256']
    return data
def guard(event,args):
    if event.startswith(('subprocess.','sqlite3.','socket.')) or event in ('os.exec','os.spawn','os.remove','os.mkdir','os.rmdir','os.rename','os.symlink','os.link','os.system'):
        raise RuntimeError(event)
    if event=='open' and args[2]&(os.O_TRUNC|os.O_APPEND|os.O_RDWR|os.O_CREAT|os.O_WRONLY):
        raise RuntimeError('NO_WRITES')
def load(t,name):
    assert name not in sys.modules
    module=types.ModuleType(name)
    module.__file__=t['path']
    sys.modules[name]=module
    exec(compile(fetch(t),module.__file__,'exec',dont_inherit=True),module.__dict__)
    return module
class Meter:
    def __init__(self,deadline):
        self._lock=threading.RLock()
        self.live_handles=self.peak_handles=self.n=self.bytes=0
        self.retained=[]
        self.all=[]
        self.deadline=deadline
    def hold(self):
        self.live_handles+=1
        self.peak_handles=max(self.live_handles,self.peak_handles)
        assert self.live_handles<=73
    def released(self):
        assert self.live_handles>0
        self.live_handles-=1
    def charge(self,operation,calls=1,read=0,tail=False):
        assert calls==1 and isinstance(read,int) and read>=0
        assert not tail or operation.startswith('CloseHandle:')
        assert self.n+1<=3196 and self.bytes+read<=3744304
        assert operation.startswith('CloseHandle:') or time.perf_counter_ns()<self.deadline
        self.n+=calls;self.bytes+=read
        self.all.append([operation.partition(':')[0],read])

def endpoint_probe(api, h, size, meter, self_process):
    """Position the same read-only file object. All reads use the held SDK handle."""
    import _winapi, msvcrt
    assert size>=0 and api.owned.get(h.value) is h and not h.closed
    alias=None
    start=meter.n
    if size:
        assert meter.live_handles==72 and meter.n+7<=3196
        meter.charge('DuplicateHandle_file_position')
        alias=_winapi.DuplicateHandle(self_process,h.value,self_process,0x120089,False,0)
        meter.hold()
        fd=None
        try:
            assert alias>0 and alias not in api.owned
            meter.charge('Open_osfhandle_readonly')
            fd=msvcrt.open_osfhandle(alias,os.O_BINARY|os.O_RDONLY|os.O_NOINHERIT)
            meter.charge('Get_osfhandle_confirmation')
            assert msvcrt.get_osfhandle(fd)==alias
            meter.charge('Lseek_end_minus_one')
            assert os.lseek(fd,size-1,os.SEEK_SET)==size-1
        finally:
            meter.charge('CloseHandle:temporary_local',tail=True)
            if fd is None:
                _winapi.CloseHandle(alias)
            else:
                os.close(fd)
            meter.released()
    assert meter.live_handles==72 and not h.closed
    byte=api.read(h,1) if size else b''
    assert len(byte)==int(bool(size))
    assert api.read(h,1)==b''
    return dict(handle=h.value,alias=alias,offset=max(0,size-1),byte=byte.hex(),first=start,end=meter.n)

def same_handle_full(api,h,row,meter):
    assert api.owned.get(h.value) is h and not h.closed
    start=meter.n
    api.seek_zero(h)
    left=row['bytes']
    checksum=sha256()
    last=b''
    while left:
        n=min(65536,left)
        part=api.read(h,n)
        assert len(part)==n
        checksum.update(part)
        last=part[-1:]
        left-=n
    assert api.read(h,1)==b''
    api.source_end_identity(h,row)
    assert checksum.hexdigest()==row['sha256']
    return dict(handle=h.value,first=start,end=meter.n,last=last.hex(),sha256=checksum.hexdigest())

def invoke(abi,op,*args):
    call=abi.Frame()
    key=abi.API_NAMES.index(op)
    abi.invoke(call,key,args)
    out=call.snapshot()
    need(out['stage']==2 and out['opcode']==key,'ABI_STATUS')
    call.ack()
    return out['raw_return']

def stamp(abi,h,pid):
    times=[bytearray(8) for _ in range(4)]
    need(invoke(abi,'GetProcessId',h)==pid and invoke(abi,'GetProcessTimes',h,*times)==1 and
            not any(times[1]),'LIVE_ORIGINAL')
    return dict(pid=pid,created=str(int.from_bytes(times[0],'little')))


def need(x,key):
    if not x:raise RuntimeError(key)

def main():
    assert __debug__ and sys.version_info[:2]==(3,12) and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and sys.flags.utf8_mode
    sys.addaudithook(guard)

    assert len(sys.argv)==4 and sys.argv[1]=='--four-archives-window' and sys.argv[2] in ('ROOT','H','L','W')
    role=sys.argv[2]
    def compact(obj):return json.dumps(obj,ensure_ascii=True,separators=(',',':'),sort_keys=True).encode('ascii')
    def digest(obj):return sha256(obj).hexdigest()
    helpers=[]
    def obtain(rec):
        b=fetch(rec)
        helpers.append([rec['path'],len(b)+1])
        return b
    msg=json.loads(sys.stdin.buffer.readline(4097))
    assert sys.argv[3]==msg['config']['sha256'] and msg['role']==role
    process=msg['process']
    assert process['holder']['pid']==os.getppid() and process['recipient']['pid']==os.getpid()
    token=digest(compact([role,sys.argv[3],process,msg['end']]))
    assert token==msg['ticket']
    raw_control=obtain(msg['config'])
    plan=json.loads(raw_control)
    assert plan['holder']==process['holder'] and plan['end']==msg['end'] and plan['cwd']==str(Path.cwd())
    assert len(raw_control)<=49152 and plan['eligible'] is False
    assert plan['data_only'] and not plan['approved'] and plan['python']==sys.executable
    core=plan['core'];archive=plan['stream']
    assert core['path']==r'D:\G2-CC02-FormalHostCode-V1\cc02_windows_host_1a8397bec67994ad.py'
    assert core['sha256']=='1a8397bec67994ad92746c8de3f56b64e7fd80e1538203f107ba3c1e041a973d'
    assert core['bytes']==187148 and archive['bytes']==43029 and archive['identity']!=core['identity']
    assert archive['sha256']=='47ba81c07a73049069ae8df771a2951eac64353b148c9993f4a81ff4efc5df72'
    assert Path(archive['path']).name=='C.zlib'
    ref=plan['abi']
    obtain(ref)
    spec=importlib.util.spec_from_file_location('g2_platform_abi',ref['path'])
    abi=importlib.util.module_from_spec(spec)
    sys.modules[spec.name]=abi
    spec.loader.exec_module(abi)
    def from_locked(rec,name):
        assert name not in sys.modules
        module=types.ModuleType(name);module.__file__=rec['path']
        sys.modules[name]=module
        exec(compile(obtain(rec),rec['path'],'exec',dont_inherit=True),module.__dict__)
        return module
    reader=from_locked(plan['checker'],'_merged_data_checker')
    assert set(reader.PROFILES)=={'A','B'} and reader._SDK_DIGEST==archive['sha256']

    from types import SimpleNamespace as NS
    import ast,stat,_winapi
    globals().update(hashlib=NS(sha256=sha256),NS=NS,stat=stat,ast=ast)
    def method(tree,key):return next(n for n in tree.body if getattr(n,'name',None)==key)
    def snippet(nodes,scope):
        exec(compile(ast.Module(nodes,type_ignores=[]),'<role-read-assertions-only>','exec',dont_inherit=True),scope)
    floor=msg['end']
    t0=time.perf_counter_ns()
    def observe():
        assert time.perf_counter_ns()<floor and os.getppid()==process['holder']['pid']
        h=_winapi.OpenProcess(0x1000,False,os.getppid())
        try:owner=stamp(abi,h,os.getppid())
        finally:_winapi.CloseHandle(h)
        own=stamp(abi,invoke(abi,'GetCurrentProcess'),os.getpid())
        actual=dict(holder=owner,recipient=own)
        assert actual==process
        observed.append(time.perf_counter_ns())
        return actual
    observed=[]
    fixed=plan['fixed']
    assert len(fixed)==4 and all(row in plan['groups']['A']for row in fixed)
    selected=[row for row in plan['groups']['A']if row not in fixed]
    assert len(selected)==67 and sum(z['bytes']+1 for z in selected)==1430049
    meter=Meter(floor)
    kept=[];compare=[];reads=[]
    initial=[];at_root={}
    extra=[]
    if role!='ROOT':
        code=ast.parse(obtain(plan['factory']))
        snippet([method(code,'instrument')],globals())
        unit=instrument(obtain(plan['H'if role=='H'else 'L']),role)
        assert unit.context['PROTECTION_SDK']==core['path']
        def path_check(path):
            assert unit.check(path,access='source'if role=='H'else 'input')==Path(path)
        def fixed_probe(path,first):
            if first:path_check(path)
            s=unit.context['io_call']('stat',Path(path).stat)
            assert stat.S_ISREG(s.st_mode) and s.st_nlink==1 and not s.st_file_attributes&0x400
            return s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_nlink
    else:
        for name in ('r56_descriptor','file_facade','process_facade','direct_sdk'):
            sdk=from_locked(plan['tools'][name],name)
        api=sdk.Win32(meter,abi)
        call=api.files._call
        def log(op,args):
            result,rec=call(op,args)
            if op==22:
                reads.append([meter.n,args[0],args[2],result['stage'],int(result['raw_return']),result['raw_transferred']])
                assert result['stage']==2 and result['raw_return']
            return result,rec
        api.files._call=log
    @contextmanager
    def physical():
        if role!='ROOT':
            yield
            return
        try:
            for row in selected:
                path=Path(row['path'])
                h=api.open(path,0x80020080,share=1)
                kept.append((h,row))
                facts=api.identity(h,path,require_unique_link=True)
                assert facts['identity']==row['identity'] and facts['bytes']==row['bytes'] and not facts['directory']
                api.source_end_identity(h,row)
            at_root['catalogue']=meter.n
            for row in [*fixed,core]:
                h,facts=sdk.hash_and_pin(api,Path(row['path']),row['sha256'],require_unique_link=True)
                kept.append((h,row))
                assert facts==row
                initial.append(dict(handle=h.value,identity=facts['identity'],sha256=facts['sha256']))
            at_root['additional']=meter.n
            assert len(api.owned)==len(kept)==72
            yield
            assert len(api.owned)==len(kept)==72
            meter.charge('GetCurrentProcess_pseudo')
            pseudo=_winapi.GetCurrentProcess()
            for h,row in kept[:67]:
                item=endpoint_probe(api,h,row['bytes'],meter,pseudo)
                compare.append(dict(identity=row['identity'],endpoint=item))
            at_root['endpoint']=meter.n
            for (h,row),item in zip(kept[:67],compare,strict=True):
                seq=same_handle_full(api,h,row,meter)
                assert seq['last']==item['endpoint']['byte'] and seq['handle']==item['endpoint']['handle']
                item['direct']=seq
            at_root['sequential']=meter.n
            for h,row in kept:
                assert not h.closed
                facts=api.identity(h,Path(row['path']),require_unique_link=True)
                assert facts['identity']==row['identity'] and facts['bytes']==row['bytes']
                api.source_end_identity(h,row)
            at_root['terminal']=meter.n
        finally:
            for h,row in reversed(kept):
                if not h.close_attempted:h.close(tail=True)
        assert not api.owned and not api.files.pending and not meter.live_handles and not meter.retained
        assert all(h.closed for h,row in kept) and len(api.records)==144
        assert sum(x['state']=='CLOSED'for x in api.records)==72
    @contextmanager
    def descriptor_check():
        if role=='W':
            yield None
            return
        if role!='ROOT':
            path_check(core['path'])
            extra.extend(unit.calls)
        root=ast.parse(obtain(plan['root']))
        lines=[q for q in method(method(root,'Protection'),'__init__').body if q.lineno in (124,125)]
        assert len(lines)==2 and {x.func.id for n in lines for x in ast.walk(n) if isinstance(x,ast.Call)and isinstance(x.func,ast.Name)}=={'reader','need','len'}
        env=dict(hashlib=hashlib)
        snippet([x for x in root.body if isinstance(x,ast.Assign)and getattr(x.targets[0],'id',None) in ('SDK','SDK_SHA','SDK_BYTES')]+[method(root,'need')],env)
        assert (env['SDK'],env['SDK_BYTES'],env['SDK_SHA'])==(core['path'],core['bytes'],core['sha256'])
        with sample.opened(Path(core['path']),(core['identity'],core['bytes'],1))as(h,facts):
            @contextmanager
            def check(row):
                assert row==core and sample.facts(h)==facts
                yield facts
                assert sample.facts(h)==facts
            def candidate(path,maximum):
                assert (path,maximum)==(core['path'],core['bytes'])
                with sample.opened(Path(archive['path']),(archive['identity'],archive['bytes'],1))as (handle,_):
                    assert handle!=h
                    packet=sample.bytes_of(handle,archive['bytes'])
                    body,profile=reader.sdk_data([core],packet,check)
                    assert profile==plan['sdk_profile'] and profile['stream_end']
                return body
            env['reader']=candidate
            snippet(lines,env)
            data=env.pop('raw')
            assert sha256(data).hexdigest()==core['sha256'] and len(data)==core['bytes']
            evidence=dict(identity=facts[0],handle=h,sha256=digest(data),length=len(data))
            del data
            assert sample.live==1
            yield evidence
            assert sample.facts(h)==facts

    machine=reader.SourceBatch(role,reader,raw_control,msg['config']['sha256'],floor,abi)
    sample=reader.Window(abi,floor)
    joint={}
    with physical(),descriptor_check() as sdk_receipt:
        def monitor():
            active=observe()
            if len(observed)==len(reader.MEMBERS[role])+2:
                assert machine.state=='UNKNOWN_NO_RETRY' and not joint
                assert list(machine.parts)==list(reader.MEMBERS[role])
                assert all(not h.closed for h,row in kept)
                assert len(kept)==(72 if role=='ROOT' else 0)
                assert sample.live==int(role!='W')
                signature=dict(role=role,parts=machine.parts,token=token,program=plan['checker']['sha256'],
                               pending=sdk_receipt,held=[q['identity']for h,q in kept],initial=initial)
                proof=digest(compact(signature))
                print(compact(dict(role=role,process=process,ticket=token,proof=proof,at=time.perf_counter_ns(),
                    state='BODIES_VERIFIED_ORIGINALS_HELD')).decode('ascii'),flush=True)
                reply=json.loads(sys.stdin.buffer.readline(4097))
                assert reply['ticket']==token and reply['role']==role and reply['members'][role]==proof
                assert set(reply['members'])=={'ROOT','H','L','W'} and reply['data_release_only']
                assert observed[-1]<reply['observed']<time.perf_counter_ns()<floor
                joint.update(request=signature,release=reply)
                assert observe()==active
            return active
        if role=='ROOT':
            batch=machine.run(monitor)
            result=machine.finish(monitor,process)
            ack=dict(role=role,proof=batch,last=result,formal_credit=0)
        else:
            cert=compact(dict(schema='g2-v1396-data-digests/1',role=role,data_only=True,process=process,batch=msg['config']['sha256'],fixed=fixed))
            assert digest(cert)==msg['fixed_pin']
            session=reader.FixedDataSession(machine,role,cert,process,fixed,msg['fixed_pin'],fixed_probe)
            ack=session.check_once(monitor)
            assert ack['verified']==fixed and session.state=='COMPLETE_DATA_ONLY' and unit.counter['read_bytes']==0
            assert ack['formal_credit']==0
        assert machine.state=='DATA_VERIFIED_ONLY' and joint
    assert sample.live==meter.live_handles==0
    checks=unit.calls if role!='ROOT' else []
    assert all(v['ok'] for v in checks)
    entries=[part['counts'] for part in machine.parts.values()]+[sample.count]
    total=meter.n+len(checks)+sum(sum(c[k] for k in ('lstat','opened','closed','identity_calls','body_calls'))for c in entries)
    amount=meter.bytes+sum(c['metadata']+c['body_requests']for c in entries)
    assert total<=4096 and amount<=4194304 and time.perf_counter_ns()<floor
    reply=dict(status=machine.state,role=role,process=process,request=joint['request'],release=joint['release'],fixed=ack,
       c_cost=sample.count,extra_checks=checks,live=0,helpers=helpers,observations=observed,
       sdk=dict(log=meter.all,reads=reads,full=compare,phases=at_root,peak=meter.peak_handles,closed=len(kept)),
       calls=total,requests=amount,at=time.perf_counter_ns(),start=t0,formal_credit=0,role_starts=0)
    raw=compact(reply)+b'\n'
    assert len(raw)<196608 and sys.stdout.buffer.write(raw)==len(raw)
    sys.stdout.buffer.flush()
if __name__=='__main__':main()
