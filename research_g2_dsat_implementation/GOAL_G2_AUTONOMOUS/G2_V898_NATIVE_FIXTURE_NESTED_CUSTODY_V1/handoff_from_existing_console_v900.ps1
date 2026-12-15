param([Parameter(Mandatory=$true)][string]$ExpectedWrapperSha256)
$ErrorActionPreference='Stop'
$base='D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\G2_V898_NATIVE_FIXTURE_NESTED_CUSTODY_V1'
$intent=Join-Path $base 'handoff.intent.json'
$actual=Join-Path $base 'handoff.actual.json'
$python='C:\Program Files\Python314\python.exe'
$roleScript=Join-Path $base 'observe_fixture_handoff.py'
$handoff='D:\G2-CC02-FormalHostCode-V1\ConsoleOriginalHandoffV735.dll'
$basic=Join-Path (Split-Path -Parent $base) 'G2_V730_NATIVE_MANAGER_HANDOFF_SUPPORT_PUBLICATION_V1\PublicationInterop.dll'
$script:actors=[ordered]@{}
$script:clock=[Diagnostics.Stopwatch]::StartNew()
$script:copies=0
$global:G2V900ReadyCustody=$script:actors

function Require([bool]$Value,[string]$Issue) {
    if (-not $Value) { throw $Issue }
}

function Write-NewJson([string]$Path,$Value) {
    $bytes=[Text.UTF8Encoding]::new($false).GetBytes(($Value | ConvertTo-Json -Depth 16)+[Environment]::NewLine)
    Require ($bytes.Length -le 65536) 'V895_LOCAL_RECORD_CAP'
    $stream=[IO.FileStream]::new($Path,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::None)
    try { $stream.Write($bytes,0,$bytes.Length); $stream.Flush($true) } finally { $stream.Dispose() }
}

function Load-ExactAssembly([string]$Path,[string]$Expected) {
    $bytes=[IO.File]::ReadAllBytes($Path)
    Require ($bytes.Length -gt 0 -and $bytes.Length -le 16384) 'V895_ASSEMBLY_SIZE'
    $sha=[Security.Cryptography.SHA256]::Create()
    try { $hash=([BitConverter]::ToString($sha.ComputeHash($bytes))).Replace('-','').ToLowerInvariant() } finally { $sha.Dispose() }
    Require ($hash -ceq $Expected) 'V895_ASSEMBLY_SHA'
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
                    Require ($lane.Bytes.Length+$read -le 8192) 'V895_STREAM_CAP'
                    $lane.Bytes.Write($lane.Buffer,0,$read)
                    Require ($lane.Requests -lt 32768) 'V895_STREAM_REQUEST_CAP'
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
    Require ($procId -gt 0 -and [G2PublicationInteropV575]::GetProcessTimes($v,[ref]$birth,[ref]$ended,[ref]$kernel,[ref]$user)) 'V895_NATIVE_TIMES'
    return @{pid=$procId;created=$birth.Value.ToString();exited=$ended.Value.ToString()}
}

function Start-Role([string]$Name) {
    $proc=[Diagnostics.Process]::new()
    $psi=[Diagnostics.ProcessStartInfo]::new()
    $psi.FileName=$python
    $psi.Arguments='-I -S -B -u -X utf8 -c "'+$roleLoader+'" "'+$roleScript+'" '+'11503 764a11b361f129382627b13da8fee9bbc8265766fb7e7f31e05d69578f5065f1 4493 7b6510374fd0ebf6b6dba68f925fe1bc6d6865252a09c5c3cee376533105972a'
    $psi.UseShellExecute=$false
    $psi.CreateNoWindow=$true
    $psi.RedirectStandardInput=$true
    $psi.RedirectStandardOutput=$true
    $psi.RedirectStandardError=$true
    $psi.WorkingDirectory=$base
    $proc.StartInfo=$psi
    Require ($proc.Start()) 'V895_CREATE_PROCESS_UNKNOWN'
    $saved=[pscustomobject]@{Process=$proc;Original=$proc.SafeHandle;Birth=$null;Lanes=@();Closed=$false;Result=$null}
    $script:actors.Add($Name,$saved)
    $saved.Birth=Native-Birth $saved.Original
    Require ($saved.Birth.exited -ceq '0') 'V895_ORIGINAL_NOT_LIVE'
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
        Require (-not $actor.Lanes[0].Eof) 'V895_FRAME_EOF'
        Start-Sleep -Milliseconds 5
    }
    throw 'V895_FRAME_DEADLINE'
}

