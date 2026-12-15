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
        assert self.live_handles<=68
    def released(self):
        assert self.live_handles>0
        self.live_handles-=1
    def charge(self,operation,calls=1,read=0,tail=False):
        assert calls==1 and isinstance(read,int) and read>=0
        assert not tail or operation.startswith('CloseHandle:')
        assert self.n+1<=256 and self.bytes+read<=1048576
        assert operation.startswith('CloseHandle:') or time.perf_counter_ns()<self.deadline
        self.n+=calls;self.bytes+=read
        self.all.append([operation.partition(':')[0],read])
def main():
    assert __debug__ and sys.version_info[:2]==(3,12) and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and sys.flags.utf8_mode
    sys.addaudithook(guard)

    assert len(sys.argv)==4 and sys.argv[1]=='--sdk-body-only' and sys.argv[2] in ('ROOT','H','L')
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
    plan=json.loads(obtain(msg['config']))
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
    reader=from_locked(plan['reader'],'_sdk_data_probe')
    reader.validate('C',[core])
    meter=Meter(msg['end'])
    from types import SimpleNamespace as NS
    import ast, stat
    globals().update(hashlib=NS(sha256=sha256),NS=NS,stat=stat,ast=ast)
    def method(tree,key):return next(n for n in tree.body if getattr(n,'name',None)==key)
    def snippet(nodes,scope):
        exec(compile(ast.Module(nodes,type_ignores=[]),'<data-check-only>','exec',dont_inherit=True),scope)
    root=ast.parse(obtain(plan['root']))
    lines=[q for q in method(method(root,'Protection'),'__init__').body if q.lineno in (124,125)]
    assert len(lines)==2 and {x.func.id for n in lines for x in ast.walk(n) if isinstance(x,ast.Call)and isinstance(x.func,ast.Name)}=={'reader','need','len'}
    env=dict(hashlib=hashlib)
    snippet([x for x in root.body if isinstance(x,ast.Assign)and getattr(x.targets[0],'id',None) in ('SDK','SDK_SHA','SDK_BYTES')]+[method(root,'need')],env)
    assert (env['SDK'],env['SDK_BYTES'],env['SDK_SHA'])==(core['path'],core['bytes'],core['sha256'])
    extra=[]
    locator=Path(core['path'])
    if role!='ROOT':
        program=ast.parse(obtain(plan['factory']))
        snippet([method(program,'instrument')],globals())
        unit=instrument(obtain(plan[role]),role)
        assert unit.context['PROTECTION_SDK']==core['path']
        assert unit.check(core['path'],access='source' if role=='H' else 'input')==locator
        extra=unit.calls
    else:
        for name in ('r56_descriptor','file_facade','process_facade','direct_sdk'):
            sdk=from_locked(plan['tools'][name],name)
        api=sdk.Win32(meter,abi)
    sample=reader.Window(abi,msg['end'])
    before=time.perf_counter_ns()
    pinned=None
    pin=None
    try:
        with sample.opened(locator,(core['identity'],core['bytes'],1))as (h,facts):
            @contextmanager
            def check(row):
                assert row==core and sample.facts(h)==facts
                yield facts
                assert sample.facts(h)==facts
            def candidate(path,maximum):
                assert (path,maximum)==(core['path'],core['bytes'])
                with sample.opened(Path(archive['path']),(archive['identity'],archive['bytes'],1))as (handle,_):
                    assert handle!=h
                    packed=sample.bytes_of(handle,archive['bytes'])
                    body,profile=reader.sdk_data([core],packed,check)
                    assert profile['stream_end'] and profile==plan['expected']
                profile_data.append(profile)
                return body
            profile_data=[]
            env['reader']=candidate
            snippet(lines,env)
            data=env.pop('raw')
            assert len(profile_data)==1 and digest(data)==core['sha256']
            assert sample.live==1
            if role=='ROOT':
                pin,pinned=sdk.hash_and_pin(api,locator,core['sha256'],require_unique_link=True)
                assert pin.value!=h and not pin.closed and pinned==core
            proof_body=dict(site=role,ref=core,artifact=archive,profile=profile_data[0],ticket=token,pinned=pinned,
                sha=digest(data),logical=len(data),identity=facts[0],original=h)
            proof=digest(compact(proof_body))
            now=time.perf_counter_ns()
            msg1=dict(state='BODIES_VERIFIED_ORIGINALS_HELD',at=now,process=process,role=role,ticket=token,proof=proof)
            print(compact(msg1).decode('ascii'),flush=True)
            release=json.loads(sys.stdin.buffer.readline(4097))
            assert release['role']==role and release['ticket']==token and release['members'][role]==proof
            assert set(release['members'])=={'H','L','ROOT'} and release['data_release_only']
            assert now<=release['observed']<=time.perf_counter_ns()<msg['end']
            if pin is not None:
                api.source_end_identity(pin,pinned)
            assert sample.facts(h)==facts
    finally:
        if pin is not None:pin.close(tail=True)
    if role=='ROOT':
        assert pin.closed and not api.owned and not api.files.pending and not meter.live_handles and not meter.retained
    op=sample.count
    assert sample.live==0 and sample.maximum==2 and op['opened']==op['closed']==2
    assert op['body_calls']==1 and op['body_requests']==43030 and op['body_returns']==43029
    direct=sum(op[k]for k in ('lstat','opened','closed','identity_calls','body_calls'))+len(extra)
    assert direct+meter.n<=256 and meter.bytes+op['body_requests']+op['metadata']<=1048576
    reply=dict(status='DATA_VERIFIED_ONLY',role=role,proof_body=proof_body,release=release,
        at=time.perf_counter_ns(),start=before,cost=op,extra_path=extra,selected_calls=direct,
        original_sdk_calls=meter.n,original_sdk_read=meter.bytes,original_charges=meter.all,
        live=sample.live,checks=helpers,formal_credit=0,protected_writes=0,role_starts=0)
    raw=compact(reply)+b'\n'
    assert len(raw)<131072 and sys.stdout.buffer.write(raw)==len(raw)
    sys.stdout.buffer.flush()
if __name__=='__main__':main()
