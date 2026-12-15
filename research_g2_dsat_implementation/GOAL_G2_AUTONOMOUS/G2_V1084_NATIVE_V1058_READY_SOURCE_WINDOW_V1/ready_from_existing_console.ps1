param([Parameter(Mandatory=$true)][string]$ExpectedWrapperSha256)
$ErrorActionPreference='Stop'
$base='D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\G2_V1084_NATIVE_V1058_READY_SOURCE_WINDOW_V1'
$intent=Join-Path $base 'ready.intent.json'
$actual=Join-Path $base 'ready.actual.json'
$python='C:\Program Files\Python314\python.exe'
$roleScript=Join-Path $base 'ready_roles.py'
$handoff='D:\G2-CC02-FormalHostCode-V1\ConsoleOriginalHandoffV735.dll'
$basic=Join-Path (Split-Path -Parent $base) 'G2_V730_NATIVE_MANAGER_HANDOFF_SUPPORT_PUBLICATION_V1\PublicationInterop.dll'
$script:actors=[ordered]@{}
$script:clock=[Diagnostics.Stopwatch]::StartNew()
$script:copies=0
$global:G2V1084ReadyCustody=$script:actors

function Require([bool]$Value,[string]$Issue) {
    if (-not $Value) { throw $Issue }
}

function Write-NewJson([string]$Path,$Value) {
    $bytes=[Text.UTF8Encoding]::new($false).GetBytes(($Value | ConvertTo-Json -Depth 16)+[Environment]::NewLine)
    Require ($bytes.Length -le 131072) 'V1084_LOCAL_RECORD_CAP'
    $stream=[IO.FileStream]::new($Path,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::None)
    try { $stream.Write($bytes,0,$bytes.Length); $stream.Flush($true) } finally { $stream.Dispose() }
}

function Load-ExactAssembly([string]$Path,[string]$Expected) {
    $bytes=[IO.File]::ReadAllBytes($Path)
    Require ($bytes.Length -gt 0 -and $bytes.Length -le 16384) 'V1084_ASSEMBLY_SIZE'
    $sha=[Security.Cryptography.SHA256]::Create()
    try { $hash=([BitConverter]::ToString($sha.ComputeHash($bytes))).Replace('-','').ToLowerInvariant() } finally { $sha.Dispose() }
    Require ($hash -ceq $Expected) 'V1084_ASSEMBLY_SHA'
    [void][Reflection.Assembly]::Load($bytes)
}

function Add-Lane($Stream) {
    $lane=[pscustomobject]@{Stream=$Stream;Buffer=[byte[]]::new(4096);Bytes=[IO.MemoryStream]::new();Task=$null;Eof=$false;Requests=0}
    $lane.Task=$lane.Stream.ReadAsync($lane.Buffer,0,$lane.Buffer.Length)
    $lane.Requests=$lane.Buffer.Length
    return $lane
}

function Update-Streams {
    foreach ($item in $script:actors.Values) {
        foreach ($lane in $item.Lanes) {
            if (-not $lane.Eof -and $lane.Task.IsCompleted) {
                $read=$lane.Task.GetAwaiter().GetResult()
                if ($read -eq 0) {
                    $lane.Eof=$true
                } else {
                    Require ($lane.Bytes.Length+$read -le 8192) 'V1084_STREAM_CAP'
                    $lane.Bytes.Write($lane.Buffer,0,$read)
                    Require ($lane.Requests -lt 32768) 'V1084_STREAM_REQUEST_CAP'
                    $lane.Task=$lane.Stream.ReadAsync($lane.Buffer,0,$lane.Buffer.Length)
                    $lane.Requests+=$lane.Buffer.Length
                }
            }
        }
    }
}

function Native-Birth($SafeHandle) {
    $v=$SafeHandle.DangerousGetHandle()
    $procId=[G2PublicationInteropV575]::GetProcessId($v)
    $birth=[G2PublicationInteropV575+FileTime]::new()
    $ended=$birth
    $kernel=$birth
    $user=$birth
    Require ($procId -gt 0 -and [G2PublicationInteropV575]::GetProcessTimes($v,[ref]$birth,[ref]$ended,[ref]$kernel,[ref]$user)) 'V1084_NATIVE_TIMES'
    return @{pid=$procId;created=$birth.Value.ToString();exited=$ended.Value.ToString()}
}