function Verify-Ready([string]$Name,$Frame) {
    $birth=$script:actors[$Name].Birth
    Require ($Frame.phase -ceq 'DIRECT_ORIGINAL_BOUND' -and $Frame.role -ceq $Name -and $Frame.parent -eq $PID -and
             $Frame.birth.pid -eq $birth.pid -and $Frame.birth.created.ToString() -ceq $birth.created -and
             $Frame.birth.exited -eq 0 -and -not $Frame.birth.in_job) 'V895_DIRECT_BIRTH'
}

function Send-Frame([string]$Name,$Value) {
    $line=$Value | ConvertTo-Json -Depth 9 -Compress
    Require ($line.Length -lt 4095) 'V895_INPUT_CAP'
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
             [G2PublicationInteropV575]::GetExitCodeProcess($h,[ref]$code)) 'V895_TERMINAL_IDENTITY'
    Require ($Actor.Lanes[0].Eof -and $Actor.Lanes[1].Eof) 'V895_TERMINAL_EOF'
    $raw=[G2PublicationInteropV575]::Take($Actor.Original)
    Require ([G2PublicationInteropV575]::CloseHandle($raw)) 'V895_ORIGINAL_CLOSE'
    $Actor.Closed=$true
    return @{birth=$born;terminal=$ended;exit_code=$code;original_close_returned=$true;
             stdout_base64=[Convert]::ToBase64String($Actor.Lanes[0].Bytes.ToArray());
             stderr_base64=[Convert]::ToBase64String($Actor.Lanes[1].Bytes.ToArray());
             stdout_eof=$true;stderr_eof=$true;stream_request_bytes=($Actor.Lanes[0].Requests+$Actor.Lanes[1].Requests)}
}

$roleLoader='import sys;from pathlib import Path;from _sha2 import sha256;p=Path(sys.argv[1]);n=int(sys.argv[2]);h=sys.argv[3];f=p.open(''rb'',buffering=0);b=f.read(n+1);f.close();assert len(b)==n and sha256(b).hexdigest()==h;sys.argv=[str(p),*sys.argv[4:],h];exec(compile(b,str(p),''exec''),{''__name__'':''__main__'',''__file__'':str(p)})'

Require ($PID -eq 32396 -and $PSVersionTable.PSEdition -ceq 'Desktop' -and [Environment]::Is64BitProcess) 'V895_ADMIN_CONSOLE'
$identity=[Security.Principal.WindowsIdentity]::GetCurrent()
try {
    $principal=[Security.Principal.WindowsPrincipal]::new($identity)
    Require ($principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator) -and
        $identity.User.Value -ceq 'S-1-5-21-3999791725-3004789629-844009965-1001') 'V895_ADMIN_TOKEN'
} finally {$identity.Dispose()}
Require (-not (Test-Path -LiteralPath $intent) -and -not (Test-Path -LiteralPath $actual) -and
    -not (Test-Path -LiteralPath (Join-Path $base 'G2_NATIVE_FORMAL_ATTEMPT_999999'))) 'V895_ALREADY_SPENT'
Load-ExactAssembly $basic 'baf0f085713010c1fc3879c7394e9eba232652139bcd1f48ed9d311ea46fb735'
$self=[Diagnostics.Process]::GetCurrentProcess()
try {
    $console=Native-Birth $self.SafeHandle
    $job=$true
    Require ($console.created -ceq '134412566115140051' -and
        [G2PublicationInteropV575]::IsProcessInJob($self.SafeHandle.DangerousGetHandle(),[IntPtr]::Zero,[ref]$job) -and
        -not $job) 'V895_CONSOLE_BIRTH_AND_JOB'
} finally {$self.Dispose()}
function Require-OriginalReceipt([string]$Path,[int]$Bytes,[string]$Expected) {
    $held=[IO.FileStream]::new($Path,[IO.FileMode]::Open,[IO.FileAccess]::Read,[IO.FileShare]::Read)
    try {
        Require ($held.Length -eq $Bytes) 'V900_V895_HISTORY_LENGTH'
        $hash=[Security.Cryptography.SHA256]::Create()
        try {$digest=([BitConverter]::ToString($hash.ComputeHash($held))).Replace('-','').ToLowerInvariant()}
        finally {$hash.Dispose()}
        Require ($digest -ceq $Expected) 'V900_V895_HISTORY_SHA'
    } finally {$held.Dispose()}
}
Require-OriginalReceipt 'D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\G2_V895_NATIVE_PRECOMMIT_REAL_FILE_CHAIN_FIXTURE_V1\handoff.intent.json' 476 'b797c1341a9b1db3e89041e5d02672dcf499b59d128eba506ba9de4d7cf821a8'
Require-OriginalReceipt 'D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\G2_V895_NATIVE_PRECOMMIT_REAL_FILE_CHAIN_FIXTURE_V1\handoff.actual.json' 1586 'db9843b58e053d233e717f4741575730acd04b606b3378ff89907c80b43e168c'
Write-NewJson $intent @{state='V900_NESTED_SCOPE_SINGLE_DIAGNOSTIC';console=$console;
    role_source_sha256='764a11b361f129382627b13da8fee9bbc8265766fb7e7f31e05d69578f5065f1';wrapper_sha=$ExpectedWrapperSha256;formal_native_starts=0;diagnostic_start_max=1}
