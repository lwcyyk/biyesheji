"""Independent fixed-data observation qualification; two cases once each, no Job creation.

This measures a paused 16MiB allocation and original-handle terminal collection.
It does not replay V3, run business code, or claim continuous memory enforcement.
"""
import ast,ctypes,hashlib,json,os,queue,subprocess,threading,time
from ctypes import wintypes as w
from pathlib import Path
R=Path(__file__).resolve().parent
D=R/'G2_MEMORY_TERMINAL_FIXTURE_V1';assert not D.exists()
PYTHON=Path(r'D:\G2-CC02-FormalHostCode-V1\G2_R56_PY312_V2\python.exe')
catalog_path=R/'R56_NAMED_RECEIPT_ISSUER_CANDIDATE_V3'/'held_rows.json'
catalog=json.loads(catalog_path.read_bytes());assert len(catalog)==109
assert hashlib.sha256(PYTHON.read_bytes()).hexdigest()=='50f885251e42eb8cd1fbf5d4fbcc01efdbe8b9f4d4379e16664d4d0f3d4a9869'
CHILD=r'''import _sha2,gc,json,os,sys
case=sys.argv[1];assert case in ('NORMAL_RELEASE','PLANNED_STOP')
code=sys.orig_argv[sys.orig_argv.index('-c')+1]
origins=sorted({str(m.__file__) for m in list(sys.modules.values()) if getattr(m,'__file__',None) and not str(m.__file__).startswith('<')})
def emit(phase,**fields):
    raw=(json.dumps({'phase':phase,'case':case,'pid':os.getpid(),**fields},separators=(',',':'))+'\n').encode()
    assert len(raw)<=16384 and os.write(1,raw)==len(raw)
emit('READY',code_sha256=_sha2.sha256(code.encode()).hexdigest(),origins=origins)
assert os.read(0,1)==b'A'
data=bytearray(16777216)
for i in range(0,len(data),4096):data[i]=65
emit('HELD',allocation_bytes=len(data),page_stride=4096)
assert os.read(0,1)==b'F'
del data;gc.collect()
emit('RELEASED')
assert os.read(0,1)==b'Q'
assert os.write(2,b'fixed-memory-control-stderr\n')==28
emit('DONE')
'''
ast.parse(CHILD)
child_sha=hashlib.sha256(CHILD.encode()).hexdigest()
k=ctypes.WinDLL('kernel32',use_last_error=True)
counter={'native_charges':0,'requested_bytes':0,'python_control_writes':0,'python_waits':0}
lock=threading.Lock()
def charge(size=0):
    with lock:
        if counter['native_charges']+1>4096 or counter['requested_bytes']+size>33554432:raise RuntimeError('FIXTURE_NATIVE_BUDGET')
        counter['native_charges']+=1;counter['requested_bytes']+=size
def bind(name,result,*args):
    f=getattr(k,name);f.restype=result;f.argtypes=list(args);return f
open_file=bind('CreateFileW',w.HANDLE,w.LPCWSTR,w.DWORD,w.DWORD,ctypes.c_void_p,w.DWORD,w.DWORD,w.HANDLE)
info=bind('GetFileInformationByHandleEx',w.BOOL,w.HANDLE,ctypes.c_int,ctypes.c_void_p,w.DWORD)
native_read=bind('ReadFile',w.BOOL,w.HANDLE,ctypes.c_void_p,w.DWORD,ctypes.POINTER(w.DWORD),ctypes.c_void_p)
native_close=bind('CloseHandle',w.BOOL,w.HANDLE)
get_times=bind('GetProcessTimes',w.BOOL,w.HANDLE,*([ctypes.POINTER(w.FILETIME)]*4))
get_pid=bind('GetProcessId',w.DWORD,w.HANDLE)
get_image=bind('QueryFullProcessImageNameW',w.BOOL,w.HANDLE,w.DWORD,w.LPWSTR,ctypes.POINTER(w.DWORD))
is_job=bind('IsProcessInJob',w.BOOL,w.HANDLE,w.HANDLE,ctypes.POINTER(w.BOOL))
terminate=bind('TerminateProcess',w.BOOL,w.HANDLE,w.UINT)
wait=bind('WaitForSingleObject',w.DWORD,w.HANDLE,w.DWORD)
get_exit=bind('GetExitCodeProcess',w.BOOL,w.HANDLE,ctypes.POINTER(w.DWORD))
class Memory(ctypes.Structure):
    _fields_=[('cb',w.DWORD),('faults',w.DWORD)]+[(n,ctypes.c_size_t) for n in ('peak_working','working','peak_paged_pool','paged_pool','peak_nonpaged_pool','nonpaged_pool','pagefile','peak_pagefile','private')]
