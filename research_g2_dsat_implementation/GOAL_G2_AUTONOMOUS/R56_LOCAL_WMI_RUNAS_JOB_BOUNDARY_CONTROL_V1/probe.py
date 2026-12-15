import ctypes,json,os,time
from pathlib import Path
from ctypes import wintypes as w
HERE=Path(__file__).resolve().parent
k=ctypes.WinDLL("kernel32",use_last_error=True)
a=ctypes.WinDLL("advapi32",use_last_error=True)
k.GetCurrentProcess.restype=w.HANDLE
k.GetProcessId.argtypes=[w.HANDLE];k.GetProcessId.restype=w.DWORD
k.GetProcessTimes.argtypes=[w.HANDLE]+[ctypes.POINTER(w.FILETIME)]*4;k.GetProcessTimes.restype=w.BOOL
k.QueryFullProcessImageNameW.argtypes=[w.HANDLE,w.DWORD,w.LPWSTR,ctypes.POINTER(w.DWORD)];k.QueryFullProcessImageNameW.restype=w.BOOL
k.IsProcessInJob.argtypes=[w.HANDLE,w.HANDLE,ctypes.POINTER(w.BOOL)];k.IsProcessInJob.restype=w.BOOL
k.CloseHandle.argtypes=[w.HANDLE];k.CloseHandle.restype=w.BOOL
a.OpenProcessToken.argtypes=[w.HANDLE,w.DWORD,ctypes.POINTER(w.HANDLE)];a.OpenProcessToken.restype=w.BOOL
a.GetTokenInformation.argtypes=[w.HANDLE,ctypes.c_int,ctypes.c_void_p,w.DWORD,ctypes.POINTER(w.DWORD)];a.GetTokenInformation.restype=w.BOOL
def save(name,value):
    data=(json.dumps(value,separators=(",",":"))+"\n").encode()
    assert len(data)<=4096
    pending=HERE/(name+'.pending')
    with pending.open('xb') as f:f.write(data);f.flush();os.fsync(f.fileno())
    pending.rename(HERE/name)
h=k.GetCurrentProcess();pid=k.GetProcessId(h);times=[w.FILETIME() for _ in range(4)]
assert pid==os.getpid() and k.GetProcessTimes(h,*map(ctypes.byref,times))
created=str((times[0].dwHighDateTime<<32)|times[0].dwLowDateTime)
image=ctypes.create_unicode_buffer(512);width=w.DWORD(512)
assert k.QueryFullProcessImageNameW(h,0,image,ctypes.byref(width))
job=w.BOOL();assert k.IsProcessInJob(h,None,ctypes.byref(job))
token=w.HANDLE();assert a.OpenProcessToken(h,8,ctypes.byref(token))
fields={}
for kind,name in ((8,'type'),(20,'elevated'),(29,'appcontainer')):
    value,size=w.DWORD(),w.DWORD()
    assert a.GetTokenInformation(token,kind,ctypes.byref(value),4,ctypes.byref(size))
    fields[name]=value.value
assert k.CloseHandle(token)
ready={'schema':'r56-local-wmi-job-boundary/1','state':'SELF_IDENTITY_OBSERVED',
       'pid':pid,'created':created,'image':image.value,'in_job':bool(job.value),'token':fields,
       'formal_native_starts':0,'new_job_objects':0,'credential_reads':0,'protected_writes':0}
save('child.ready.json',ready)