function Start-Role([string]$Name) {
    $proc=[Diagnostics.Process]::new()
    $psi=[Diagnostics.ProcessStartInfo]::new()
    $psi.FileName=$python
    $psi.Arguments='-I -S -B -u -X utf8 -c "'+$roleLoader+'" "'+$roleScript+'" '+'13550 adc948bd7af137b87b00d54fa2322c89772bc0c83fe11a3ecf883eda5cbfdf70 '+$Name+' 10924 7626d418548a6c20bdd8247e6ba9caf7657a1654314beb16a28a452bee0c113d'
    $psi.UseShellExecute=$false
    $psi.CreateNoWindow=$true
    $psi.RedirectStandardInput=$true
    $psi.RedirectStandardOutput=$true
    $psi.RedirectStandardError=$true
    $psi.WorkingDirectory=$base
    $proc.StartInfo=$psi
    Require ($proc.Start()) 'V1084_CREATE_PROCESS_UNKNOWN'
    $saved=[pscustomobject]@{Process=$proc;Original=$proc.SafeHandle;Birth=$null;Lanes=@();Closed=$false;Result=$null}
    $script:actors.Add($Name,$saved)
    $saved.Birth=Native-Birth $saved.Original
    Require ($saved.Birth.exited -ceq '0') 'V1084_ORIGINAL_NOT_LIVE'
    $saved.Lanes=@((Add-Lane $proc.StandardOutput.BaseStream),(Add-Lane $proc.StandardError.BaseStream))
}

function Wait-Frame([string]$Name,[int]$Index) {
    $actor=$script:actors[$Name]
    while ($script:clock.ElapsedMilliseconds -lt 36000) {
        Update-Streams
        $stdout=[Text.Encoding]::ASCII.GetString($actor.Lanes[0].Bytes.ToArray())
        $lines=$stdout.Split([char]10)
        if ($lines.Length -gt $Index+1) {
            return ($lines[$Index].TrimEnd([char]13) | ConvertFrom-Json)
        }
        Require (-not $actor.Lanes[0].Eof) 'V1084_FRAME_EOF'
        Start-Sleep -Milliseconds 5
    }
    throw 'V1084_FRAME_DEADLINE'
}

function Verify-Ready([string]$Name,$Frame) {
    $birth=$script:actors[$Name].Birth
    Require ($Frame.phase -ceq 'DIRECT_ORIGINAL_BOUND' -and $Frame.role -ceq $Name -and $Frame.parent -eq $PID -and
             $Frame.birth.pid -eq $birth.pid -and $Frame.birth.created.ToString() -ceq $birth.created -and
             $Frame.birth.exited -eq 0 -and -not $Frame.birth.in_job) 'V1084_DIRECT_BIRTH'
}

function Send-Frame([string]$Name,$Value) {
    $line=$Value | ConvertTo-Json -Depth 9 -Compress
    Require ($line.Length -lt 4095) 'V1084_INPUT_CAP'
    $script:actors[$Name].Process.StandardInput.WriteLine($line)
    $script:actors[$Name].Process.StandardInput.Flush()
}

function Seal-Actor($Actor) {
    $born=$Actor.Birth
    $h=$Actor.Original.DangerousGetHandle()
    $ended=Native-Birth $Actor.Original
    $code=[uint32]0
    Require ($born.pid -eq $ended.pid -and $born.created -ceq $ended.created -and $ended.exited -cne '0' -and
             [G2PublicationInteropV575]::WaitForSingleObject($h,0) -eq 0 -and
             [G2PublicationInteropV575]::GetExitCodeProcess($h,[ref]$code)) 'V1084_TERMINAL_IDENTITY'
    Require ($Actor.Lanes[0].Eof -and $Actor.Lanes[1].Eof) 'V1084_TERMINAL_EOF'
    $raw=[G2PublicationInteropV575]::Take($Actor.Original)
    Require ([G2PublicationInteropV575]::CloseHandle($raw)) 'V1084_ORIGINAL_CLOSE'
    $Actor.Closed=$true
    return @{birth=$born;terminal=$ended;exit_code=$code;original_close_returned=$true;
             stdout_base64=[Convert]::ToBase64String($Actor.Lanes[0].Bytes.ToArray());
             stderr_base64=[Convert]::ToBase64String($Actor.Lanes[1].Bytes.ToArray());
             stdout_eof=$true;stderr_eof=$true;stream_request_bytes=($Actor.Lanes[0].Requests+$Actor.Lanes[1].Requests)}
}

$roleLoader='import sys;from pathlib import Path;from _sha2 import sha256;p=Path(sys.argv[1]);n=int(sys.argv[2]);h=sys.argv[3];f=p.open(''rb'',buffering=0);b=f.read(n+1);f.close();assert len(b)==n and sha256(b).hexdigest()==h;sys.argv=[str(p),*sys.argv[4:],h];exec(compile(b,str(p),''exec''),{''__name__'':''__main__'',''__file__'':str(p)})'

