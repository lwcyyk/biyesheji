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
save('elevated.ready.json',ready)
deadline=time.monotonic()+20
while time.monotonic()<deadline:
    p=HERE/'elevated.ack.json'
    if p.exists():
        with p.open('rb',buffering=0) as f:raw=f.read(4097)
        assert len(raw)<=4096
        ack=json.loads(raw)
        assert ack['pid']==pid and ack['created']==created
        save('elevated.terminal-intent.json',{**ready,'state':'ACK_BOUND_EXIT_ZERO_INTENT'})
        raise SystemExit(0)
    time.sleep(.05)
save('elevated.terminal-intent.json',{**ready,'state':'ACK_TIMEOUT_EXIT_ONE_INTENT'})
raise SystemExit(1)
