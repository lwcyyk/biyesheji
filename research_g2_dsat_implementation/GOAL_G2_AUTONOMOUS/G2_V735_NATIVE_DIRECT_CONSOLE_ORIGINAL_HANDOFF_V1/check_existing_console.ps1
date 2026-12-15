param([Parameter(Mandatory=$true)][string]$HandoffSha256)
$ErrorActionPreference='Stop'
$base=$PSScriptRoot
$intent=Join-Path $base 'fixture.intent.json'
$actual=Join-Path $base 'console_handoff.actual.json'
$python='C:\Program Files\Python314\python.exe'
$roleScript=Join-Path $base 'check_console_roles.py'
$handoff=Join-Path $base 'ConsoleOriginalHandoff.dll'
$basic=Join-Path (Split-Path -Parent $base) 'G2_V730_NATIVE_MANAGER_HANDOFF_SUPPORT_PUBLICATION_V1\PublicationInterop.dll'
$script:actors=[ordered]@{}
$script:clock=[Diagnostics.Stopwatch]::StartNew()
$script:copies=0
$script:negative=$false

function Require([bool]$Value,[string]$Issue) {
    if (-not $Value) { throw $Issue }
}

function Write-NewJson([string]$Path,$Value) {
    $bytes=[Text.UTF8Encoding]::new($false).GetBytes(($Value | ConvertTo-Json -Depth 16)+[Environment]::NewLine)
    $stream=[IO.FileStream]::new($Path,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::None)
    try { $stream.Write($bytes,0,$bytes.Length); $stream.Flush($true) } finally { $stream.Dispose() }
}

function Load-ExactAssembly([string]$Path,[string]$Expected) {
    $bytes=[IO.File]::ReadAllBytes($Path)
    Require ($bytes.Length -gt 0 -and $bytes.Length -le 16384) 'FIXTURE_ASSEMBLY_SIZE'
    $sha=[Security.Cryptography.SHA256]::Create()
    try { $hash=([BitConverter]::ToString($sha.ComputeHash($bytes))).Replace('-','').ToLowerInvariant() } finally { $sha.Dispose() }
    Require ($hash -ceq $Expected) 'FIXTURE_ASSEMBLY_SHA'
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
                    Require ($lane.Bytes.Length+$read -le 8192) 'FIXTURE_STREAM_CAP'
                    $lane.Bytes.Write($lane.Buffer,0,$read)
                    Require ($lane.Requests -lt 32768) 'FIXTURE_STREAM_REQUEST_CAP'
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
    Require ($procId -gt 0 -and [G2PublicationInteropV575]::GetProcessTimes($v,[ref]$birth,[ref]$ended,[ref]$kernel,[ref]$user)) 'FIXTURE_NATIVE_TIMES'
    return @{pid=$procId;created=$birth.Value.ToString();exited=$ended.Value.ToString()}
}

function Start-Role([string]$Name) {
    $proc=[Diagnostics.Process]::new()
    $psi=[Diagnostics.ProcessStartInfo]::new()
    $psi.FileName=$python
    $psi.Arguments='-I -S -B -u -X utf8 "'+$roleScript+'" '+$Name+' '+$PID
    $psi.UseShellExecute=$false
    $psi.CreateNoWindow=$true
    $psi.RedirectStandardInput=$true
    $psi.RedirectStandardOutput=$true
    $psi.RedirectStandardError=$true
    $psi.WorkingDirectory=$base
    $proc.StartInfo=$psi
    Require ($proc.Start()) 'FIXTURE_CREATE_PROCESS_UNKNOWN'
    $saved=[pscustomobject]@{Process=$proc;Original=$proc.SafeHandle;Birth=$null;Lanes=@();Closed=$false;Result=$null}
    $script:actors.Add($Name,$saved)
    $saved.Birth=Native-Birth $saved.Original
    Require ($saved.Birth.exited -ceq '0') 'FIXTURE_ORIGINAL_NOT_LIVE'
    $saved.Lanes=@((Add-Lane $proc.StandardOutput.BaseStream),(Add-Lane $proc.StandardError.BaseStream))
}

function Wait-Frame([string]$Name,[int]$Index) {
    $actor=$script:actors[$Name]
    while ($script:clock.ElapsedMilliseconds -lt 12000) {
        Update-Streams
        $stdout=[Text.Encoding]::ASCII.GetString($actor.Lanes[0].Bytes.ToArray())
        $lines=$stdout.Split([char]10)
        if ($lines.Length -gt $Index+1) {
            return ($lines[$Index].TrimEnd([char]13) | ConvertFrom-Json)
        }
        Require (-not $actor.Lanes[0].Eof) 'FIXTURE_FRAME_EOF'
        Start-Sleep -Milliseconds 5
    }
    throw 'FIXTURE_FRAME_DEADLINE'
}