assert ctypes.sizeof(Memory)==80
memory_query=bind('K32GetProcessMemoryInfo',w.BOOL,w.HANDLE,ctypes.POINTER(Memory),w.DWORD)
D.mkdir()
def save(name,data):
    if type(data) is not bytes:data=(json.dumps(data,ensure_ascii=True,indent=2)+'\n').encode()
    if len(data)>131072:raise RuntimeError('FIXTURE_RECORD_BOUND')
    with (D/name).open('xb') as f:f.write(data);f.flush();os.fsync(f.fileno())
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def retain(reason,result):
    if not(D/'unknown.retained.json').exists():save('unknown.retained.json',{'reason':reason,'result':result,'counter':counter})
    print('UNKNOWN_FIXTURE_RETAINED_NO_RETRY:'+reason,flush=True)
    while True:time.sleep(30)
def close_known(handle):
    charge()
    if not native_close(handle):retain('NATIVE_CLOSE_UNKNOWN',{'handle':str(handle)})
def file_meta(handle):
    values=[]
    for kind,size in ((18,24),(1,24),(9,8)):
        b=ctypes.create_string_buffer(size);charge(size)
        if not info(handle,kind,b,size):raise RuntimeError('SOURCE_METADATA')
        values.append(b.raw)
    ident,standard,tag=values
    return {'identity':f"{int.from_bytes(ident[:8],'little'):016x}"+ident[8:].hex(),'bytes':int.from_bytes(standard[8:16],'little',signed=True),
            'links':int.from_bytes(standard[16:20],'little'),'pending':bool(standard[20]),'directory':bool(standard[21]),'reparse':bool(int.from_bytes(tag[:4],'little')&0x400)}
def fingerprint(process):
    h=int(process._handle);ts=[w.FILETIME() for _ in range(4)];charge(32)
    if not get_times(h,*map(ctypes.byref,ts)):raise RuntimeError('PROCESS_TIMES')
    num=lambda v:str((v.dwHighDateTime<<32)|v.dwLowDateTime)
    charge();pid=get_pid(h);assert pid==process.pid
    image=ctypes.create_unicode_buffer(512);size=w.DWORD(512);charge(1024)
    ok=bool(get_image(h,0,image,ctypes.byref(size)));error=0 if ok else ctypes.get_last_error()
    job=w.BOOL();charge(4);assert is_job(h,None,ctypes.byref(job))
    return {'pid':pid,'original_handle':str(h),'created':num(ts[0]),'exited':num(ts[1]),
            'image':image.value if ok else None,'image_error':error,'in_job':bool(job.value)}
def memory(process,label):
    v=Memory();v.cb=80;charge(80);ctypes.set_last_error(0)
    ok=bool(memory_query(int(process._handle),ctypes.byref(v),80));error=0 if ok else ctypes.get_last_error()
    result={'label':label,'monotonic_ns':time.monotonic_ns(),'returned':ok,'error':error}
    if ok:result.update({name:int(getattr(v,name)) for name,_ in Memory._fields_ if name not in ('cb','faults')})
    return result
