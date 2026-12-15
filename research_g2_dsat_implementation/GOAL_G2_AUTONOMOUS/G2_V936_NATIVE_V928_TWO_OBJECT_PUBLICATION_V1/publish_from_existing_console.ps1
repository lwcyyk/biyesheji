param([Parameter(Mandatory=$true)][string]$ExpectedWrapperSha256)
$ErrorActionPreference='Stop'
Set-StrictMode -Version 3
$cc02Base='D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\G2_V936_NATIVE_V928_TWO_OBJECT_PUBLICATION_V1'
$cc02Python='C:\Program Files\Python314\python.exe'
$cc02Source=Join-Path $cc02Base 'publish_frozen.py'
$cc02Interop='D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\G2_V738_NATIVE_STARTUP_COMPONENT_PUBLICATION_V1\PublicationInterop.dll'
$cc02ProtectedExit='D:\G2-CC02-FormalHostCode-V1\g2_native_publication_v929.exit.json'
$cc02Intent=Join-Path $cc02Base 'publisher.outer.intent.json'
$cc02Out=Join-Path $cc02Base 'publisher.stdout.raw'
$cc02Err=Join-Path $cc02Base 'publisher.stderr.raw'
$cc02Facts=Join-Path $cc02Base 'publication.actual.json'
if($PID -ne 14520 -or $PSVersionTable.PSEdition -cne 'Desktop' -or -not [Environment]::Is64BitProcess){throw 'V936_EXISTING_DESKTOP_CONSOLE_REQUIRED'}
$cc02Host=[Diagnostics.Process]::GetCurrentProcess()
try { if($cc02Host.StartTime.ToFileTimeUtc().ToString() -cne '134413599898703617'){throw 'V936_HOST_BIRTH'} } finally {$cc02Host.Dispose()}
$cc02Identity=[Security.Principal.WindowsIdentity]::GetCurrent()
try {
    $cc02Principal=[Security.Principal.WindowsPrincipal]::new($cc02Identity)
    if(-not $cc02Principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)){throw 'V936_ADMIN_REQUIRED'}
    $cc02Sid=$cc02Identity.User.Value
} finally {$cc02Identity.Dispose()}
if($cc02Sid -cne 'S-1-5-21-3999791725-3004789629-844009965-1001'){throw 'V936_MANAGER_SID'}
foreach($path in @($cc02Intent,$cc02ProtectedExit,$cc02Facts,$cc02Out,$cc02Err,(Join-Path $cc02Base 'publication.journal.jsonl'),(Join-Path $cc02Base 'independent_readback.actual.json'))) { if(Test-Path -LiteralPath $path){throw 'V936_ALREADY_ATTEMPTED'} }