function Verify-Ready([string]$Name,$Frame) {
    $birth=$script:actors[$Name].Birth
    Require ($Frame.phase -ceq 'READY' -and $Frame.role -ceq $Name -and $Frame.parent -eq $PID -and
             $Frame.birth.pid -eq $birth.pid -and $Frame.birth.created -ceq $birth.created -and
             $Frame.birth.exited -ceq '0') 'FIXTURE_DIRECT_BIRTH'
}

function Send-Frame([string]$Name,$Value) {
    $line=$Value | ConvertTo-Json -Depth 9 -Compress
    Require ($line.Length -lt 4095) 'FIXTURE_INPUT_CAP'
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
             [G2PublicationInteropV575]::GetExitCodeProcess($h,[ref]$code)) 'FIXTURE_TERMINAL_IDENTITY'
    Require ($Actor.Lanes[0].Eof -and $Actor.Lanes[1].Eof) 'FIXTURE_TERMINAL_EOF'
    $raw=[G2PublicationInteropV575]::Take($Actor.Original)
    Require ([G2PublicationInteropV575]::CloseHandle($raw)) 'FIXTURE_ORIGINAL_CLOSE'
    $Actor.Closed=$true
    return @{birth=$born;terminal=$ended;exit_code=$code;original_close_returned=$true;
             stdout_base64=[Convert]::ToBase64String($Actor.Lanes[0].Bytes.ToArray());
             stderr_base64=[Convert]::ToBase64String($Actor.Lanes[1].Bytes.ToArray());
             stdout_eof=$true;stderr_eof=$true;stream_request_bytes=($Actor.Lanes[0].Requests+$Actor.Lanes[1].Requests)}
}

Require ($PSVersionTable.PSEdition -ceq 'Desktop' -and [Environment]::Is64BitProcess) 'FIXTURE_DESKTOP_REQUIRED'
$identity=[Security.Principal.WindowsIdentity]::GetCurrent()
try {
    $principal=[Security.Principal.WindowsPrincipal]::new($identity)
    Require (-not $principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) 'FIXTURE_ORDINARY_REQUIRED'
} finally { $identity.Dispose() }
Require (-not (Test-Path -LiteralPath $intent) -and -not (Test-Path -LiteralPath $actual)) 'FIXTURE_ALREADY_SPENT'
Load-ExactAssembly $basic 'baf0f085713010c1fc3879c7394e9eba232652139bcd1f48ed9d311ea46fb735'
Load-ExactAssembly $handoff $HandoffSha256
Write-NewJson $intent @{state='ONE_ORDINARY_CONSOLE_FIXTURE';pid=$PID;formal_native_starts=0}
$self=[Diagnostics.Process]::GetCurrentProcess()
try { $console=Native-Birth $self.SafeHandle } finally { $self.Dispose() }

