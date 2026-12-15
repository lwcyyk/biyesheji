"""Measure read-only SDK operations on previously archived local files."""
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
        assert self.live_handles<=1
    def released(self):
        assert self.live_handles==1
        self.live_handles-=1
    def charge(self,operation,calls=1,read=0,tail=False):
        assert calls==1 and isinstance(read,int) and read>=0
        assert not tail or operation.startswith('CloseHandle:')
        assert self.n+1<=4096 and self.bytes+read<=4194304
        assert operation.startswith('CloseHandle:') or time.perf_counter_ns()<self.deadline
        self.n+=calls;self.bytes+=read
        self.all.append([operation.partition(':')[0],read])
def main():
    assert __debug__ and sys.version_info[:2]==(3,12) and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and sys.flags.utf8_mode
    sys.addaudithook(guard)
    msg=json.loads(sys.stdin.buffer.read(4097))
    assert msg['parent']==os.getppid() and msg['pid']==os.getpid()
    plan=json.loads(fetch(msg['cfg']))
    assert plan['data_only'] and not plan['approved'] and plan['python']==sys.executable
    ref=plan['abi']
    fetch(ref)
    s=importlib.util.spec_from_file_location('g2_platform_abi',ref['path'])
    abi=importlib.util.module_from_spec(s)
    sys.modules[s.name]=abi
    s.loader.exec_module(abi)
    for name in ('r56_descriptor','file_facade','process_facade','direct_sdk'):
        sdk=load(plan['tools'][name],name)
    meter=Meter(msg['end'])
    api=sdk.Win32(meter,abi)
    observed=[]
    for record in plan['directories']:
        directory=Path(record['path'])
        n=meter.n
        with api.open(directory,0x120081,directory=True,share=3) as handle:
            before=api.identity(handle,directory,directory=True)
            entries=api.files.enumerate_directory(handle.value,max_calls=4)
            after=api.identity(handle,directory,directory=True)
            assert before==after and set(entries)==set(record['files']) and len(entries)==len(record['files'])
        obs=dict(kind=record['kind'],directory=str(directory),before=before,after=after,entries=entries,activity=meter.all[n:],files={})
        for filename,item in record['files'].items():
            n=meter.n
            p=directory/filename
            assert str(p)==item['path']
            found,data=api.file_bytes(p,plan['caps'][filename],expected_id=item['identity'])
            checksum=sha256(data).hexdigest()
            assert found['bytes']==item['bytes'] and found['identity']==item['identity'] and checksum==item['sha256']
            obs['files'][filename]=dict(facts=found,sha256=checksum,activity=meter.all[n:])
        observed.append(obs)
        assert not api.owned and not api.files.pending and not meter.retained and meter.live_handles==0
    assert len(observed)==21 and len(api.records)==2*(21+84) and all(t['state']in ('OWNED','CLOSED')for t in api.records)
    result=dict(request=msg,observed=observed,calls=meter.n,total=meter.bytes,peak=meter.peak_handles,
        terminal=meter.live_handles,states=[t['state']for t in api.records],completed=api.files.completed,
        role_starts=0,formal_R56_starts=0,formal_native_starts=0,ended=time.perf_counter_ns())
    raw=(json.dumps(result,ensure_ascii=True,separators=(',',':'))+'\n').encode('ascii')
    assert len(raw)<=262144 and sys.stdout.buffer.write(raw)==len(raw)
    sys.stdout.buffer.flush()
if __name__=='__main__':main()