$issue=$null
$done=$false
$outer=$null
$data=$null
$script:clock.Restart()
try {
    Start-Role 'fixture'
    $actor=$script:actors.fixture
    $actor.Process.StandardInput.Close()
    while($script:clock.ElapsedMilliseconds -lt 40000){
        Update-Streams
        if([G2PublicationInteropV575]::WaitForSingleObject($actor.Original.DangerousGetHandle(),0) -eq 0 -and
           $actor.Lanes[0].Eof -and $actor.Lanes[1].Eof){$done=$true;break}
        Start-Sleep -Milliseconds 10
    }
    Require $done 'V895_TERMINAL_ORIGINAL_OR_EOF_UNCONFIRMED'
    $outer=Seal-Actor $actor
    foreach($lane in $actor.Lanes){$lane.Stream.Dispose();$lane.Bytes.Dispose()}
    $actor.Process.Dispose()
    Require ($outer.exit_code -eq 0 -and $outer.stderr_base64 -ceq '') 'V895_DIAGNOSTIC_EXIT_OR_STDERR'
    $line=[Text.Encoding]::ASCII.GetString([Convert]::FromBase64String($outer.stdout_base64))
    $data=$line | ConvertFrom-Json
    Require ($data.state -ceq 'PASS_PHYSICAL_FIXTURE_HANDOFF_AND_FORMAL_REFUSAL' -and
         $data.formal_native_starts -eq 0 -and $data.protected_production_writes -eq 0 -and $data.credential_reads -eq 0 -and
         $data.child_original.pid -eq $outer.birth.pid -and $data.child_original.created.ToString() -ceq $outer.birth.created -and
         @($data.actual_fixture_documents).Count -eq 3 -and
         $data.fixture_scope_entry_live_handles -eq 7 -and $data.fixture_scope_exit_live_handles -eq 7 -and
         $data.fixture_scope_created_files -eq 3 -and $data.terminal_child_meter_before_report.live_handles -eq 0) 'V900_DIAGNOSTIC_ORIGINAL_RECEIPT' 
} catch {
    $issue=$_.Exception.Message
    if($issue.Length -gt 256){$issue=$issue.Substring(0,256)}
}
if($null -eq $outer -and $script:actors.Contains('fixture')){
    $a=$script:actors.fixture
    $outer=@{birth=$a.Birth;original_close_returned=$a.Closed;
         stdout_eof=($a.Lanes.Count -gt 0 -and $a.Lanes[0].Eof);
         stderr_eof=($a.Lanes.Count -gt 1 -and $a.Lanes[1].Eof);
         stdout_base64=$(if($a.Lanes.Count -gt 0){[Convert]::ToBase64String($a.Lanes[0].Bytes.ToArray())}else{''});
         stderr_base64=$(if($a.Lanes.Count -gt 1){[Convert]::ToBase64String($a.Lanes[1].Bytes.ToArray())}else{''})}
}
$state=if($null -eq $issue){'PASS_PHYSICAL_FIXTURE_HANDOFF_AND_FORMAL_REFUSAL'}else{'UNKNOWN_NO_RETRY'}
Write-NewJson $actual ([ordered]@{schema='g2-v900-nested-scope-fixture-terminal/1';state=$state;issue=$issue;
    console=$console;diagnostic_starts=$script:actors.Count;direct_original=$outer;child_receipt=$data;
    formal_native_starts=0;formal_native_remaining=1;automatic_retries=0})
$state