class Capture:
    def __init__(self,stream,name):
        import msvcrt
        self.stream=stream;self.name=name;self.handle=msvcrt.get_osfhandle(stream.fileno())
        self.raw=bytearray();self.lines=queue.Queue();self.eof=False;self.issue=None;self.calls=0
        self.thread=threading.Thread(target=self.run,daemon=True);self.thread.start()
    def run(self):
        pending=bytearray()
        try:
            while self.calls<16:
                b=ctypes.create_string_buffer(4096);n=w.DWORD();charge(4096);self.calls+=1
                ok=bool(native_read(self.handle,b,4096,ctypes.byref(n),None));error=0 if ok else ctypes.get_last_error()
                if not ok and error==109 or ok and n.value==0:self.eof=True;return
                if not ok:raise RuntimeError('STREAM_READ_'+str(error))
                self.raw.extend(b.raw[:n.value]);pending.extend(b.raw[:n.value])
                if len(self.raw)>32768:raise RuntimeError('STREAM_BYTES')
                while b'\n' in pending:
                    line,_,rest=pending.partition(b'\n');pending=bytearray(rest);self.lines.put(bytes(line))
            raise RuntimeError('STREAM_CALLS')
        except BaseException as e:self.issue={'type':type(e).__name__,'message':str(e)[:128]}
    def next(self,phase):
        line=self.lines.get(timeout=8);value=json.loads(line)
        if value.get('phase')!=phase:raise RuntimeError('PHASE_ORDER')
        return value
    def finish(self):
        self.thread.join(3)
        if self.thread.is_alive() or not self.eof or self.issue:retain('STREAM_EOF_UNKNOWN',{'name':self.name,'issue':self.issue})
        result={**save(self.name+'.raw',bytes(self.raw)),'read_calls':self.calls,'request_capacity':self.calls*4096,'eof':True}
        self.stream.close();return result

save('child.py.txt',CHILD.encode())
save('admission.json',{'scope':'independent infrastructure memory/terminal qualification; synthetic fixed bytearray; not V3 replay',
 'cases':['NORMAL_RELEASE','PLANNED_STOP'],'case_attempts_each':1,'auto_retries':0,'allocation_bytes':16777216,
 'baseline_observation_stop_bytes':134217728,'native_subset_limits':{'calls':4096,'requested_bytes':33554432},
 'record_cap_each':131072,'source_catalog':{'path':str(catalog_path),'sha256':hashlib.sha256(catalog_path.read_bytes()).hexdigest()},
 'child_sha256':child_sha,'formal_native_starts':0,'new_jobs':0,'continuous_R5_enforcement':False})