$firstFailure=$null
$brokerResult=$null
$custody=$null
try {
    foreach ($name in @('manager','authority','coordinator','broker')) { Start-Role $name }
    foreach ($name in $script:actors.Keys) { Verify-Ready $name (Wait-Frame $name 0) }
    $brokerResult=Wait-Frame 'broker' 1
    Require ($brokerResult.phase -ceq 'DELEGATED_PARENT_REFUSED' -and $brokerResult.original_leaf_exit -eq 2 -and
             $brokerResult.leaf.parent -eq $script:actors.broker.Birth.pid -and $brokerResult.leaf.bound_console -eq $PID) 'FIXTURE_DELEGATION_WITNESS'
    $destination=$script:actors.coordinator
    $candidate=$script:actors.manager
    try {
        $null=[G2ConsoleOriginalHandoffV735]::OfferQueryWait($candidate.Original,[uint32]$candidate.Birth.pid,
             [uint64]$candidate.Birth.created+1,$destination.Original,[uint32]$destination.Birth.pid,[uint64]$destination.Birth.created)
    } catch {
        Require ($_.Exception.Message.Contains('ORIGINAL_HANDOFF_LIVE_BIRTH')) 'FIXTURE_WRONG_BIRTH_UNEXPECTED'
        $script:negative=$true
    }
    Require $script:negative 'FIXTURE_STALE_BIRTH_ACCEPTED'
    $offers=[ordered]@{}
    foreach ($name in @('manager','authority')) {
        $subject=$script:actors[$name]
        $copy=[G2ConsoleOriginalHandoffV735]::OfferQueryWait($subject.Original,[uint32]$subject.Birth.pid,[uint64]$subject.Birth.created,
                   $destination.Original,[uint32]$destination.Birth.pid,[uint64]$destination.Birth.created)
        $script:copies++
        $offers[$name]=@{handle=$copy;pid=$subject.Birth.pid;created=$subject.Birth.created}
    }
    Send-Frame 'coordinator' $offers
    $bound=Wait-Frame 'coordinator' 1
    Require ($bound.phase -ceq 'COPIES_BOUND') 'FIXTURE_COPIES_UNBOUND'
    foreach ($name in @('manager','authority')) {
        $row=$bound.roles.$name
        $expected=$script:actors[$name].Birth
        Require ($row.birth.created -ceq $expected.created -and $row.birth.pid -eq $expected.pid -and
                 $row.query_wait_access -eq 1052672 -and -not $row.inheritable) 'FIXTURE_QUERY_ONLY_COPY'
        Send-Frame $name @{command='release'}
    }
    $custody=Wait-Frame 'coordinator' 2
    Require ($custody.phase -ceq 'ORIGINAL_TERMINALS_CONFIRMED') 'FIXTURE_WITNESS_TERMINAL'
} catch {
    $firstFailure=($_.Exception.GetType().Name+':'+$_.Exception.Message)
}
foreach ($item in $script:actors.Values) { $item.Process.StandardInput.Close() }
while ($script:clock.ElapsedMilliseconds -lt 18000) {
    try { Update-Streams } catch { if ($null -eq $firstFailure) {$firstFailure=$_.Exception.Message}; break }
    $pending=$false
    foreach ($item in $script:actors.Values) {
        if ([G2PublicationInteropV575]::WaitForSingleObject($item.Original.DangerousGetHandle(),0) -ne 0 -or
            -not $item.Lanes[0].Eof -or -not $item.Lanes[1].Eof) { $pending=$true }
    }
    if (-not $pending) { break }
    Start-Sleep -Milliseconds 5
}
$results=[ordered]@{}
foreach ($entry in $script:actors.GetEnumerator()) {
    $item=$entry.Value
    try {
        $results[$entry.Key]=Seal-Actor $item
        if ($null -eq $firstFailure) {
            Require ($results[$entry.Key].exit_code -eq 0 -and $results[$entry.Key].stderr_base64 -ceq '') 'FIXTURE_EXIT_OR_STDERR'
        }
        foreach ($lane in $item.Lanes) { $lane.Stream.Dispose(); $lane.Bytes.Dispose() }
        $item.Process.Dispose()
    } catch {
        if ($null -eq $firstFailure) { $firstFailure=$_.Exception.Message }
        if (-not $results.Contains($entry.Key)) {
            $results[$entry.Key]=@{birth=$item.Birth; issue=$_.Exception.Message;original_close_returned=$item.Closed;
                stdout_base64=[Convert]::ToBase64String($item.Lanes[0].Bytes.ToArray());
                stderr_base64=[Convert]::ToBase64String($item.Lanes[1].Bytes.ToArray());
                stdout_eof=$item.Lanes[0].Eof;stderr_eof=$item.Lanes[1].Eof}
        }
    }
}
if ($null -eq $firstFailure) {
    foreach ($name in @('manager','authority')) {
        $outer=$results[$name].terminal
        $peer=$custody.roles.$name
        if ($peer.terminal.pid -ne $outer.pid -or $peer.terminal.created -cne $outer.created -or
            $peer.terminal.exited -cne $outer.exited -or $peer.exit_code -ne 0 -or -not $custody.copies_closed.$name) {
            $firstFailure='FIXTURE_TERMINAL_JOIN'
        }
    }
}
$passed=$null -eq $firstFailure
$state=if($passed){'PASS_ORDINARY_DIRECT_CONSOLE_ORIGINAL_CUSTODY_ONLY'}else{'UNKNOWN_NO_RETRY'}
$record=[ordered]@{schema='g2-v735-direct-console-original-handoff/1';state=$state;issue=$firstFailure;
    console=$console;direct_processes=$results;delegated_control=$brokerResult;check_only_copies=$script:copies;
    stale_original_refused=$script:negative;independent_custody=$custody;
    fixture_direct_starts=$script:actors.Count;formal_native_starts=0;formal_native_remaining=1;
    protected_writes=0;automatic_retries=0}
Write-NewJson $actual $record
@{state=$state;issue=$firstFailure} | ConvertTo-Json -Compress
if (-not $passed) { exit 2 }