$cc02Context=[pscustomobject]@{Process=$null;Original=[IntPtr]::Zero;OriginalClosed=$false;Capture=$null;Streams=@();Terminal=$false;Retained=$false;Issue=$null;WorkCalls=0;TailCalls=0;RawClosures=@();Readers=@();InteropReady=$false;ReadRequests=0;ReadRequestCap=3145728}
$global:G2V936PublicationCustody=$cc02Context
function Close-CC02Reader($Reader) {
    $raw=[IntPtr]::Zero
    try {
        if($cc02Context.InteropReady) {
            $raw=[G2PublicationInteropV575]::Take($Reader.SafeFileHandle)
            if(-not [G2PublicationInteropV575]::CloseHandle($raw)){
                $cc02Context.RawClosures+=,$raw;throw 'V936_READER_NATIVE_CLOSE_UNKNOWN'
            }
            $raw=[IntPtr]::Zero
        }
        $Reader.Dispose()
        $cc02Context.Readers=@($cc02Context.Readers|Where-Object {-not [Object]::ReferenceEquals($_,$Reader)})
    } catch {
        $cc02Context.Retained=$true
        throw
    }
}
function Read-CC02Exact([string]$Path,[int]$Length,[string]$Digest) {
    $f=[IO.FileStream]::new($Path,[IO.FileMode]::Open,[IO.FileAccess]::Read,[IO.FileShare]::Read)
    $cc02Context.Readers+=,$f
    $b=[byte[]]::new($Length)
    try {
        if($f.Length -ne $Length){throw 'V936_SOURCE_LENGTH'}
        $at=0
        while($at -lt $Length){$n=$f.Read($b,$at,$Length-$at);if($n -le 0){throw 'V936_SOURCE_SHORT'};$at+=$n}
        $sha=[Security.Cryptography.SHA256]::Create()
        try {$actual=([BitConverter]::ToString($sha.ComputeHash($b))).Replace('-','').ToLowerInvariant()}finally{$sha.Dispose()}
        if($actual -cne $Digest){throw 'V936_SOURCE_SHA'}
        return ,$b
    } finally {Close-CC02Reader $f}
}
function Get-CC02Hash([byte[]]$Bytes) {
    $sha=[Security.Cryptography.SHA256]::Create()
    try{return ([BitConverter]::ToString($sha.ComputeHash($Bytes))).Replace('-','').ToLowerInvariant()}finally{$sha.Dispose()}
}
# Assembly bytes are hash-bound before loading. This helper only queries or
# closes handles returned by this launch; it never opens a process by PID.
$cc02InteropBytes=Read-CC02Exact $cc02Interop 4096 'baf0f085713010c1fc3879c7394e9eba232652139bcd1f48ed9d311ea46fb735'
$null=[Reflection.Assembly]::Load($cc02InteropBytes)
$cc02Context.InteropReady=$true
function Write-CC02New([string]$Path,[byte[]]$Bytes,[bool]$Protected) {
    if($Bytes.Length -gt 32768){throw 'V936_RECORD_CAP'}
    if($Protected) {
        $security=[Security.AccessControl.FileSecurity]::new()
        $security.SetSecurityDescriptorSddlForm('O:BAG:BAD:P(A;;FA;;;SY)(A;;FA;;;BA)(A;;RC;;;OW)(A;;FRFX;;;'+$cc02Sid+')')
        $stream=[IO.FileStream]::new($Path,[IO.FileMode]::CreateNew,[Security.AccessControl.FileSystemRights]::FullControl,[IO.FileShare]::Read,4096,[IO.FileOptions]::WriteThrough,$security)
    } else {$stream=[IO.FileStream]::new($Path,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::Read)}
    $raw=[IntPtr]::Zero;$transferred=$false;$nativeClosed=$false
    try {
        $stream.Write($Bytes,0,$Bytes.Length);$stream.Flush($true)
        $raw=[G2PublicationInteropV575]::Take($stream.SafeFileHandle);$transferred=$true
        if(-not [G2PublicationInteropV575]::CloseHandle($raw)){
            $cc02Context.RawClosures+=,$raw;throw 'V936_RECORD_CLOSE_UNKNOWN'
        }
        $raw=[IntPtr]::Zero;$nativeClosed=$true
    } catch {
        $cc02Context.Capture=$stream
        if($transferred -and $raw -ne [IntPtr]::Zero -and $cc02Context.RawClosures -notcontains $raw){$cc02Context.RawClosures+=,$raw}
        throw
    } finally {if($nativeClosed){$stream.Dispose()}}
}

$bindingBytes=Read-CC02Exact 'D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\G2_V929_NATIVE_V928_PAIR_PUBLICATION_PREFLIGHT_V1\ordinary_preflight.actual.json' 5506 '6039df70c5b5abdfdfcab6f560510d92e429daecedab9a55b6c16bbe8dab8611'
$binding=[Text.Encoding]::UTF8.GetString($bindingBytes) | ConvertFrom-Json
if($binding.state -cne 'PASS_ORDINARY_PAIR_PUBLICATION_PRECONDITIONS_ONLY' -or -not $binding.originals_released -or $binding.publication_issued -or $binding.formal_native_starts -ne 0){throw 'V936_PRIOR_PREFLIGHT_REQUIRED'}
$candidateBytes=Read-CC02Exact 'D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\G2_V928_PARTIAL_ACCEPTANCE_V1.json' 39358 '82b03d4d45b05886815750ca3f4e381f8c4b5f4a0c65c4a22babe4df0001b743'
$candidate=[Text.Encoding]::UTF8.GetString($candidateBytes) | ConvertFrom-Json
if($candidate.state -cne 'V928_NATIVE_TRANSPORT_RESERVATION_BINDING_FIXTURES_PASS' -or $candidate.formal_dispatch_allowed -or $candidate.formal_native_starts -ne 0 -or $candidate.formal_native_remaining -ne 1){throw 'V936_COMPONENT_SCOPE_REQUIRED'}

