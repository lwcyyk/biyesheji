$ErrorActionPreference='Stop'
$here=$PSScriptRoot
$probe=Join-Path $here 'probe.py'
$python='C:\Program Files\Python314\python.exe'
if((Get-Service -Name Winmgmt).Status -ne 'Running'){throw 'EXISTING_PROVIDER_NOT_RUNNING'}
if((Get-FileHash -LiteralPath $probe -Algorithm SHA256).Hash.ToLowerInvariant() -cne '339491b8687d86d549ac96c21c92864b4ad73a8f7c9988bc687eac4730893d03'){throw 'SOURCE_CHANGED'}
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
$loader="import sys;from pathlib import Path;from _sha2 import sha256;p=Path(sys.argv[1]);b=p.read_bytes();assert sha256(b).hexdigest()=='339491b8687d86d549ac96c21c92864b4ad73a8f7c9988bc687eac4730893d03';exec(compile(b,str(p),'exec'),{'__name__':'__main__','__file__':str(p)})"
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