Require ($PID -eq 14520 -and $PSVersionTable.PSEdition -ceq 'Desktop' -and [Environment]::Is64BitProcess) 'V1084_ADMIN_CONSOLE'
$identity=[Security.Principal.WindowsIdentity]::GetCurrent()
try {
    $principal=[Security.Principal.WindowsPrincipal]::new($identity)
    Require ($principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator) -and
        $identity.User.Value -ceq 'S-1-5-21-3999791725-3004789629-844009965-1001') 'V1084_ADMIN_TOKEN'
} finally {$identity.Dispose()}
Require (-not (Test-Path -LiteralPath $intent) -and -not (Test-Path -LiteralPath $actual)) 'V1084_ALREADY_SPENT'
Load-ExactAssembly $basic 'baf0f085713010c1fc3879c7394e9eba232652139bcd1f48ed9d311ea46fb735'
Load-ExactAssembly $handoff '4d3087d6e7c6d532c8b00ac7decefc01bda29d82dce6135f45278a80c9b77108'
$self=[Diagnostics.Process]::GetCurrentProcess()
try {
    $console=Native-Birth $self.SafeHandle
    $job=$true
    Require ($console.created -ceq '134413599898703617' -and
        [G2PublicationInteropV575]::IsProcessInJob($self.SafeHandle.DangerousGetHandle(),[IntPtr]::Zero,[ref]$job) -and
        -not $job) 'V1084_CONSOLE_BIRTH_AND_JOB'
} finally {$self.Dispose()}
Write-NewJson $intent @{state='V1084_SINGLE_DIAGNOSTIC_INTENT';console=$console;role_source='adc948bd7af137b87b00d54fa2322c89772bc0c83fe11a3ecf883eda5cbfdf70';input_sha='7626d418548a6c20bdd8247e6ba9caf7657a1654314beb16a28a452bee0c113d';
    wrapper_sha=$ExpectedWrapperSha256;max_direct_starts=3;formal_native_starts=0}

function Offer-Original([string]$Name,[string]$Destination) {
    $subject=$script:actors[$Name]
    $recipient=$script:actors[$Destination]
    $copy=[G2ConsoleOriginalHandoffV735]::OfferQueryWait($subject.Original,[uint32]$subject.Birth.pid,
        [uint64]$subject.Birth.created,$recipient.Original,[uint32]$recipient.Birth.pid,[uint64]$recipient.Birth.created)
    $script:copies++
    return @{handle=$copy;pid=$subject.Birth.pid;created=$subject.Birth.created}
}

