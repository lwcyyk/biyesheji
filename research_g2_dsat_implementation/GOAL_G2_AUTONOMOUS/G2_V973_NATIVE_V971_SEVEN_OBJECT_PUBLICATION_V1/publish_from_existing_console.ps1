param([Parameter(Mandatory=$true)][string]$ExpectedWrapperSha256)
$ErrorActionPreference='Stop'
Set-StrictMode -Version 3
$cc02Base='D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\G2_V973_NATIVE_V971_SEVEN_OBJECT_PUBLICATION_V1'
$cc02Python='C:\Program Files\Python314\python.exe'
$cc02Source=Join-Path $cc02Base 'publish_frozen.py'
$cc02Interop='D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\G2_V738_NATIVE_STARTUP_COMPONENT_PUBLICATION_V1\PublicationInterop.dll'
$cc02ProtectedExit='D:\G2-CC02-FormalHostCode-V1\g2_native_publication_v973.exit.json'
$cc02Intent=Join-Path $cc02Base 'publisher.outer.intent.json'
$cc02Out=Join-Path $cc02Base 'publisher.stdout.raw'
$cc02Err=Join-Path $cc02Base 'publisher.stderr.raw'
$cc02Facts=Join-Path $cc02Base 'publication.actual.json'
if($PID -ne 14520 -or $PSVersionTable.PSEdition -cne 'Desktop' -or -not [Environment]::Is64BitProcess){throw 'V973_EXISTING_DESKTOP_CONSOLE_REQUIRED'}
$cc02Host=[Diagnostics.Process]::GetCurrentProcess()
try { if($cc02Host.StartTime.ToFileTimeUtc().ToString() -cne '134413599898703617'){throw 'V973_HOST_BIRTH'} } finally {$cc02Host.Dispose()}
$cc02Identity=[Security.Principal.WindowsIdentity]::GetCurrent()
try {
    $cc02Principal=[Security.Principal.WindowsPrincipal]::new($cc02Identity)
    if(-not $cc02Principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)){throw 'V973_ADMIN_REQUIRED'}
    $cc02Sid=$cc02Identity.User.Value
} finally {$cc02Identity.Dispose()}
if($cc02Sid -cne 'S-1-5-21-3999791725-3004789629-844009965-1001'){throw 'V973_MANAGER_SID'}
foreach($path in @($cc02Intent,$cc02ProtectedExit,$cc02Facts,$cc02Out,$cc02Err,(Join-Path $cc02Base 'publication.journal.jsonl'),(Join-Path $cc02Base 'independent_readback.actual.json'))) { if(Test-Path -LiteralPath $path){throw 'V973_ALREADY_ATTEMPTED'} }

