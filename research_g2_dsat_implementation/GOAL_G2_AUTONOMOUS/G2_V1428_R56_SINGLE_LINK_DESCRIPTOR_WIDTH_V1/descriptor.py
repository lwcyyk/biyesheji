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
        assert self.live_handles<=101
    def released(self):
        assert self.live_handles>0
        self.live_handles-=1
    def charge(self,operation,calls=1,read=0,tail=False):
        assert calls in (1,5) and isinstance(read,int) and read>=0
        assert not tail or operation.startswith('CloseHandle:')
        assert self.n+calls<=4096 and self.bytes+read<=4194304
        assert operation.startswith('CloseHandle:') or time.perf_counter_ns()<self.deadline
        self.n+=calls;self.bytes+=read
        self.all.append([operation.partition(':')[0],calls,read])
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


    targets=plan['selected']
    assert len(targets)==len({x['identity']for x in targets})==101
    info=sys.modules['r56_descriptor'].descriptor_owner_control
    allowed=('S-1-5-18','S-1-5-32-544',sdk.TRUSTED_INSTALLER_SID)
    def bind(h,row):
        facts=api.identity(h,Path(row['path']),require_unique_link=True)
        assert not facts['directory'] and facts['identity']==row['identity'] and facts['bytes']==row['bytes']
        return facts
    def compact(obj):return json.dumps(obj,ensure_ascii=True,sort_keys=True,separators=(',',':')).encode('ascii')
    first_bytes={}
    held=[]
    outcomes=[]
    start=time.perf_counter_ns()
    try:
        for row in targets:
            h=api.open(Path(row['path']),0x80020080,share=1)
            held.append((h,row))
            bind(h,row)
            obj=api.descriptor(h)
            assert 20<=len(obj['raw'])<=4096 and sha256(obj['raw']).hexdigest()==obj['sha256']
            first_bytes[h.value]=obj["raw"]
            outcomes.append(dict(identity=row['identity'],handle=h.value,width=len(obj['raw']),descriptor=obj['sha256'],
                                 owner_eligible=obj['owner'] in allowed,protected=bool(obj['protected'])))
        assert len(api.owned)==len(held)==meter.live_handles==101
        header=meter.n
        commitment=sha256(compact(outcomes)).hexdigest()
        sign=dict(at=time.perf_counter_ns(),pid=os.getpid(),parent=os.getppid(),held=101,commitment=commitment,
                  first_calls=meter.n,first_requested=meter.bytes)
        print(compact(sign).decode('ascii'),flush=True)
        reply=sys.stdin.buffer.readline(4097)
        assert 0<len(reply)<=4096 and reply.endswith(b'\n')
        confirm=json.loads(reply)
        assert confirm['commitment']==commitment and confirm['parent']==os.getppid() and confirm['pid']==os.getpid()
        assert confirm['data_only'] and sign['at']<confirm['at']<=time.perf_counter_ns()<msg['end']
        for (h,row),before in zip(held,outcomes,strict=True):
            assert not h.closed and h.value==before['handle'] and api.owned.get(h.value)is h
            # Compare full descriptor bytes through the same SDK handle.
            # The first raw value is retained locally only; it is never serialized.
            length=before['width']
            buf=bytearray(length)
            size=bytearray(4)
            meter.charge('control_descriptor_exact',read=length,calls=5)
            saved,ticket=api.files._call(27,(h.value,7,buf,length,size))
            got=int.from_bytes(size,'little')
            assert saved['raw_return'] and length==got==saved['raw_transferred']
            raw=bytes(buf)
            assert raw==first_bytes[h.value]
            current=info(raw)
            assert current['sha256']==before['descriptor'] and current['protected']==before['protected']
            assert (current['owner']in allowed)==before['owner_eligible']
            api.files._finish(ticket)
            api.source_end_identity(h,bind(h,row))
        end=meter.n
    finally:
        for h,row in reversed(held):
            if not h.close_attempted:h.close(tail=True)
    assert not api.owned and not api.files.pending and not meter.live_handles and not meter.retained
    assert len(api.records)==202 and all(h.closed for h,row in held)
    report=dict(start=start,end=time.perf_counter_ns(),request=msg,confirm=confirm,compared=outcomes,
          held_at_header=header,checked_end=end,direct_calls=meter.n,direct_read_bytes=meter.bytes,
          charges=meter.all,original_close_count=sum(r['state']=='CLOSED'for r in api.records),
          exact_descriptor_matches=len(outcomes),completed=api.files.completed,live=meter.live_handles,
          peak=meter.peak_handles,token_calls=0,access_checks=0,formal_credit=0,formal_R56_starts=0,formal_native_starts=0)
    blob=compact(report)+b'\n'
    assert len(blob)<245760 and sys.stdout.buffer.write(blob)==len(blob)
    sys.stdout.buffer.flush()
if __name__=='__main__':main()
