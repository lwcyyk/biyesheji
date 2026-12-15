param([Parameter(Mandatory=$true)][string]$ExpectedWrapperSha256)
$ErrorActionPreference='Stop'
Set-StrictMode -Version 3
$g2Root='D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS'
$g2Home=Join-Path $g2Root 'G2_V1093_NATIVE_Y_SCOPED_R5_EXISTING_CONSOLE_V1'
$g2Probe=Join-Path $g2Home 'observe_same_Y_scope_v2.exe'
$g2Entry='D:\G2-CC02-FormalHostCode-V1\g2_native_entry_authority_v971.exe'
$g2Intent=Join-Path $g2Home 'scope.intent.json'
$g2Actual=Join-Path $g2Home 'scope.actual.json'
if ($PID -ne 14520 -or $PSVersionTable.PSEdition -cne 'Desktop' -or -not [Environment]::Is64BitProcess) {throw 'V1093_EXISTING_CONSOLE'}
$g2Identity=[Security.Principal.WindowsIdentity]::GetCurrent()
try {
    $g2Principal=[Security.Principal.WindowsPrincipal]::new($g2Identity)
    if (-not $g2Principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {throw 'V1093_ADMIN_REQUIRED'}
} finally {$g2Identity.Dispose()}
foreach($g2Path in @($g2Intent,$g2Actual,(Join-Path $g2Home 'probe.stdout.raw'),(Join-Path $g2Home 'probe.stderr.raw'))) {
    if(Test-Path -LiteralPath $g2Path){throw 'V1093_ALREADY_ATTEMPTED'}
}

function Get-ExactSha($Item) {
    $Hasher=[Security.Cryptography.SHA256]::Create()
    try {([BitConverter]::ToString($Hasher.ComputeHash($Item))).Replace('-','').ToLowerInvariant()}
    finally {$Hasher.Dispose()}
}
function Write-NewBytes([string]$Path,[byte[]]$Body) {
    if($Body.Length -gt 32768){throw 'V1093_RECORD_CAP'}
    $stream=[IO.FileStream]::new($Path,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::Read)
    try {$stream.Write($Body,0,$Body.Length);$stream.Flush($true)}
    finally {$stream.Dispose()}
    @{path=$Path;bytes=$Body.Length;sha256=(Get-ExactSha $Body)}
}
function Write-NewJson([string]$Path,$Value) {
    Write-NewBytes $Path ([Text.UTF8Encoding]::new($false,$true).GetBytes(($Value | ConvertTo-Json -Depth 10)+[Environment]::NewLine))
}
function Read-Original($Handle) {
    $pidValue=[G2PublicationInteropV575]::GetProcessId($Handle)
    $born=[G2PublicationInteropV575+FileTime]::new()
    $end=$born;$kt=$born;$ut=$born
    if($pidValue -eq 0 -or -not [G2PublicationInteropV575]::GetProcessTimes($Handle,[ref]$born,[ref]$end,[ref]$kt,[ref]$ut)){
        throw 'V1093_PROCESS_TIMES'
    }
    @{pid=$pidValue;created=$born.Value.ToString();exited=$end.Value.ToString()}
}
$g2Interop=Join-Path $g2Root 'G2_V738_NATIVE_STARTUP_COMPONENT_PUBLICATION_V1\PublicationInterop.dll'
$g2Helper=[IO.BinaryReader]::new([IO.File]::OpenRead($g2Interop))
try {
    if($g2Helper.BaseStream.Length -ne 4096){throw 'V1093_INTEROP_WIDTH'}
    $g2InteropBytes=$g2Helper.ReadBytes(4096)
    if((Get-ExactSha $g2InteropBytes) -cne 'baf0f085713010c1fc3879c7394e9eba232652139bcd1f48ed9d311ea46fb735'){throw 'V1093_INTEROP_SHA'}
    $null=[Reflection.Assembly]::Load($g2InteropBytes)
} finally {$g2Helper.Dispose()}
$g2Self=[Diagnostics.Process]::GetCurrentProcess()
try {
    $g2Console=Read-Original ($g2Self.SafeHandle.DangerousGetHandle())
    $g2Job=$true
    if($g2Console.created -cne '134413599898703617' -or
       -not [G2PublicationInteropV575]::IsProcessInJob($g2Self.SafeHandle.DangerousGetHandle(),[IntPtr]::Zero,[ref]$g2Job) -or $g2Job){
        throw 'V1093_CONSOLE_BIRTH_AND_JOB'
    }
} finally {$g2Self.Dispose()}

$g2Pins=[Collections.Generic.List[object]]::new()
$g2Original=[IntPtr]::Zero
$g2Closed=$false
$g2Status='UNKNOWN_NO_RETRY'
$g2Issue=$null
$g2Birth=$null;$g2End=$null;$g2Exit=$null;$g2Frame=$null;$g2IntentRef=$null
$g2Lanes=[Collections.Generic.List[object]]::new()
$g2Context=[pscustomobject]@{Process=$null;Original=[IntPtr]::Zero;Lanes=$g2Lanes;Sources=$g2Pins;Retained=$false}
$global:G2V1093YDiagnosticCustody=$g2Context
try {
    foreach($g2Pin in @(
        @{path=$g2Probe;bytes=146944;sha='18357d0b5058503ec3e812affe4e97be484d0c47f719f8159b325dee568bae4d'},
        @{path=$g2Entry;bytes=264192;sha='87d6071e2bf1de8a1c7dc9f3254bfb4997a8c77428d8e3ffcba33a4f827ca47f'}
    )){
        $g2Stream=[IO.File]::OpenRead($g2Pin.path)
        $g2Pins.Add($g2Stream)
        if($g2Stream.Length -ne $g2Pin.bytes -or (Get-ExactSha $g2Stream) -cne $g2Pin.sha){throw 'V1093_IMAGE_PIN'}
    }
    $g2IntentRef=Write-NewJson $g2Intent @{schema='g2-v1093-single-y-probe-intent/1';console=$g2Console;wrapper_sha256=$ExpectedWrapperSha256;
       diagnostic_starts_max=1;formal_native_starts=0;automatic_retries=0;probe_sha256='18357d0b5058503ec3e812affe4e97be484d0c47f719f8159b325dee568bae4d'}
    $g2Info=[Diagnostics.ProcessStartInfo]::new()
    $g2Info.FileName=$g2Probe;$g2Info.WorkingDirectory=$g2Home;$g2Info.UseShellExecute=$false
    $g2Info.CreateNoWindow=$true;$g2Info.WindowStyle=[Diagnostics.ProcessWindowStyle]::Hidden
    $g2Info.RedirectStandardOutput=$true;$g2Info.RedirectStandardError=$true
    $g2Context.Process=[Diagnostics.Process]::new()
    $g2Context.Process.StartInfo=$g2Info
    if(-not $g2Context.Process.Start()){throw 'V1093_CREATE_RETURN_UNKNOWN'}
    $g2Original=[G2PublicationInteropV575]::Take($g2Context.Process.SafeHandle)
    $g2Context.Original=$g2Original
    $g2Birth=Read-Original $g2Original
    foreach($g2Lane in @(@{name='stdout';stream=$g2Context.Process.StandardOutput.BaseStream},
                         @{name='stderr';stream=$g2Context.Process.StandardError.BaseStream})){
        $g2Piece=[pscustomobject]@{Name=$g2Lane.name;Stream=$g2Lane.stream;Buffer=[byte[]]::new(4096);
            Body=[IO.MemoryStream]::new();Requests=4096;Task=$null;Eof=$false}
        $g2Lanes.Add($g2Piece)
        $g2Piece.Task=$g2Piece.Stream.ReadAsync($g2Piece.Buffer,0,4096)
    }
    $g2Timer=[Diagnostics.Stopwatch]::StartNew()
    $g2WaitStatus=258
    for($g2Poll=0;$g2Poll -lt 400 -and $g2Timer.ElapsedMilliseconds -lt 10000;$g2Poll++){
        foreach($g2Piece in $g2Lanes) {
            if($g2Piece.Eof -or -not $g2Piece.Task.IsCompleted){continue}
            $g2Width=$g2Piece.Task.GetAwaiter().GetResult()
            if($g2Width -eq 0){$g2Piece.Eof=$true;continue}
            if($g2Piece.Body.Length+$g2Width -gt 8192 -or $g2Piece.Requests -ge 16384){throw 'V1093_RAW_STREAM_CAP'}
            $g2Piece.Body.Write($g2Piece.Buffer,0,$g2Width)
            $g2Piece.Requests+=4096
            $g2Piece.Task=$g2Piece.Stream.ReadAsync($g2Piece.Buffer,0,4096)
        }
        $g2WaitStatus=[G2PublicationInteropV575]::WaitForSingleObject($g2Original,25)
        if($g2WaitStatus -notin @(0,258)){throw 'V1093_ORIGINAL_WAIT'}
        if($g2WaitStatus -eq 0 -and $g2Lanes[0].Eof -and $g2Lanes[1].Eof){break}
        if($g2WaitStatus -eq 0){Start-Sleep -Milliseconds 10}
    }
    if($g2WaitStatus -ne 0 -or -not $g2Lanes[0].Eof -or -not $g2Lanes[1].Eof){throw 'V1093_TERMINAL_OR_EOF_UNKNOWN'}
    $g2End=Read-Original $g2Original
    if($g2End.pid -ne $g2Birth.pid -or $g2End.created -cne $g2Birth.created -or $g2End.exited -ceq '0'){throw 'V1093_ORIGINAL_TERMINAL'}
    $g2Exit=[uint32]0
    if(-not [G2PublicationInteropV575]::GetExitCodeProcess($g2Original,[ref]$g2Exit) -or
       -not [G2PublicationInteropV575]::CloseHandle($g2Original)){throw 'V1093_ORIGINAL_EXIT_OR_CLOSE'}
    $g2Closed=$true;$g2Context.Original=[IntPtr]::Zero
    $g2Frame=[Text.UTF8Encoding]::new($false,$true).GetString($g2Lanes[0].Body.ToArray())|ConvertFrom-Json
    if($g2Exit -ne 0 -or $g2Lanes[1].Body.Length -ne 0 -or $g2Frame.pid -ne $g2Birth.pid -or
       $g2Frame.state -cne 'PASS_V1093_SAME_Y_JOB_SCOPED_WORKING_SET_SETTINGS_ONLY'){
        throw 'V1093_SCOPED_CONTROL_RESULT'
    }
    $g2Status=$g2Frame.state
} catch {
    $g2Issue=$_.Exception.Message
}
$g2Context.Retained=($null -ne $g2IntentRef -and (-not $g2Closed))
$g2Streams=@{}
foreach($g2Piece in $g2Lanes) {
    $g2Raw=Write-NewBytes (Join-Path $g2Home ('probe.'+$g2Piece.Name+'.raw')) ($g2Piece.Body.ToArray())
    $g2Streams[$g2Piece.Name]=@{file=$g2Raw;eof=$g2Piece.Eof;requested_bytes=$g2Piece.Requests}
    if($g2Closed){$g2Piece.Stream.Dispose();$g2Piece.Body.Dispose()}
}
if(-not $g2Context.Retained){
    if($null -ne $g2Context.Process){$g2Context.Process.Dispose()}
    foreach($g2Stream in $g2Pins){$g2Stream.Dispose()}
}
if($null -ne $g2IntentRef) {
    $null=Write-NewJson $g2Actual @{schema='g2-v1093-native-Y-scoped-settings-observation/1';state=$g2Status;issue=$g2Issue;
        console=$g2Console;intent=$g2IntentRef;birth=$g2Birth;terminal=$g2End;exit=$g2Exit;original_close_returned=$g2Closed;
        streams=$g2Streams;probe=$g2Frame;retained=$g2Context.Retained;protected_writes=0;credential_reads=0;
        formal_native_starts=0;formal_native_remaining=1;automatic_retries=0}
}
$g2Status