def elevation_control():
    import hashlib,subprocess,winreg
    source=HERE/'elevated.py';raw=source.read_bytes()
    assert hashlib.sha256(raw).hexdigest()=='d0323cd0dc13a33f1b8dd483c62d1c4c1177dd66a528faee0d8283841ae828c1'
    with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE,r'SOFTWARE\Microsoft\Windows\CurrentVersion\Policies\System') as key:
        assert winreg.QueryValueEx(key,'EnableLUA')[0]==1 and winreg.QueryValueEx(key,'ConsentPromptBehaviorAdmin')[0]==0
    class ShellInfo(ctypes.Structure):
        _fields_=[('cbSize',w.DWORD),('fMask',w.ULONG),('hwnd',w.HWND),('lpVerb',w.LPCWSTR),
          ('lpFile',w.LPCWSTR),('lpParameters',w.LPCWSTR),('lpDirectory',w.LPCWSTR),('nShow',ctypes.c_int),
          ('hInstApp',w.HINSTANCE),('lpIDList',ctypes.c_void_p),('lpClass',w.LPCWSTR),('hkeyClass',w.HANDLE),
          ('dwHotKey',w.DWORD),('hIcon',w.HANDLE),('hProcess',w.HANDLE)]
    shell=ctypes.WinDLL('shell32',use_last_error=True)
    shell.ShellExecuteExW.argtypes=[ctypes.POINTER(ShellInfo)];shell.ShellExecuteExW.restype=w.BOOL
    k.WaitForSingleObject.argtypes=[w.HANDLE,w.DWORD];k.WaitForSingleObject.restype=w.DWORD
    k.GetExitCodeProcess.argtypes=[w.HANDLE,ctypes.POINTER(w.DWORD)];k.GetExitCodeProcess.restype=w.BOOL
    loader="import sys;from pathlib import Path;from _sha2 import sha256;p=Path(sys.argv[1]);b=p.read_bytes();assert sha256(b).hexdigest()=='d0323cd0dc13a33f1b8dd483c62d1c4c1177dd66a528faee0d8283841ae828c1';exec(compile(b,str(p),'exec'),{'__name__':'__main__','__file__':str(p)})"
    args=subprocess.list2cmdline(['-I','-S','-B','-X','utf8','-c',loader,str(source)])
    info=ShellInfo();info.cbSize=ctypes.sizeof(info);info.fMask=0x540;info.lpVerb='runas'
    info.lpFile=image.value;info.lpParameters=args;info.lpDirectory=str(HERE);info.nShow=0
    save('elevation.launch-intent.json',{'calls':1,'source_sha256':'d0323cd0dc13a33f1b8dd483c62d1c4c1177dd66a528faee0d8283841ae828c1','verb':'runas','formal_native_starts':0})
    assert shell.ShellExecuteExW(ctypes.byref(info)) and info.hProcess
    original=info.hProcess;child_pid=k.GetProcessId(original)
    start=[w.FILETIME() for _ in range(4)];assert k.GetProcessTimes(original,*map(ctypes.byref,start))
    born=str((start[0].dwHighDateTime<<32)|start[0].dwLowDateTime)
    evidence={'state':'UNKNOWN','pid':child_pid,'created':born,'original_creation_handle':str(original),
              'formal_native_starts':0,'handle_origin':'ShellExecuteExW SEE_MASK_NOCLOSEPROCESS',
              'stdout':'NOT_CAPTURED_SHELLEXECUTE','stderr':'NOT_CAPTURED_SHELLEXECUTE'}
    deadline=time.monotonic()+12;path=HERE/'elevated.ready.json'
    try:
        while not path.exists():
            assert time.monotonic()<deadline and k.WaitForSingleObject(original,0)==258
            time.sleep(.05)
        with path.open('rb',buffering=0) as f:body=f.read(4097)
        assert len(body)<=4096
        observed=json.loads(body)
        assert observed['pid']==child_pid and observed['created']==born
        assert observed['token']=={'type':1,'elevated':1,'appcontainer':0} and observed['in_job'] is False
        assert observed['image'].casefold()==image.value.casefold() and k.WaitForSingleObject(original,0)==258
        evidence['child']=observed
        save('elevated.ack.json',{'pid':child_pid,'created':born})
        assert k.WaitForSingleObject(original,10000)==0
        end=[w.FILETIME() for _ in range(4)];assert k.GetProcessTimes(original,*map(ctypes.byref,end))
        assert str((end[0].dwHighDateTime<<32)|end[0].dwLowDateTime)==born
        exited=str((end[1].dwHighDateTime<<32)|end[1].dwLowDateTime)
        code=w.DWORD();assert k.GetExitCodeProcess(original,ctypes.byref(code)) and code.value==0
        assert int(exited)>int(born)
        evidence.update(state='PASS_SCOPED_ELEVATED_OUTSIDE_JOB_ORIGINAL_HANDLE',exit=code.value,exited=exited)
    except BaseException as error:
        evidence['issue']={'type':type(error).__name__,'message':str(error)[:256]}
        save('elevation.unknown.json',evidence)
        while k.WaitForSingleObject(original,30000)!=0:pass
    assert k.CloseHandle(original)
    evidence['original_released_after_terminal']=True
    save('elevation.actual.json',evidence)
    assert evidence['state']=='PASS_SCOPED_ELEVATED_OUTSIDE_JOB_ORIGINAL_HANDLE'

deadline=time.monotonic()+20
while time.monotonic()<deadline:
    p=HERE/'parent.ack.json'
    if p.exists():
        with p.open('rb',buffering=0) as f:raw=f.read(4097)
        assert len(raw)<=4096
        ack=json.loads(raw)
        assert ack['pid']==pid and ack['created']==created
        elevation_control()
        save('child.terminal-intent.json',{**ready,'state':'ACK_BOUND_EXIT_ZERO_INTENT'})
        raise SystemExit(0)
    time.sleep(.05)
save('child.terminal-intent.json',{**ready,'state':'ACK_TIMEOUT_EXIT_ONE_INTENT'})
raise SystemExit(1)
