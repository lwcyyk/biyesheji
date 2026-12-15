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
        assert self.n+1<=3196 and self.bytes+read<=3744304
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

    bundle=load(plan['source_batch'],'_observed_data_group')
    selected=plan['selected']
    assert len(selected)==67 and sum(row['bytes']+1 for row in selected)==1430049
    assert len(set(r['identity']for r in selected))==67 and all(r in plan['A'] for r in selected)
    bundle.validate('A',plan['A'])
    assert plan['archive']['sha256']==bundle.EXPECTED_DIGEST['A']
    handles=[]
    def compare_shape(row,found):
        assert found['identity']==row['identity'] and found['bytes']==row['bytes'] and found['directory'] is False
    def raw_assertion(before,known):
        assert set(known)=={'path','identity','bytes','sha256'} and known==before
    stats=[];rechecked=[]
    tick=time.perf_counter_ns
    lines=0
    start=tick()
    live=None
    try:
        for row in selected:
            path=Path(row['path'])
            h=api.open(path,0x80020080,share=1)
            handles.append((h,row))
            first=api.identity(h,path,require_unique_link=True)
            compare_shape(row,first)
        assert len(handles)==len(api.owned)==67
        group=bundle.Window(abi,msg['end'])
        profile=group.packed(bundle,'A',plan['A'],plan['archive'])
        assert profile['files']==71 and profile['stream_end'] and group.live==0 and group.maximum==2
        assert group.ids==[r['identity']for r in plan['A']]
        op=group.count
        group_calls=sum(op[n]for n in ('lstat','opened','closed','identity_calls','body_calls'))
        group_reads=op['metadata']+op['body_requests']
        assert group_calls<=900 and group_reads<=450000
        seen={z['path']:z for z in plan['A']}
        for h,row in handles:
            actual=seen[row['path']]
            raw_assertion(row,actual)
            api.source_end_identity(h,row)
            assert not h.closed
        phase=meter.n
        commitment=sha256(json.dumps(dict(group=profile,identities=group.ids,held=[r['identity']for h,r in handles]),
            ensure_ascii=True,separators=(',',':'),sort_keys=True).encode('ascii')).hexdigest()
        sign=dict(at=tick(),pid=os.getpid(),parent=os.getppid(),held=meter.live_handles,commitment=commitment,
            headers=phase,profile=profile)
        print(json.dumps(sign,ensure_ascii=True,separators=(',',':')),flush=True)
        raw=sys.stdin.buffer.readline(4097)
        assert 1<=len(raw)<=4096 and raw.endswith(b'\n')
        live=json.loads(raw)
        assert live['commitment']==commitment and live['pid']==os.getpid()and live['parent']==os.getppid()and live['at']>=sign['at']
        assert live['data_only'] is True and tick()<msg['end']
        for i,(h,row) in enumerate(handles):
            path=Path(row['path'])
            start_call=meter.n
            observed,record=sdk.hash_and_pin(api,path,row['sha256'],require_unique_link=True)
            try:
                assert h.value!=observed.value and not h.closed
                raw_assertion(row,record)
            finally:observed.close()
            assert observed.closed
            stats.append(dict(path=row['path'],identity=row['identity'],sha256=row['sha256'],bytes=row['bytes'],
                calls=meter.n-start_call,end=meter.n,from_call=start_call))
        baseline_end=meter.n
        for h,row in handles:
            assert not h.closed
            actual=api.identity(h,Path(row['path']),require_unique_link=True)
            compare_shape(row,actual)
            api.source_end_identity(h,row)
            rechecked.append(row['identity'])
        last=meter.n
    finally:
        for h,row in reversed(handles):
            if not h.close_attempted:h.close(tail=True)
    assert not api.owned and not api.files.pending and not meter.live_handles and not meter.retained
    assert all(h.closed for h,item in handles) and len(stats)==67
    assert len(api.records)==268 and [r['state']for r in api.records].count('CLOSED')==134
    assert meter.n+group_calls<=4096 and meter.bytes+group_reads<=4194304
    record=dict(first_ns=start,finished=tick(),request=msg,confirm=live,compared=stats,initial_end=phase,full_read_end=baseline_end,
        last_check=last,held_end=rechecked,observed_ids=group.ids,grouped=op,group_profile=profile,group_calls=group_calls,
        group_reads=group_reads,group_peak=group.maximum,direct_peak=meter.peak_handles,live=meter.live_handles,states=[r['state']for r in api.records],
        direct_calls=meter.n,direct_read_bytes=meter.bytes,charges=meter.all,official_role_starts=0,formal_R56_starts=0,formal_native_starts=0)
    raw=(json.dumps(record,ensure_ascii=True,separators=(',',':'))+'\n').encode('ascii')
    assert len(raw)<245760 and sys.stdout.buffer.write(raw)==len(raw)
    sys.stdout.buffer.flush()
if __name__=='__main__':main()
