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
    import ast,hashlib
    src=ast.parse(fetch(plan['root']))
    check=next(k for k in src.body if getattr(k,'name',None)=='independent_artifacts')
    need=next(k for k in src.body if getattr(k,'name',None)=='need')
    selected=[x for x in check.body if 757<=x.lineno<=808]
    assert len(selected)==6 and selected[0].lineno==757 and selected[-1].end_lineno==808
    case=ast.parse("def check_files(base,protection,witness,results):\n    return files").body[0]
    case.body=selected+case.body
    ns=dict(json=json,hashlib=hashlib)
    exec(compile(ast.fix_missing_locations(ast.Module([need,case],type_ignores=[])),'<original-output-predicates>','exec'),ns)
    records=[json.loads(line)for line in fetch(plan['journal']).splitlines()]
    assert len(records)==20 and [t['variant_id'] for t in records]==plan['order']
    body=dict(variants=[t['witness']for t in records])
    results=dict(variants=[t['result']for t in records])
    assert all(x['variant_id']==y['variant_id']==k for x,y,k in zip(body['variants'],results['variants'],plan['order'],strict=True))
    paths=plan['targets']
    root=Path(plan['journal']['path']).parent
    enclosed=[]
    actual_reader=api.file_bytes
    def original(path,ceiling):
        key=str(path)
        ref=paths[key]
        assert key==ref['path'] and path.parent.parent==root and ref['bytes']<=ceiling
        facts,data=actual_reader(path,ceiling,expected_id=ref['identity'])
        assert len(data)==ref['bytes'] and sha256(data).hexdigest()==ref['sha256']
        enclosed.append(key)
        return facts,data
    api.file_bytes=original
    entries=ns['check_files'](root,types.SimpleNamespace(api=api),body,results)
    assert set(enclosed)==set(paths) and len(entries)==len(enclosed)==len(paths)==76
    assert len(api.records)==192 and not api.owned and not meter.retained and not api.files.pending and not meter.live_handles
    result=dict(request=msg,checked=entries,calls=meter.n,charges=meter.all,total=meter.bytes,peak=meter.peak_handles,
        live=meter.live_handles,path_sequence=enclosed,states=[q['state']for q in api.records],completed=api.files.completed,
        role_starts=0,formal_R56_starts=0,formal_native_starts=0,ended=time.perf_counter_ns())
    raw=(json.dumps(result,ensure_ascii=True,separators=(',',':'))+'\n').encode('ascii')
    assert len(raw)<=262144 and sys.stdout.buffer.write(raw)==len(raw)
    sys.stdout.buffer.flush()
if __name__=='__main__':main()