$issue=$null
$ready=$null
$collector=$null
$managerStart=$null
$managerEnd=$null
$startIntents=0
$script:clock.Restart()
try {
    foreach($name in @('manager','authority','coordinator')) {
        $startIntents++
        Start-Role $name
        $frame=Wait-Frame $name 0
        Verify-Ready $name $frame
        if($name -ceq 'manager'){
            Require (@($frame.source_originals.PSObject.Properties).Count -eq 7) 'V1084_CURRENT_SOURCE_SET'
            $managerStart=$frame.source_originals
        }
    }
    $prefix='\\.\pipe\g2-native-authority-v670-'
    $endpoints=@{control=$prefix+([Guid]::NewGuid().ToString('N'));observer=$prefix+([Guid]::NewGuid().ToString('N'));
                 witness='\\.\pipe\g2-native-commit-v684-'+([Guid]::NewGuid().ToString('N'))}
    $startup=$prefix+([Guid]::NewGuid().ToString('N'))
    $c=@{manager=(Offer-Original 'manager' 'coordinator');authority=(Offer-Original 'authority' 'coordinator');
         endpoints=$endpoints;startup=$startup}
    Send-Frame 'coordinator' $c
    Require ((Wait-Frame 'coordinator' 1).phase -ceq 'STARTUP_LISTENING') 'V1084_LISTENER_READY'
    $a=@{manager=(Offer-Original 'manager' 'authority');coordinator=(Offer-Original 'coordinator' 'authority');
         endpoints=$endpoints;startup=$startup}
    Send-Frame 'authority' $a
    $sent=Wait-Frame 'authority' 1
    $ready=Wait-Frame 'coordinator' 2
    Require ($sent.phase -ceq 'AUTHORITY_READY_SENT' -and $ready.phase -ceq 'ACTUAL_READY_UNAPPROVED_PLAN_REFUSED' -and
             $ready.refusal.issue -ceq 'LATE_PLAN_EXISTING_DISPATCH_SCOPE' -and -not $ready.refusal.activation_issued) 'V1084_REAL_READY_REFUSAL'
    Send-Frame 'manager' @{command='release'}
    Send-Frame 'authority' @{command='release'}
    $managerEnd=Wait-Frame 'manager' 1
    Require ($managerEnd.phase -ceq 'ROLE_CLOSED' -and $managerEnd.final_meter.live_handles -eq 0) 'V1084_MANAGER_CLOSED'
    Require ((ConvertTo-Json -InputObject $managerStart -Compress) -ceq (ConvertTo-Json -InputObject $managerEnd.terminal_sources -Compress)) 'V1084_MANAGER_SOURCE_END_JOIN'
    $collector=Wait-Frame 'coordinator' 3
    Require ($collector.phase -ceq 'ROLE_CLOSED' -and $collector.final_meter.live_handles -eq 0) 'V1084_COLLECTOR_CLOSED'
} catch {
    $issue=$_.Exception.Message
}
foreach($actor in $script:actors.Values) {
    try {$actor.Process.StandardInput.Close()} catch {if($null -eq $issue){$issue=$_.Exception.Message}}
}
while($script:clock.ElapsedMilliseconds -lt 49000) {
    try {Update-Streams} catch {if($null -eq $issue){$issue=$_.Exception.Message}; break}
    $pending=$false
    foreach($actor in $script:actors.Values) {
        if([G2PublicationInteropV575]::WaitForSingleObject($actor.Original.DangerousGetHandle(),0) -ne 0 -or
           -not $actor.Lanes[0].Eof -or -not $actor.Lanes[1].Eof){$pending=$true}
    }
    if(-not $pending){break}
    Start-Sleep -Milliseconds 5
}
$originals=[ordered]@{}
foreach($pair in $script:actors.GetEnumerator()){
    $actor=$pair.Value
    try {
        $entry=Seal-Actor $actor
        $originals[$pair.Key]=$entry
        foreach($lane in $actor.Lanes){$lane.Stream.Dispose();$lane.Bytes.Dispose()}
        $actor.Process.Dispose()
        Require ($entry.exit_code -eq 0 -and $entry.stderr_base64 -ceq '') 'V1084_DIAGNOSTIC_EXIT_OR_STDERR'
    } catch {
        if($null -eq $issue){$issue=$_.Exception.Message}
        if(-not $originals.Contains($pair.Key)){
            $originals[$pair.Key]=@{birth=$actor.Birth;original_close_returned=$actor.Closed;
                stdout_eof=($actor.Lanes.Count -gt 0 -and $actor.Lanes[0].Eof);
                stderr_eof=($actor.Lanes.Count -gt 1 -and $actor.Lanes[1].Eof);
                stdout_base64=if($actor.Lanes.Count -gt 0){[Convert]::ToBase64String($actor.Lanes[0].Bytes.ToArray())}else{''};
                stderr_base64=if($actor.Lanes.Count -gt 1){[Convert]::ToBase64String($actor.Lanes[1].Bytes.ToArray())}else{''}}
        }
    }
}
if($null -eq $issue){
    foreach($name in @('manager','authority')){
        $inner=$collector.terminals.$name
        $outer=$originals[$name].terminal
        if($inner.exit -ne 0 -or $inner.terminal.pid -ne $outer.pid -or
           $inner.terminal.created.ToString() -cne $outer.created -or $inner.terminal.exited.ToString() -cne $outer.exited){
            $issue='V1084_TERMINAL_JOIN'
        }
    }
}
if($null -ne $issue -and $issue.Length -gt 256){$issue=$issue.Substring(0,256)}
$state=if($null -eq $issue){'PASS_V1084_CURRENT_READY_WITH_SEVEN_SOURCES_AND_PLAN_REFUSAL'}else{'UNKNOWN_NO_RETRY'}
Write-NewJson $actual ([ordered]@{schema='g2-v1084-current-real-ready/1';state=$state;issue=$issue;console=$console;
    starts_intended=$startIntents;starts_observed=$script:actors.Count;query_wait_copies=$script:copies;
    actual_ready=$ready;collector=$collector;manager_start_sources=$managerStart;manager_terminal=$managerEnd;
    direct_processes=$originals;automatic_retries=0;
    formal_native_starts=0;formal_native_remaining=1;protected_writes=0;credential_reads=0})
$state
