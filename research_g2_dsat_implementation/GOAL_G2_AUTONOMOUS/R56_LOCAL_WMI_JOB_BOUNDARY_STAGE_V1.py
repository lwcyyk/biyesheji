"""One local standard WMI process-creation capability sample, never formal Native."""
import ast,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
D=ROOT/'R56_LOCAL_WMI_JOB_BOUNDARY_CONTROL_V1'
assert not D.exists()
probe=r'''import ctypes,json,os,time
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
deadline=time.monotonic()+20
while time.monotonic()<deadline:
    p=HERE/'parent.ack.json'
    if p.exists():
        with p.open('rb',buffering=0) as f:raw=f.read(4097)
        assert len(raw)<=4096
        ack=json.loads(raw)
        assert ack['pid']==pid and ack['created']==created
        save('child.terminal-intent.json',{**ready,'state':'ACK_BOUND_EXIT_ZERO_INTENT'})
        raise SystemExit(0)
    time.sleep(.05)
save('child.terminal-intent.json',{**ready,'state':'ACK_TIMEOUT_EXIT_ONE_INTENT'})
raise SystemExit(1)
'''
ast.parse(probe)
sha=hashlib.sha256(probe.encode()).hexdigest()
script=r'''$ErrorActionPreference='Stop'
$here=$PSScriptRoot
$probe=Join-Path $here 'probe.py'
$python='C:\Program Files\Python314\python.exe'
if((Get-Service -Name Winmgmt).Status -ne 'Running'){throw 'EXISTING_PROVIDER_NOT_RUNNING'}
if((Get-FileHash -LiteralPath $probe -Algorithm SHA256).Hash.ToLowerInvariant() -cne 'PROBE_SHA'){throw 'SOURCE_CHANGED'}
foreach($name in @('launch.slot','create.actual.json','actual.json','child.ready.json','parent.ack.json')){
    if(Test-Path -LiteralPath (Join-Path $here $name)){throw 'FRESH_SLOT_REQUIRED'}
}
function Save-NewJson($name,$value){
    $raw=[Text.UTF8Encoding]::new($false).GetBytes(($value|ConvertTo-Json -Depth 8)+"`n")
    if($raw.Length -gt 8192){throw 'EVIDENCE_BOUND'}
    $pending=Join-Path $here ($name+'.pending')
    $f=[IO.FileStream]::new($pending,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::Read)
    try{$f.Write($raw,0,$raw.Length);$f.Flush($true)}finally{$f.Dispose()}
    [IO.File]::Move($pending,(Join-Path $here $name))
}
Save-NewJson 'launch.slot' @{scope='ONE_LOCAL_WMI_CREATE';formal_native_starts=0}
$loader="import sys;from pathlib import Path;from _sha2 import sha256;p=Path(sys.argv[1]);b=p.read_bytes();assert sha256(b).hexdigest()=='PROBE_SHA';exec(compile(b,str(p),'exec'),{'__name__':'__main__','__file__':str(p)})"
$command='"'+$python+'" -I -S -B -X utf8 -c "'+$loader+'" "'+$probe+'"'
if($command.Length -gt 4096){throw 'COMMAND_BOUND'}
$startup=New-CimInstance -ClassName Win32_ProcessStartup -ClientOnly -Property @{ShowWindow=[uint16]0;CreateFlags=[uint32]134217728}
$process=$null
$result=[ordered]@{schema='r56-local-wmi-job-boundary-parent/1';state='UNKNOWN';create_calls=1;formal_native_starts=0;credential_reads=0;protected_writes=0;service_changes=0;handle_origin='OpenProcess via Process.Handle after WMI PID return';stdout='NOT_CAPTURED_WMI';stderr='NOT_CAPTURED_WMI'}
try{
    $created=Invoke-CimMethod -ClassName Win32_Process -MethodName Create -Arguments @{CommandLine=$command;CurrentDirectory=$here;ProcessStartupInformation=$startup}
    Save-NewJson 'create.actual.json' @{ReturnValue=$created.ReturnValue;ProcessId=$created.ProcessId;Command=$command}
    $result.return_value=$created.ReturnValue
    if($created.ReturnValue -ne 0){throw 'LOCAL_WMI_CREATE_REJECTED'}
    $process=[Diagnostics.Process]::GetProcessById([int]$created.ProcessId)
    $anchor=$process.Handle
    $born=$process.StartTime.ToFileTimeUtc().ToString([Globalization.CultureInfo]::InvariantCulture)
    $result.pid=$process.Id;$result.created=$born
    $deadline=[DateTime]::UtcNow.AddSeconds(12)
    $readyPath=Join-Path $here 'child.ready.json'
    while(-not(Test-Path -LiteralPath $readyPath)){
        if($process.HasExited -or [DateTime]::UtcNow -ge $deadline){throw 'CHILD_IDENTITY_MISSING'}
        Start-Sleep -Milliseconds 50
    }
    if((Get-Item -LiteralPath $readyPath).Length -gt 4096){throw 'CHILD_EVIDENCE_BOUND'}
    $ready=Get-Content -LiteralPath $readyPath -Raw|ConvertFrom-Json
    if($ready.pid -ne $process.Id -or $ready.created -cne $born -or $process.HasExited){throw 'PID_BIRTH_BINDING'}
    if($ready.image -ine $python -or $ready.token.type -ne 1){throw 'IMAGE_TOKEN_BINDING'}
    $result.child=$ready
    Save-NewJson 'parent.ack.json' @{pid=$process.Id;created=$born}
    if(-not $process.WaitForExit(10000)){throw 'CHILD_TERMINAL_UNKNOWN'}
    $result.exit=$process.ExitCode;$result.exited=$process.ExitTime.ToFileTimeUtc().ToString([Globalization.CultureInfo]::InvariantCulture)
    $result.terminal_intent=Get-Content -LiteralPath (Join-Path $here 'child.terminal-intent.json') -Raw|ConvertFrom-Json
    if($result.exit -eq 0 -and $result.terminal_intent.created -ceq $born){$result.state='PASS_SCOPED_LOCAL_CREATION_SAMPLE'}
}catch{
    $result.issue=$_.Exception.Message
}finally{
    if($null -ne $process){
        if(-not $process.HasExited){$process.WaitForExit()}
        $result.handle_closed_after_terminal=$process.HasExited
        $process.Dispose()
    }
    Save-NewJson 'actual.json' $result
}
$result|ConvertTo-Json -Depth 6 -Compress
'''.replace('PROBE_SHA',sha)
D.mkdir()
for name,data in {'probe.py':probe.encode(),'launch.ps1':script.encode('utf-8-sig')}.items():
    with (D/name).open('xb') as f:f.write(data)
plan={'state':'SOURCE_STAGED','scope':'one nonformal local standard Win32_Process.Create',
      'source_sha256':sha,'max_create_calls':1,'self_identity_bytes':4096,'parent_evidence_bytes':8192,
      'no_service_start_or_configuration':True,'formal_native_starts':0,'original_creation_handle':'NOT_EXPOSED_BY_WMI',
      'formal_qualification':'UNKNOWN','whole_R1_R8':'UNKNOWN'}
with (D/'stage_actual.json').open('x',encoding='utf-8') as f:json.dump(plan,f,indent=2);f.write('\n')
print(json.dumps({'directory':str(D),**plan}))
