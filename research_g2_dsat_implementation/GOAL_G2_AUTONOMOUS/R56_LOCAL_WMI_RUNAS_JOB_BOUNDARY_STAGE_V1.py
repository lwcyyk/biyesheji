"""Standard WMI ordinary carrier and ShellExecuteEx original elevated handle."""
import ast,hashlib,json
from pathlib import Path
R=Path(__file__).resolve().parent
OLD=R/'R56_LOCAL_WMI_JOB_BOUNDARY_CONTROL_V2'
NEW=R/'R56_LOCAL_WMI_RUNAS_JOB_BOUNDARY_CONTROL_V1'
assert not NEW.exists()
old_actual=json.loads((OLD/'actual.json').read_bytes())
assert old_actual['state']=='PASS_SCOPED_LOCAL_CREATION_SAMPLE' and old_actual['child']['in_job'] is False
base=(OLD/'probe.py').read_text()
elevated=base.replace("'child.ready.json'","'elevated.ready.json'").replace("'parent.ack.json'","'elevated.ack.json'").replace("'child.terminal-intent.json'","'elevated.terminal-intent.json'")
assert "'child.ready.json'" not in elevated
elevated_sha=hashlib.sha256(elevated.encode()).hexdigest()
bridge=r'''
def elevation_control():
    import hashlib,subprocess,winreg
    source=HERE/'elevated.py';raw=source.read_bytes()
    assert hashlib.sha256(raw).hexdigest()=='ELEVATED_SHA'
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
    loader="import sys;from pathlib import Path;from _sha2 import sha256;p=Path(sys.argv[1]);b=p.read_bytes();assert sha256(b).hexdigest()=='ELEVATED_SHA';exec(compile(b,str(p),'exec'),{'__name__':'__main__','__file__':str(p)})"
    args=subprocess.list2cmdline(['-I','-S','-B','-X','utf8','-c',loader,str(source)])
    info=ShellInfo();info.cbSize=ctypes.sizeof(info);info.fMask=0x540;info.lpVerb='runas'
    info.lpFile=image.value;info.lpParameters=args;info.lpDirectory=str(HERE);info.nShow=0
    save('elevation.launch-intent.json',{'calls':1,'source_sha256':'ELEVATED_SHA','verb':'runas','formal_native_starts':0})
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
'''.replace('ELEVATED_SHA',elevated_sha)
ordinary=base.replace('deadline=time.monotonic()+20',bridge+'\ndeadline=time.monotonic()+20',1)
ordinary=ordinary.replace("        save('child.terminal-intent.json'", "        elevation_control()\n        save('child.terminal-intent.json'",1)
for text in (ordinary,elevated):ast.parse(text)
old_probe_sha=hashlib.sha256(base.encode()).hexdigest()
source_sha=hashlib.sha256(ordinary.encode()).hexdigest()
launch=(OLD/'launch.ps1').read_text(encoding='utf-8-sig').replace(old_probe_sha,source_sha)
NEW.mkdir()
items=[]
for name,raw in {'probe.py':ordinary.encode(),'elevated.py':elevated.encode(),'launch.ps1':launch.encode('utf-8-sig')}.items():
    with (NEW/name).open('xb') as f:f.write(raw)
    items.append({'path':str(NEW/name),'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()})
plan={'state':'STAGED_NEW_CAPABILITY_SAMPLE','items':items,'WMI_create_max':1,'ShellExecuteExW_max':1,
      'source_sha256':source_sha,'elevated_sha256':elevated_sha,'service_policy_changes':0,
      'protected_writes':0,'credentials_read':0,'formal_native_starts':0,'formal_qualification':'UNKNOWN',
      'whole_R1_R8':'UNKNOWN','outer_standard_handle':'OpenProcess after WMI return',
      'inner_elevated_handle':'original handle returned by ShellExecuteExW'}
with (NEW/'stage_actual.json').open('x') as f:json.dump(plan,f,indent=2);f.write('\n')
print(json.dumps(plan))