held=[];first=[];results=[];active=None
try:
    for index,row in enumerate(catalog):
        charge();h=open_file(row['path'],0x80020080,1,None,3,0x00200000,None)
        if not h or h==ctypes.c_void_p(-1).value:raise RuntimeError('SOURCE_OPEN')
        held.append(h);meta=file_meta(h)
        assert meta['identity']==row['identity'] and meta['bytes']==row['bytes'] and meta['links']>=1
        assert not meta['pending'] and not meta['directory'] and not meta['reparse']
        digest=hashlib.sha256();remaining=meta['bytes']
        while remaining:
            n=min(65536,remaining);buf=ctypes.create_string_buffer(n);got=w.DWORD();charge(n)
            assert native_read(h,buf,n,ctypes.byref(got),None) and got.value==n
            digest.update(buf.raw[:n]);remaining-=n
        b=ctypes.create_string_buffer(1);got=w.DWORD();charge(1);assert native_read(h,b,1,ctypes.byref(got),None) and got.value==0
        assert digest.hexdigest()==row['sha256'];first.append({'index':index,'path':row['path'],**meta,'sha256':digest.hexdigest()})
    allowed={row['path'].casefold() for row in catalog}
    for case in ('NORMAL_RELEASE','PLANNED_STOP'):
        save(case+'.slot',b'ONE_INDEPENDENT_CASE_NO_RETRY\n')
        start=time.monotonic_ns()
        active=subprocess.Popen([str(PYTHON),'-I','-S','-B','-u','-X','utf8','-c',CHILD,case],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
             close_fds=True,bufsize=0,creationflags=subprocess.CREATE_NO_WINDOW)
        p=active;initial=fingerprint(p);assert initial['exited']=='0' and initial['image'].casefold()==str(PYTHON).casefold() and initial['in_job']
        out=Capture(p.stdout,case+'.stdout');err=Capture(p.stderr,case+'.stderr')
        ready=out.next('READY');assert ready['pid']==p.pid and ready['code_sha256']==child_sha
        gaps=[origin for origin in ready['origins'] if origin.casefold() not in allowed]
        if gaps:raise RuntimeError('SOURCE_CENSUS_GAP:'+repr(gaps))
        baseline=memory(p,'BASELINE_READY');assert baseline['returned']
        if max(baseline['working'],baseline['private'])>134217728:raise RuntimeError('BASELINE_CAP_REFUSAL')
        assert os.write(p.stdin.fileno(),b'A')==1;counter['python_control_writes']+=1
        at_hold=out.next('HELD');assert at_hold['allocation_bytes']==16777216
        peak=memory(p,'HELD_16MiB');assert peak['returned']
        item={'case':case,'start_monotonic_ns':start,'initial':initial,'ready':ready,'baseline':baseline,'held':peak,'planned_stop_calls':0}
        if case=='NORMAL_RELEASE':
            assert os.write(p.stdin.fileno(),b'F')==1;counter['python_control_writes']+=1
            item['released_phase']=out.next('RELEASED');item['released']=memory(p,'RELEASED_ALIVE')
            assert os.write(p.stdin.fileno(),b'Q')==1;counter['python_control_writes']+=1
        else:
            charge();item['planned_stop_calls']=1
            assert terminate(int(p._handle),0xCC025502)
        counter['python_waits']+=1;p.wait(timeout=5)
        charge();assert wait(int(p._handle),0)==0
        terminal=fingerprint(p);code=w.DWORD();charge(4);assert get_exit(int(p._handle),ctypes.byref(code))
        assert terminal['created']==initial['created'] and terminal['original_handle']==initial['original_handle'] and int(terminal['exited'])>int(initial['created'])
        assert code.value==(0 if case=='NORMAL_RELEASE' else 0xCC025502)
        item.update(terminal=terminal,exit=code.value,terminal_memory=memory(p,'TERMINAL_ORIGINAL_HANDLE_RETAINED'),
                    stdout=out.finish(),stderr=err.finish(),end_monotonic_ns=time.monotonic_ns(),state='PASS_SCOPED')
        item['private_delta_held']=peak['private']-baseline['private'];item['peak_working_delta']=peak['peak_working']-baseline['peak_working']
        p.stdin.close();p._handle.Close();item['original_handle_released_after_terminal_and_EOF']=True
        active=None;results.append(item);save(case+'.actual.json',item)
    final=[]
    for index,h in enumerate(held):
        meta=file_meta(h);assert meta=={k:first[index][k] for k in ('identity','bytes','links','pending','directory','reparse')}
        final.append({'index':index,'path':catalog[index]['path'],**meta})
    save('sources.before_release.json',{'first':first,'final':final,'counter':counter,'all_case_originals_terminal':True})
    while held:close_known(held[-1]);held.pop()
    save('actual.json',{'schema':'g2-memory-terminal-fixture/1','state':'PASS_SCOPED_TWO_INDEPENDENT_CASES','cases':results,
         'source_first_final_count':109,'source_final_live':0,'counter':counter,'R5_continuous_enforcement':False,
         'R5_scope':'paused known allocation and retained-original lifetime query, not formal workload tree',
         'R8_scope':'normal and one planned stop observed; all-failure hard deadline remains unproved',
         'new_jobs':0,'formal_native_starts':0,'V3_reruns':0,'formal_native_remaining':1})
    print(json.dumps({'state':'PASS_SCOPED_TWO_INDEPENDENT_CASES','case_exits':[x['exit'] for x in results],
                     'terminal_memory_returns':[x['terminal_memory']['returned'] for x in results],'source_final_live':0}),flush=True)
except BaseException as e:
    failure={'state':'UNKNOWN_NO_RETRY','type':type(e).__name__,'message':str(e)[:512],'counter':counter,'finished_cases':results}
    if active is not None:failure['active_original']={'pid':active.pid,'handle':str(int(active._handle)),'poll':active.poll()}
    save('failure.json',failure)
    retain('FIXTURE_STOPPED_UNKNOWN',failure)