$cc02Context=[pscustomobject]@{Process=$null;Original=[IntPtr]::Zero;OriginalClosed=$false;Capture=$null;Streams=@();Terminal=$false;Retained=$false;Issue=$null;WorkCalls=0;TailCalls=0;RawClosures=@();Readers=@();InteropReady=$false;ReadRequests=0;ReadRequestCap=3145728}
$global:G2V973PublicationCustody=$cc02Context
function Close-CC02Reader($Reader) {
    $raw=[IntPtr]::Zero
    try {
        if($cc02Context.InteropReady) {
            $raw=[G2PublicationInteropV575]::Take($Reader.SafeFileHandle)
            if(-not [G2PublicationInteropV575]::CloseHandle($raw)){
                $cc02Context.RawClosures+=,$raw;throw 'V973_READER_NATIVE_CLOSE_UNKNOWN'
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
        if($f.Length -ne $Length){throw 'V973_SOURCE_LENGTH'}
        $at=0
        while($at -lt $Length){$n=$f.Read($b,$at,$Length-$at);if($n -le 0){throw 'V973_SOURCE_SHORT'};$at+=$n}
        $sha=[Security.Cryptography.SHA256]::Create()
        try {$actual=([BitConverter]::ToString($sha.ComputeHash($b))).Replace('-','').ToLowerInvariant()}finally{$sha.Dispose()}
        if($actual -cne $Digest){throw 'V973_SOURCE_SHA'}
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
    if($Bytes.Length -gt 32768){throw 'V973_RECORD_CAP'}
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
            $cc02Context.RawClosures+=,$raw;throw 'V973_RECORD_CLOSE_UNKNOWN'
        }
        $raw=[IntPtr]::Zero;$nativeClosed=$true
    } catch {
        $cc02Context.Capture=$stream
        if($transferred -and $raw -ne [IntPtr]::Zero -and $cc02Context.RawClosures -notcontains $raw){$cc02Context.RawClosures+=,$raw}
        throw
    } finally {if($nativeClosed){$stream.Dispose()}}
}

$bindingBytes=Read-CC02Exact 'D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\G2_V881_NATIVE_PRECOMMIT_COMPONENT_PUBLICATION_V1\independent_readback.actual.json' 4415 '208546843f4a61df7958bcc670f0826094045e09a063754dfd58106af79c0f40'
$nativeBytes=Read-CC02Exact 'D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\G2_V971_NATIVE_ISSUER_TRACE_AUTHORIZATION_SAME_BUILD_V1\native_same_build.actual.json' 53212 '7ca25514671386036260b0488ce88621524c01ed90e050c42502efd979bfde14'
$consumerBytes=Read-CC02Exact 'D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\G2_V971_NATIVE_ISSUER_TRACE_AUTHORIZATION_SAME_BUILD_V1\consumer_rebinding.staged.json' 4531 '293de13fb57829503b0e8dbdd3352630139d7377474331b4f43b54ca1c9b9f05'
$binding=[Text.Encoding]::UTF8.GetString($bindingBytes) | ConvertFrom-Json
$nativeSupport=[Text.Encoding]::UTF8.GetString($nativeBytes) | ConvertFrom-Json
$consumerSupport=[Text.Encoding]::UTF8.GetString($consumerBytes) | ConvertFrom-Json
if($binding.state -cne 'PASS_INDEPENDENT_READBACK_NATIVE_PRECOMMIT_COMPONENTS_V881' -or
   @($binding.objects).Count -ne 3 -or $binding.formal_native_starts -ne 0 -or
   $binding.independent_exit.native_exit -ne 0 -or -not $binding.independent_exit.original_close_returned -or
   -not $binding.independent_exit.stdout_eof -or -not $binding.independent_exit.stderr_eof){throw 'V973_PRIOR_PRECOMMIT_PROTECTED_PROOF'}
if($nativeSupport.state -cne 'PASS_FOUR_BOUND_NATIVE_BUILDS' -or
   $consumerSupport.state -cne 'WORKSPACE_CONSUMER_PINS_REBOUND_ALL_SIZES_UNCHANGED' -or
   $nativeSupport.formal_native_starts -ne 0 -or $consumerSupport.formal_native_starts -ne 0 -or
   $nativeSupport.formal_native_remaining -ne 1 -or $consumerSupport.formal_native_remaining -ne 1 -or
   $nativeSupport.formal_dispatch_allowed -ne $false -or $consumerSupport.formal_dispatch_allowed -ne $false){
    throw 'V973_COMPONENT_EVIDENCE_REQUIRED'
}

$cc02PreflightBytes=Read-CC02Exact 'D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\G2_V973_NATIVE_V971_SEVEN_OBJECT_PUBLICATION_V1\ordinary_preflight.actual.json' 3183 '8d79ad67a62acd9ea5d6c2ea2f90a2753a054c23fb07a3fd8d94d631dc1391aa'
$cc02Preflight=[Text.Encoding]::UTF8.GetString($cc02PreflightBytes)|ConvertFrom-Json
if($cc02Preflight.state -cne 'PASS_ORDINARY_PREPUBLICATION_SOURCE_ONLY' -or @($cc02Preflight.source_objects).Count -ne 7 -or $cc02Preflight.protected_writes -ne 0 -or $cc02Preflight.formal_native_starts -ne 0){throw 'V973_ORDINARY_PREFLIGHT_REQUIRED'}
$cc02Loader='import sys;from pathlib import Path;from _sha2 import sha256;p=Path(sys.argv[1]);f=p.open(''rb'',buffering=0);b=f.read(20816);f.close();assert len(b)==20815 and sha256(b).hexdigest()==''6532f2b10e86ea5e9ff2eaedb7bcf85d961348a8cb547fe79630bbeba288aadc'';sys.argv=[str(p),''--publish''];exec(compile(b,str(p),''exec''),{''__name__'':''__main__'',''__file__'':str(p)})'
try {
    $intent=[Text.Encoding]::ASCII.GetBytes((@{schema='g2-v973-publication-launch-intent/1';parent_pid=$PID;wrapper_sha256=$ExpectedWrapperSha256;publisher_sha256='6532f2b10e86ea5e9ff2eaedb7bcf85d961348a8cb547fe79630bbeba288aadc';input_sha256='8d9dafe9b7ba218b1ba7fa36a5ca0b83c540b2d02be20fa6b714c1368e566482';maximum_starts=1;automatic_retries=0}|ConvertTo-Json -Compress))
    Write-CC02New $cc02Intent $intent $false
    $psi=[Diagnostics.ProcessStartInfo]::new()
    $psi.FileName=$cc02Python
    $psi.Arguments='-I -S -B -u -X utf8 -c "'+$cc02Loader+'" "'+$cc02Source+'"'
    $psi.UseShellExecute=$false;$psi.CreateNoWindow=$true;$psi.WindowStyle=[Diagnostics.ProcessWindowStyle]::Hidden
    $psi.RedirectStandardOutput=$true;$psi.RedirectStandardError=$true
    $psi.WorkingDirectory=$cc02Base
    $p=[Diagnostics.Process]::new();$p.StartInfo=$psi;$cc02Context.Process=$p
    if(-not $p.Start()){throw 'V973_CREATE_RETURN_UNKNOWN'}
    $cc02Context.Original=[G2PublicationInteropV575]::Take($p.SafeHandle)
    $childPid=[G2PublicationInteropV575]::GetProcessId($cc02Context.Original)
    $born=[G2PublicationInteropV575+FileTime]::new();$ended=$born;$kernelTime=$born;$userTime=$born
    if(-not [G2PublicationInteropV575]::GetProcessTimes($cc02Context.Original,[ref]$born,[ref]$ended,[ref]$kernelTime,[ref]$userTime)){throw 'V973_BIRTH_TIMES'}
    $childCreated=$born.Value.ToString()
    $childImage=[G2PublicationInteropV575]::Image($cc02Context.Original)
    $job=$true
    if(-not [G2PublicationInteropV575]::IsProcessInJob($cc02Context.Original,[IntPtr]::Zero,[ref]$job) -or $job -or $childImage -ine $cc02Python){throw 'V973_CHILD_IMAGE_OR_JOB'}
    foreach($item in @(@{Stream=$p.StandardOutput.BaseStream;Cap=16384},@{Stream=$p.StandardError.BaseStream;Cap=8192})) {
        $state=[pscustomobject]@{Stream=$item.Stream;Cap=$item.Cap;Bytes=[IO.MemoryStream]::new();Buffer=[byte[]]::new(4096);Task=$null;Eof=$false;Reads=0;Requests=0;RawClosed=$false}
        if($cc02Context.ReadRequests+4096 -gt $cc02Context.ReadRequestCap){throw 'V973_OUTER_REQUEST_CAP'}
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
                    if($state.Bytes.Length+$n -gt $state.Cap){throw 'V973_OUTER_STREAM_CAP'}
                    $state.Bytes.Write($state.Buffer,0,$n)
                    if($cc02Context.ReadRequests+4096 -gt $cc02Context.ReadRequestCap){throw 'V973_OUTER_REQUEST_CAP'}
        $cc02Context.ReadRequests+=4096
        $state.Task=$state.Stream.ReadAsync($state.Buffer,0,$state.Buffer.Length);$state.Reads++;$state.Requests+=4096
                }
            }
        }
        $wait=[G2PublicationInteropV575]::WaitForSingleObject($cc02Context.Original,200)
        $cc02Context.WorkCalls++
        if($wait -eq 0){$cc02Context.Terminal=$true}elseif($wait -ne 258){throw 'V973_WAIT_UNKNOWN'}
        if($cc02Context.Terminal -and $cc02Context.Streams[0].Eof -and $cc02Context.Streams[1].Eof){break}
        if($clock.ElapsedMilliseconds -gt 75000){throw 'V973_OUTER_TIMEOUT_RETAINED'}
    }
    if(-not $cc02Context.Terminal -or -not $cc02Context.Streams[0].Eof -or -not $cc02Context.Streams[1].Eof){throw 'V973_OUTER_TERMINAL_OR_EOF_UNKNOWN'}
    $exitCode=[uint32]0
    if(-not [G2PublicationInteropV575]::GetExitCodeProcess($cc02Context.Original,[ref]$exitCode)){throw 'V973_ORIGINAL_EXIT'}
    if(-not [G2PublicationInteropV575]::GetProcessTimes($cc02Context.Original,[ref]$born,[ref]$ended,[ref]$kernelTime,[ref]$userTime) -or $born.Value.ToString() -cne $childCreated -or $ended.Value -eq 0){throw 'V973_ORIGINAL_TERMINAL_TIMES'}
    $stdout=$cc02Context.Streams[0].Bytes.ToArray();$stderr=$cc02Context.Streams[1].Bytes.ToArray()
    Write-CC02New $cc02Out $stdout $false;Write-CC02New $cc02Err $stderr $false
    foreach($state in $cc02Context.Streams) {
        $pipe=[G2PublicationInteropV575]::Take($state.Stream.SafeFileHandle)
        if(-not [G2PublicationInteropV575]::CloseHandle($pipe)){$cc02Context.RawClosures+=,$pipe;throw 'V973_PIPE_CLOSE_UNKNOWN'}
        $state.RawClosed=$true;$state.Stream.Dispose()
    }
    if(-not [G2PublicationInteropV575]::CloseHandle($cc02Context.Original)){throw 'V973_ORIGINAL_CLOSE_UNKNOWN'}
    $cc02Context.OriginalClosed=$true;$p.Dispose()
    if($exitCode -ne 0){throw ('V973_PUBLISHER_EXIT_'+$exitCode)}
    $f=[IO.FileStream]::new($cc02Facts,[IO.FileMode]::Open,[IO.FileAccess]::Read,[IO.FileShare]::Read)
    $cc02Context.Readers+=,$f
    try {
        if($f.Length -gt 16384 -or $f.Length -le 0){throw 'V973_FACTS_CAP'}
        $facts=[byte[]]::new([int]$f.Length);$at=0
        while($at -lt $facts.Length){$n=$f.Read($facts,$at,$facts.Length-$at);if($n -le 0){throw 'V973_FACTS_SHORT'};$at+=$n}
    }finally{Close-CC02Reader $f}
    $value=[Text.UTF8Encoding]::new($false,$true).GetString($facts)|ConvertFrom-Json
    $childValue=[Text.UTF8Encoding]::new($false,$true).GetString($stdout)|ConvertFrom-Json
    $childCanonical=ConvertTo-Json -InputObject $childValue -Depth 16 -Compress
    $fileCanonical=ConvertTo-Json -InputObject $value -Depth 16 -Compress
    if($childCanonical -cne $fileCanonical){throw 'V973_CHILD_STDOUT_RECEIPT_MISMATCH'}
    if($value.state -cne 'PASS_PUBLICATION_NATIVE_COHERENT_SEVEN_V973' -or $value.publisher_identity.pid -ne $childPid -or $value.publisher_identity.created.ToString() -cne $childCreated){throw 'V973_FACTS_ORIGINAL_JOIN'}
    $witness=[ordered]@{schema='g2-v973-protected-original-exit/1';native_exit=$exitCode;parent_pid=$PID;parent_created='134413599898703617';publisher_source_sha256='6532f2b10e86ea5e9ff2eaedb7bcf85d961348a8cb547fe79630bbeba288aadc';input_sha256='8d9dafe9b7ba218b1ba7fa36a5ca0b83c540b2d02be20fa6b714c1368e566482';wrapper_source_sha256=$ExpectedWrapperSha256;child_pid=$childPid;child_created=$childCreated;child_exited=$ended.Value.ToString();child_image=$childImage;child_job=$job;original_terminal=$true;original_close_returned=$true;stdout_eof=$true;stderr_eof=$true;stdout_path=$cc02Out;stderr_path=$cc02Err;stdout_bytes=$stdout.Length;stderr_bytes=$stderr.Length;stdout_sha256=(Get-CC02Hash $stdout);stderr_sha256=(Get-CC02Hash $stderr);publication_path=$cc02Facts;publication_sha256=(Get-CC02Hash $facts);stdout_read_requests=$cc02Context.Streams[0].Requests;stderr_read_requests=$cc02Context.Streams[1].Requests;outer_wait_calls=$cc02Context.WorkCalls;outer_read_requests=$cc02Context.ReadRequests;record_scope='preceding observed facts; own close subsequently checked by actual CloseHandle return'}
    $bytes=[Text.UTF8Encoding]::new($false,$true).GetBytes(($witness|ConvertTo-Json -Compress))
    Write-CC02New $cc02ProtectedExit $bytes $true
    $global:G2V973PublicationLastResult=[pscustomobject]@{State='PUBLICATION_TERMINAL_EVIDENCE_READY';NativeExit=$exitCode;OriginalClosed=$true;StdoutEof=$true;StderrEof=$true;Witness=$cc02ProtectedExit;WitnessCloseReturned=$true}
    foreach($state in $cc02Context.Streams){$state.Bytes.Dispose();$state.Bytes=$null;$state.Buffer=$null;$state.Task=$null}
    $cc02Context.Capture=$null
    'V973_PUBLICATION_TERMINAL_EVIDENCE_READY'
}catch {
    $cc02Context.Retained=$true;$cc02Context.Issue=$_.Exception.GetType().FullName
    $global:G2V973PublicationLastResult=[pscustomobject]@{State='UNKNOWN_NO_RETRY';Issue=$cc02Context.Issue;OriginalClosed=$cc02Context.OriginalClosed;OriginalTerminal=$cc02Context.Terminal;Retained=$true}
    'V973_UNKNOWN_RETAINED_NO_RETRY'
    # Global custody keeps the original, pending read tasks and failed-close
    # streams alive in the existing console. No restart or process stop occurs.
}
