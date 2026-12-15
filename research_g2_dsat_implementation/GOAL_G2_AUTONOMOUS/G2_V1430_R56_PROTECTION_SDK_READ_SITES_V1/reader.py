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
    msg=json.loads(sys.stdin.buffer.readline(4097))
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


    import ast,stat
    from types import SimpleNamespace as NS
    globals().update(hashlib=NS(sha256=sha256), NS=NS, stat=stat, ast=ast)
    def method(tree,key):return next(n for n in tree.body if getattr(n,'name',None)==key)
    def snippet(nodes,scope):
        exec(compile(ast.Module(nodes,type_ignores=[]),'<read-site-only>','exec',dont_inherit=True),scope)
    script=ast.parse(fetch(plan['factory']))
    snippet([method(script,'instrument')],globals())
    tree=ast.parse(fetch(plan['root']))
    base=dict(os=os,time=time,hashlib=hashlib,counter={'calls':0,'read_bytes':0},bootstrap_events=[])
    nodes=[x for x in tree.body if isinstance(x,ast.Assign)and getattr(x.targets[0],'id',None)in ('SDK','SDK_BYTES','SDK_SHA')]
    nodes+=[method(tree,'need'),method(tree,'RootBudget'),method(method(tree,'main'),'initial_read')]
    snippet(nodes,base)
    check=method(method(tree,'Protection'),'__init__')
    parts=[n for n in check.body if n.lineno in (124,125)]
    assert len(parts)==2 and {x.func.id for n in parts for x in ast.walk(n) if isinstance(x,ast.Call)and isinstance(x.func,ast.Name)}=={'reader','need','len'}
    selected=plan['core']
    assert (base['SDK'],base['SDK_BYTES'],base['SDK_SHA'])==(selected['path'],selected['bytes'],selected['sha256'])
    cap={'io':256,'read_bytes':1048576,'win32':128,'clocks':256,'control':1,'payload':1,'directories':1,'pipe_hint':1}
    def budget():return base['RootBudget'](cap,time.monotonic())
    seen={}
    base['bootstrap_budget']=budget()
    base['reader']=base['initial_read']
    snippet(parts,base)
    real=base.pop('raw')
    assert base['counter']==dict(calls=4,read_bytes=187149)
    seen['ROOT_initial']=dict(used=base['bootstrap_budget'].used,counter=base['counter'],events=base['bootstrap_events'],
        bytes=len(real),sha256=sha256(real).hexdigest())
    handle,row=sdk.hash_and_pin(api,Path(selected['path']),selected['sha256'],require_unique_link=True)
    try:
        assert row==selected and not handle.closed and meter.live_handles==1
        for who,key in [('H','bounded_read'),('L','read_bytes')]:
            holder=instrument(fetch(plan[who]),who)
            env=holder.context
            env['reader']=env[key]
            assert env['PROTECTION_SDK']==selected['path']
            used=budget()
            if who=='H':env['IO_STATE']['budget']=used
            else:env['ACTIVE_BUDGET']=used
            env.update({k:base[k] for k in ('SDK','SDK_BYTES','SDK_SHA','need')})
            snippet(parts,env)
            b=env.pop('raw')
            assert b==real and not handle.closed and all(z['ok'] for z in holder.calls)
            assert holder.counter['calls']==len(holder.calls)==used.used['io']
            c=dict(calls=holder.counter['calls'],read_bytes=holder.counter['read_bytes'])
            assert c['read_bytes']==len(real)+1
            seen[who]=dict(used=used.used,counter=c,events=holder.calls,bytes=len(b),sha256=sha256(b).hexdigest())
        now=time.perf_counter_ns()
        raw=json.dumps(dict(entries=seen,pinned=row),sort_keys=True,separators=(',',':')).encode('ascii')
        key=sha256(raw).hexdigest()
        print(json.dumps(dict(held=1,pid=os.getpid(),parent=os.getppid(),at=now,commitment=key,readers=len(seen))),flush=True)
        answer=json.loads(sys.stdin.buffer.readline(4097))
        assert answer['pid']==os.getpid() and answer['parent']==os.getppid() and answer['commitment']==key
        assert answer['data_only'] and now<answer['at']<time.perf_counter_ns()<msg['end']
        api.source_end_identity(handle,row)
    finally:
        handle.close(tail=True)
    assert handle.closed and not api.owned and not api.files.pending and not meter.live_handles and not meter.retained
    total=meter.n+sum(x['counter']['calls']for x in seen.values())
    reads=meter.bytes+sum(x['counter']['read_bytes'] for x in seen.values())
    assert total<=256 and reads<=1048576
    data=dict(request=msg,confirm=answer,entries=seen,pinned=row,live=meter.live_handles,original_closed=handle.closed,
        charges=meter.all,sdk_calls=meter.n,sdk_requested=meter.bytes,methods=api.files.completed,
        all_requests=reads,all_calls=total,official_starts=0,formal_credit=0,scope='ordinary read methods only')
    binary=(json.dumps(data,sort_keys=True,separators=(',',':'))+'\n').encode('ascii')
    assert len(binary)<=65536 and sys.stdout.buffer.write(binary)==len(binary)
    sys.stdout.buffer.flush()
if __name__=='__main__':main()