$cc02Loader='import sys;from pathlib import Path;from _sha2 import sha256;p=Path(sys.argv[1]);f=p.open(''rb'',buffering=0);b=f.read(18981);f.close();assert len(b)==18980 and sha256(b).hexdigest()==''8912e2c5773d5e383a53fd8a994029f759185432d35268b8dc3c23ea7d19f101'';sys.argv=[str(p),''--publish''];exec(compile(b,str(p),''exec''),{''__name__'':''__main__'',''__file__'':str(p)})'
try {
    $intent=[Text.Encoding]::ASCII.GetBytes((@{schema='g2-v936-publication-launch-intent/1';parent_pid=$PID;wrapper_sha256=$ExpectedWrapperSha256;publisher_sha256='8912e2c5773d5e383a53fd8a994029f759185432d35268b8dc3c23ea7d19f101';input_sha256='a73c9fa9ae1c71ea31b2b53fd0cba1e5f5a64358aa6ad9c8b747f90e1bfb8c85';maximum_starts=1;automatic_retries=0}|ConvertTo-Json -Compress))
    Write-CC02New $cc02Intent $intent $false
    $psi=[Diagnostics.ProcessStartInfo]::new()
    $psi.FileName=$cc02Python
    $psi.Arguments='-I -S -B -u -X utf8 -c "'+$cc02Loader+'" "'+$cc02Source+'"'
    $psi.UseShellExecute=$false;$psi.CreateNoWindow=$true;$psi.WindowStyle=[Diagnostics.ProcessWindowStyle]::Hidden
    $psi.RedirectStandardOutput=$true;$psi.RedirectStandardError=$true
    $psi.WorkingDirectory=$cc02Base
    $p=[Diagnostics.Process]::new();$p.StartInfo=$psi;$cc02Context.Process=$p
    if(-not $p.Start()){throw 'V936_CREATE_RETURN_UNKNOWN'}
    $cc02Context.Original=[G2PublicationInteropV575]::Take($p.SafeHandle)
    $childPid=[G2PublicationInteropV575]::GetProcessId($cc02Context.Original)
    $born=[G2PublicationInteropV575+FileTime]::new();$ended=$born;$kernelTime=$born;$userTime=$born
    if(-not [G2PublicationInteropV575]::GetProcessTimes($cc02Context.Original,[ref]$born,[ref]$ended,[ref]$kernelTime,[ref]$userTime)){throw 'V936_BIRTH_TIMES'}
    $childCreated=$born.Value.ToString()
    $childImage=[G2PublicationInteropV575]::Image($cc02Context.Original)
    $job=$true
    if(-not [G2PublicationInteropV575]::IsProcessInJob($cc02Context.Original,[IntPtr]::Zero,[ref]$job) -or $job -or $childImage -ine $cc02Python){throw 'V936_CHILD_IMAGE_OR_JOB'}
    foreach($item in @(@{Stream=$p.StandardOutput.BaseStream;Cap=16384},@{Stream=$p.StandardError.BaseStream;Cap=8192})) {
        $state=[pscustomobject]@{Stream=$item.Stream;Cap=$item.Cap;Bytes=[IO.MemoryStream]::new();Buffer=[byte[]]::new(4096);Task=$null;Eof=$false;Reads=0;Requests=0;RawClosed=$false}
        if($cc02Context.ReadRequests+4096 -gt $cc02Context.ReadRequestCap){throw 'V936_OUTER_REQUEST_CAP'}
        $cc02Context.ReadRequests+=4096
        $state.Task=$state.Stream.ReadAsync($state.Buffer,0,$state.Buffer.Length);$state.Reads++;$state.Requests+=4096
        $cc02Context.Streams+=,$state
    }
    $clock=[Diagnostics.Stopwatch]::StartNew()
    for($poll=0;$poll -lt 384;$poll++) {
        foreach($state in $cc02Context.Streams) {
            if(-not $state.Eof -and $state.Task.IsCompleted) {
                $n=$state.Task.GetAwaiter().GetResult()
                if($n -eq 0){$state.Eof=$true} else {
                    if($state.Bytes.Length+$n -gt $state.Cap){throw 'V936_OUTER_STREAM_CAP'}
                    $state.Bytes.Write($state.Buffer,0,$n)
                    if($cc02Context.ReadRequests+4096 -gt $cc02Context.ReadRequestCap){throw 'V936_OUTER_REQUEST_CAP'}
        $cc02Context.ReadRequests+=4096
        $state.Task=$state.Stream.ReadAsync($state.Buffer,0,$state.Buffer.Length);$state.Reads++;$state.Requests+=4096
                }
            }
        }
        $wait=[G2PublicationInteropV575]::WaitForSingleObject($cc02Context.Original,200)
        $cc02Context.WorkCalls++
        if($wait -eq 0){$cc02Context.Terminal=$true}elseif($wait -ne 258){throw 'V936_WAIT_UNKNOWN'}
        if($cc02Context.Terminal -and $cc02Context.Streams[0].Eof -and $cc02Context.Streams[1].Eof){break}
        if($clock.ElapsedMilliseconds -gt 75000){throw 'V936_OUTER_TIMEOUT_RETAINED'}
    }
    if(-not $cc02Context.Terminal -or -not $cc02Context.Streams[0].Eof -or -not $cc02Context.Streams[1].Eof){throw 'V936_OUTER_TERMINAL_OR_EOF_UNKNOWN'}
    $exitCode=[uint32]0
    if(-not [G2PublicationInteropV575]::GetExitCodeProcess($cc02Context.Original,[ref]$exitCode)){throw 'V936_ORIGINAL_EXIT'}
    if(-not [G2PublicationInteropV575]::GetProcessTimes($cc02Context.Original,[ref]$born,[ref]$ended,[ref]$kernelTime,[ref]$userTime) -or $born.Value.ToString() -cne $childCreated -or $ended.Value -eq 0){throw 'V936_ORIGINAL_TERMINAL_TIMES'}
    $stdout=$cc02Context.Streams[0].Bytes.ToArray();$stderr=$cc02Context.Streams[1].Bytes.ToArray()
    Write-CC02New $cc02Out $stdout $false;Write-CC02New $cc02Err $stderr $false
    foreach($state in $cc02Context.Streams) {
        $pipe=[G2PublicationInteropV575]::Take($state.Stream.SafeFileHandle)
        if(-not [G2PublicationInteropV575]::CloseHandle($pipe)){$cc02Context.RawClosures+=,$pipe;throw 'V936_PIPE_CLOSE_UNKNOWN'}
        $state.RawClosed=$true;$state.Stream.Dispose()
    }
    if(-not [G2PublicationInteropV575]::CloseHandle($cc02Context.Original)){throw 'V936_ORIGINAL_CLOSE_UNKNOWN'}
    $cc02Context.OriginalClosed=$true;$p.Dispose()
    if($exitCode -ne 0){throw ('V936_PUBLISHER_EXIT_'+$exitCode)}
    $f=[IO.FileStream]::new($cc02Facts,[IO.FileMode]::Open,[IO.FileAccess]::Read,[IO.FileShare]::Read)
    $cc02Context.Readers+=,$f
    try {
        if($f.Length -gt 16384 -or $f.Length -le 0){throw 'V936_FACTS_CAP'}
        $facts=[byte[]]::new([int]$f.Length);$at=0
        while($at -lt $facts.Length){$n=$f.Read($facts,$at,$facts.Length-$at);if($n -le 0){throw 'V936_FACTS_SHORT'};$at+=$n}
    }finally{Close-CC02Reader $f}
    $value=[Text.UTF8Encoding]::new($false,$true).GetString($facts)|ConvertFrom-Json
    $childValue=[Text.UTF8Encoding]::new($false,$true).GetString($stdout)|ConvertFrom-Json
    $childCanonical=ConvertTo-Json -InputObject $childValue -Depth 16 -Compress
    $fileCanonical=ConvertTo-Json -InputObject $value -Depth 16 -Compress
    if($childCanonical -cne $fileCanonical){throw 'V936_CHILD_STDOUT_RECEIPT_MISMATCH'}
    if($value.state -cne 'PASS_PUBLICATION_NATIVE_V928_PAIR' -or $value.publisher_identity.pid -ne $childPid -or $value.publisher_identity.created.ToString() -cne $childCreated){throw 'V936_FACTS_ORIGINAL_JOIN'}
    $witness=[ordered]@{schema='g2-v936-protected-original-exit/1';native_exit=$exitCode;parent_pid=$PID;parent_created='134413599898703617';publisher_source_sha256='8912e2c5773d5e383a53fd8a994029f759185432d35268b8dc3c23ea7d19f101';input_sha256='a73c9fa9ae1c71ea31b2b53fd0cba1e5f5a64358aa6ad9c8b747f90e1bfb8c85';wrapper_source_sha256=$ExpectedWrapperSha256;child_pid=$childPid;child_created=$childCreated;child_exited=$ended.Value.ToString();child_image=$childImage;child_job=$job;original_terminal=$true;original_close_returned=$true;stdout_eof=$true;stderr_eof=$true;stdout_path=$cc02Out;stderr_path=$cc02Err;stdout_bytes=$stdout.Length;stderr_bytes=$stderr.Length;stdout_sha256=(Get-CC02Hash $stdout);stderr_sha256=(Get-CC02Hash $stderr);publication_path=$cc02Facts;publication_sha256=(Get-CC02Hash $facts);stdout_read_requests=$cc02Context.Streams[0].Requests;stderr_read_requests=$cc02Context.Streams[1].Requests;outer_wait_calls=$cc02Context.WorkCalls;outer_read_requests=$cc02Context.ReadRequests;record_scope='preceding observed facts; own close subsequently checked by actual CloseHandle return'}
    $bytes=[Text.UTF8Encoding]::new($false,$true).GetBytes(($witness|ConvertTo-Json -Compress))
    Write-CC02New $cc02ProtectedExit $bytes $true
    $global:G2V936PublicationLastResult=[pscustomobject]@{State='PUBLICATION_TERMINAL_EVIDENCE_READY';NativeExit=$exitCode;OriginalClosed=$true;StdoutEof=$true;StderrEof=$true;Witness=$cc02ProtectedExit;WitnessCloseReturned=$true}
    foreach($state in $cc02Context.Streams){$state.Bytes.Dispose();$state.Bytes=$null;$state.Buffer=$null;$state.Task=$null}
    $cc02Context.Capture=$null
    'V936_PUBLICATION_TERMINAL_EVIDENCE_READY'
}catch {
    $cc02Context.Retained=$true;$cc02Context.Issue=$_.Exception.GetType().FullName
    $global:G2V936PublicationLastResult=[pscustomobject]@{State='UNKNOWN_NO_RETRY';Issue=$cc02Context.Issue;OriginalClosed=$cc02Context.OriginalClosed;OriginalTerminal=$cc02Context.Terminal;Retained=$true}
    'V936_UNKNOWN_RETAINED_NO_RETRY'
    # Global custody keeps the original, pending read tasks and failed-close
    # streams alive in the existing console. No restart or process stop occurs.
}
