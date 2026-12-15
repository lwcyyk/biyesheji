#requires -Version 5.1
# V8 binds the live Runner's continuously pinned Windows interpreter through the protected initial record.
# V7 uses authenticated process-local named lanes for ordinary observations only.
# CC02_FOUR_PHASE_R2_SOURCE_REVISION=APPROVE (source and static checks)
# Scope SHA-256: 70efde109d4c42b4e978403e8a563dfd9fa98f11b7adf4d85b22d64dd1ebdd1d
<#
V5 binds the exact prepared source ID and size, hashes in 16 KiB on one
held handle, and sends one checked native write to inherited stdout.
Source and static checks only. Runtime authorization is independent.
CC02 V4 failure-metadata-only derivative. Approved source scope 003e2defdce7a8400c7164b78a93d9758c619da8be736c8224cef9f97b6f9a0f.
User message 01a1fe1f-a31b-7112-9a35-171ba68ad709. Runtime: NOT_RUN.
Same independent reads remain per phase. Use 64 KiB chunks on the
same file handle and one MAXIMUM_ALLOWED check per allow-only DACL/token.
Reject a descriptor outside that domain before calling AccessCheck.
V2 source attribution follows.
CC02_SYNTHETIC_RUN_SOURCE_SCOPE=APPROVE
Scope SHA-256: 1b2adab979da0d755e141a04a87f184be70b5e1a7b34920c5f5398b9cc44a2bf
User message: 01a1fc5c-0968-7b90-92cc-20a88e8f1e44
Turn: 01a1fc5c-071e-7473-9299-f8f863c30840
Scheduler: paused. Runtime: NOT_RUN.
V1 attribution and scope follow.
Request SHA-256: 9bf340bd918b94e316280e1cc7f1b2af5a6c2c613d45120b728c1222ed9c7d6e
CC02_SYNTHETIC_SLOT_PROBE_SOURCE=APPROVE
CC02_SYNTHETIC_SLOT_PREPARE=UNDECIDED
User message: 01a1fc2b-f7d6-7ff1-813c-5c9531034a68
Thread: 01a199ca-5704-78e0-afe1-96435604bbd3
Turn: 01a1fc2b-f574-7571-bfa2-6271fd2b21e2
Scheduler: paused. Runtime: NOT_RUN. Static authoring only.

Future runner contract:
  ObserverBefore (ordinary), Writer (custodian), Recovery (new custodian),
  ObserverAfter (ordinary), in that order. Every invocation needs the exact
  verified source/initial hashes and a same-boot monotonic deadline from the
  independently authorized operator. The first two phases share one work
  deadline. The last two share the second deadline. Neither pair can reset
  the suite clock. Writer also needs the sealed pre-observer
  receipt hash. The last two phases need the sealed restart receipt hash.
  The actual launcher owns single-use admission, process handles, stream
  collection, cumulative accounting and the final deadlines. Parameter values
  do not by themselves authenticate approval. Use a published, protected copy
  only after separate approval. No launcher or provisioning is included here.

Record schemas (all JSON, 8192 bytes each, UTF-8, administrator custody):
  initial.json: schema=cc02-slot-initial-2, run (32 lower-hex), sourceSha,
    ownerSid, bootId (32 lower-hex, bound by the approved supervisor),
    fresh=true, priorSuites=0, folders (eight entries by keys below, each
    { id, sd }), stagingSd, publishedSd, claimSd. id=16 lower-hex volume + 32 file ID.
    sd is SHA-256 of the self-relative descriptor read through the handle.
  ordinary-before.json: exact ObserverBefore stdout, sealed after true exit.
  writer.json: exact Writer stdout, sealed after true exit.
  restart.json: schema=cc02-slot-restart-2, run, sourceSha, initialSha,
    bootId, beforeSha, writerSha, oldPid, oldCreated, oldExited,
    oldExitCode=0, originalTerminalObserved=true, suiteContinuity=true,
    stageSync=true, publishedSync=true, authoritySync=true, claimId, claimSha,
    publishedId, fixtureSha, stagingSd, publishedSd, publishedAclConfirmed,
    originalStdoutEof, originalStderrEof. The independent administrator checks the old
    process using the original process handle, verifies both receipts against
    actual effects, independently reads the objects and confirms directory
    durability under the approved scope before sealing this record. The probe
    will also verify current object bytes and identities under its own token.
  after.json: external envelope for the two separate, lossless phase receipts.
  A fresh-slot result requires sealed initial state, the pre-observer
    absence check, an intact complete-suite prefix with zero B creates, and
    present absence with the parent pinned. SYN_U has intentionally incomplete
    evidence. No case result authorizes any launch or retry.
  This mode covers process recreation in one boot only. A Windows restart
    needs independent pre/post boot-instance evidence and authority continuity
    under a separate approval. This source has no restart or cleanup action.

Names (ten maximum, relative to the fixed synthetic root; B is read-only
absence checking, and after.json is an external evidence sink):
  tool\CC02_SYNTHETIC_SLOT_QUALIFICATION_PROBE_V12.ps1
  staging\SYN_A.raw
  published\SYN_A.raw
  authority\SYN_A.claim
  authority\SYN_B.claim
  verifier\initial.json
  verifier\ordinary-before.json
  verifier\writer.json
  verifier\restart.json
  verifier\after.json

V2 candidate limits, not authorization:
  R1 one suite, four phase starts, two optional launcher starts, two
     concurrent claim opens, at most one Recovery duplicate, zero retries
     and zero OS restarts. A failure or uncertainty stops progress.
  R2 4 MiB and 1024 explicit calls including 512 KiB/128 tail reserve.
     Per-phase explicit normal upper calls 82/133/126/150. Per-phase
     cleanup upper calls 19/28/25/25, including identity/receipt closure
     and the two-worker race lifecycle. See runner for joint accounting.
     Charge calls and requested read bytes before issuing them. OS and
     CLR implicit work needs the future contract.
  R3 <=2 active diagnostics (<=3 with launcher), <=48 explicit
     handles/streams and <=256 KiB named buffers. No Job. Race uses
     two in-process runspaces; external counts include their wait handles.
  R4 Six prepared directories, zero directory/profile creates here.
  R5 256 MiB working set and 256 MiB private commit for named processes,
     respectively. External monitor required; local accounting cannot
     establish a physical peak.
  R6 512 KiB cumulative, including the protected copy, payload, pipe
     transfers and receipts. 128 KiB reserved for failure. Probe work
     writes <=16 KiB per invocation, including its stdout.
  R7 512 KiB coexistence, 64 KiB per raw diagnostic, 128 KiB for independent
     witness and failure prefix. Probe receipt capped at 8 KiB; outer
     collector must keep raw streams and meter all coexisting objects.
  R8 60 s per two-phase window plus 30 s external tail, 150 s overall.
     Approved deadlines cover launch and synchronous I/O. At timeout the
     launcher preserves unresolved processes/handles as UNKNOWN. Individual
     native calls can finish late; local checks are not a hard timeout.
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory=$true)]
    [ValidateSet('ObserverBefore','Writer','Recovery','ObserverAfter')]
    [string] $Phase,
    [Parameter(Mandatory=$true)]
    [ValidatePattern('\A[0-9a-f]{64}\z')]
    [string] $InitialSha256,
    [Parameter(Mandatory=$true)]
    [ValidatePattern('\A[0-9a-f]{64}\z')]
    [string] $SourceSha256,
    [Parameter(Mandatory=$true)]
    [ValidatePattern('\A[0-9a-f]{32}\z')]
    [string] $BootId,
    [Parameter(Mandatory=$true)]
    [long] $WorkDeadlineTicks,
    [Parameter(Mandatory=$true)]
    [long] $CleanupDeadlineTicks,
    [ValidatePattern('\A[0-9a-f]{64}\z')]
    [string] $PhaseEvidenceSha256,
    [ValidatePattern('\A[0-9a-f]{32}\z')]
    [string] $CaptureId,
    [ValidateRange(1,2147483647)]
    [int] $CaptureServerPid
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$Root = 'C:\ProgramData\G2-CC02-SlotQualification-V1'
$Image = 'C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe'
$ImageSha = 'd8f182560210d43baaf767d482ad1dc1207372522e91413b9d5e515a875e552d'
$OrdinarySid = 'S-1-5-21-3999791725-3004789629-844009965-1001'
$Names = @{
    tool = 'tool\CC02_SYNTHETIC_SLOT_QUALIFICATION_PROBE_V13.ps1'
    stage = 'staging\SYN_A.raw'
    published = 'published\SYN_A.raw'
    claim = 'authority\SYN_A.claim'
    fresh = 'authority\SYN_B.claim'
    initial = 'verifier\initial.json'
    before = 'verifier\ordinary-before.json'
    writer = 'verifier\writer.json'
    restart = 'verifier\restart.json'
    after = 'verifier\after.json'
}
$Folders = [ordered]@{
    volume = 'C:\'
    parent = 'C:\ProgramData'
    root = $Root
    tool = $Root + '\tool'
    staging = $Root + '\staging'
    published = $Root + '\published'
    authority = $Root + '\authority'
    verifier = $Root + '\verifier'
}
$Fixture = [byte[]] @(83, 89, 78, 45, 65, 33, 10)
$Utf8 = [Text.UTF8Encoding]::new($false,$true)
$script:Counts = [ordered]@{ calls=0; reads=0; writes=0; closeCalls=0; tailCalls=0; live=0; peak=0; last='initial' }
$script:Held = [Collections.Generic.List[IntPtr]]::new()
$script:Dirs = @{}
$script:ClosingIssues = [Collections.Generic.List[string]]::new()
$script:Log = [ordered]@{
    schema='cc02-slot-phase-2'; phase=$Phase; verdict='UNKNOWN'; run=$null
    initialSha=$InitialSha256; sourceSha=$SourceSha256; bootId=$BootId
    pid=$PID; created=$null; tokenSid=$null; bCreateCalls=0
    facts=[ordered]@{}; scopes='PROCESS_RECREATION_ONLY'; allowsLaunch=$false
}
$script:Denied = $false
$script:WindowVerified = $false
$stdout = [IntPtr]::Zero
$ordinaryCapture = $Phase -in @('ObserverBefore','ObserverAfter')
$lanes = [Collections.Generic.List[IDisposable]]::new()
$script:movedWorkCloses = 0
$script:PendingNativeRace = $null
$PhaseCallLimit = @{ ObserverBefore=85; Writer=128; Recovery=119; ObserverAfter=144 }[$Phase]
$PhaseTailLimit = @{ ObserverBefore=16; Writer=19; Recovery=22; ObserverAfter=22 }[$Phase]
$WorkCloseLimit = @{ ObserverBefore=3; Writer=4; Recovery=6; ObserverAfter=6 }[$Phase]

function New-ProbeFailure([string]$Code) {
    $e=[InvalidOperationException]::new('CC02_PROBE_FAILURE')
    if ($Code -cmatch '\A[A-Z][A-Z0-9_]{0,95}\z') { $e.Data['CC02Issue']=$Code }
    return $e
}

function Get-FixedFailureLabel($ErrorObject) {
    $type=$ErrorObject.GetType()
    if ($type -eq [InvalidOperationException]) { return 'INVALID_OPERATION' }
    if ($type -eq [System.Management.Automation.MethodInvocationException]) { return 'METHOD_INVOCATION' }
    if ($type -eq [System.IO.IOException]) { return 'IO_EXCEPTION' }
    if ($type -eq [System.ComponentModel.Win32Exception]) { return 'WIN32_EXCEPTION' }
    return 'UNCLASSIFIED_EXCEPTION_TYPE'
}

function Get-QuotedByteBound([string]$Text) {
    if ($Text.Length -gt 184) { throw [InvalidOperationException]::new('OUTPUT_FIELD_WIDTH') }
    $cost=2
    for ($i=0; $i -lt $Text.Length; $i++) {
        $value=[int]$Text[$i]
        if ($value -ge 32 -and $value -le 126 -and $value -ne 34 -and $value -ne 92) { $cost++ }
        else { $cost+=6 }
    }
    return $cost
}

function Get-JsonByteBound($Value,[int]$Depth,[ref]$Nodes) {
    $Nodes.Value++
    if ($Depth -gt 8 -or $Nodes.Value -gt 256) { throw [InvalidOperationException]::new('OUTPUT_TREE_LIMIT') }
    if ($null -eq $Value) { return 4 }
    if ($Value -is [string]) { return (Get-QuotedByteBound $Value) }
    if ($Value -is [bool]) { return 5 }
    if ($Value -is [int] -or $Value -is [long] -or $Value -is [uint32] -or $Value -is [uint64] -or
        $Value -is [byte] -or $Value -is [short] -or $Value -is [ushort] -or $Value -is [sbyte]) { return 21 }
    if ($Value -is [Collections.IDictionary]) {
        $cost=2
        foreach ($key in $Value.Keys) {
            if ($key -isnot [string]) { throw [InvalidOperationException]::new('OUTPUT_KEY_TYPE') }
            $cost+=2+(Get-QuotedByteBound $key)+(Get-JsonByteBound $Value[$key] ($Depth+1) $Nodes)
        }
        return $cost
    }
    if ($Value -is [array]) {
        $cost=2
        foreach ($item in $Value) { $cost+=1+(Get-JsonByteBound $item ($Depth+1) $Nodes) }
        return $cost
    }
    throw [InvalidOperationException]::new('OUTPUT_VALUE_TYPE')
}

function Get-BoundedReport {
    # Windows PowerShell 5.1 serializer. Count each non-ASCII unit as up to
    # six bytes, covering either an escape or its UTF-8 representation.
    # Check before materializing either UTF-16 JSON or UTF-8.
    try {
        $nodes=0
        $ceiling=(Get-JsonByteBound $script:Log 0 ([ref]$nodes))+1
        if ($ceiling -gt 5479 -or $script:Counts.writes+$ceiling -gt 16KB) {
            throw [InvalidOperationException]::new('OUTPUT_PREENCODING_CAPACITY')
        }
    } catch {
        $script:Log.verdict='UNKNOWN'
        $issue=$script:Log.issue
        if ($issue -isnot [string] -or $issue -cnotmatch '\A[A-Z][A-Z0-9_]{0,95}\z') { $issue='UNKNOWN' }
        return ,($Utf8.GetBytes(('{"verdict":"UNKNOWN","issue":"OUTPUT_PREENCODING_CAPACITY","originalIssue":"'+
            $issue+'","allowsLaunch":false}')+[char]10))
    }
    return ,($Utf8.GetBytes((ConvertTo-Json -InputObject $script:Log -Depth 8 -Compress)+[char]10))
}

function Require([bool] $Condition, [string] $Code) {
    if (-not $Condition) { throw (New-ProbeFailure $Code) }
}

function Fail([string] $Code) {
    $script:Denied = $true
    throw (New-ProbeFailure $Code)
}

function Use-Budget([string] $Operation, [int] $Calls = 1, [int] $Read = 0, [int] $Write = 0) {
    Require ([Diagnostics.Stopwatch]::GetTimestamp() -lt $WorkDeadlineTicks) 'WORK_WINDOW_EXPIRED'
    Require ($script:Counts.calls + $Calls -le $PhaseCallLimit) 'WORK_CALL_LIMIT'
    Require ($script:Counts.reads + $Read -le 768KB) 'WORK_READ_LIMIT'
    Require ($script:Counts.writes + $Write -le 8KB) 'WORK_WRITE_LIMIT'
    $script:Counts.calls += $Calls
    $script:Counts.reads += $Read
    $script:Counts.writes += $Write
    $script:Counts.last = $Operation
}


function Load-ScopedNative([string]$Encoded,[string]$Expected,[string]$TypeName) {
    $bytes = [Convert]::FromBase64String($Encoded)
    Require ((Hash-Bytes $bytes) -ceq $Expected) 'EMBEDDED_NATIVE_SOURCE_SHA'
    return ([Reflection.Assembly]::Load($bytes)).GetType($TypeName,$true,$false)
}

function New-NativeMethods {
    return (Load-ScopedNative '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LmRsbABDQzAyU3ludGhldGljTmF0aXZlAG1zY29ybGliAFN5c3RlbQBPYmplY3QAQWNjZXNzQ2hlY2sAQ2xvc2VIYW5kbGUAQ3JlYXRlRmlsZVcARHVwbGljYXRlVG9rZW4ARmx1c2hGaWxlQnVmZmVycwBHZXRDdXJyZW50UHJvY2VzcwBHZXRGaWxlSW5mb3JtYXRpb25CeUhhbmRsZUV4AFN5c3RlbS5UZXh0AFN0cmluZ0J1aWxkZXIAR2V0RmluYWxQYXRoTmFtZUJ5SGFuZGxlVwBHZXRLZXJuZWxPYmplY3RTZWN1cml0eQBTeXN0ZW0uQ29yZQBNaWNyb3NvZnQuV2luMzIuU2FmZUhhbmRsZXMAU2FmZVBpcGVIYW5kbGUAR2V0TmFtZWRQaXBlU2VydmVyUHJvY2Vzc0lkAEdldFByb2Nlc3NUaW1lcwBHZXRTdGRIYW5kbGUATW92ZUZpbGVFeFcATnRRdWVyeUluZm9ybWF0aW9uRmlsZQBRdWVyeUZ1bGxQcm9jZXNzSW1hZ2VOYW1lVwBSZWFkRmlsZQBTZXRTdGRIYW5kbGUAV3JpdGVGaWxlAHAwAHAxAHAyAHAzAHA0AFN5c3RlbS5SdW50aW1lLkludGVyb3BTZXJ2aWNlcwBPdXRBdHRyaWJ1dGUALmN0b3IAcDUAcDYAcDcAU3lzdGVtLlJ1bnRpbWUuQ29tcGlsZXJTZXJ2aWNlcwBDb21waWxhdGlvblJlbGF4YXRpb25zQXR0cmlidXRlAFJ1bnRpbWVDb21wYXRpYmlsaXR5QXR0cmlidXRlAENDMDJfRk9VUl9QSEFTRV9SNV9QVUJMSUNfUFJFQ09NUElMRURfUFJPQkVfQUJJX1YxAERsbEltcG9ydEF0dHJpYnV0ZQBhZHZhcGkzMi5kbGwAa2VybmVsMzIuZGxsAG50ZGxsLmRsbAAAAAMgAAAAAAAhlMhVaVPfQp5d5Pas13GhAAi3elxWGTTgiREACAgdBRgJHQUdBRAIEAgQCAQAAQgYCgAHGA4JCRgJCRgHAAMIGAgQGAMAABgIAAQIGAgdBQkIAAQJGBIJCQkKAAUIGAkdBQkQCAcAAggSDRAJDAAFCBgQChAKEAoQCgQAARgIBgADCA4OCQoABQgYHQodBQkICQAECBgJEgkQCAoABQgYHQUJEAgYBQACCAgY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' '87da227f550c94ba7b70745f798b3e55e7603a67264d46847fde0b28decafd7f' 'CC02SyntheticNative')
}

function Hold-Handle([IntPtr] $Handle) {
    $script:Held.Add($Handle)
    $script:Counts.live++
    $script:Counts.peak = [Math]::Max($script:Counts.live, $script:Counts.peak)
    Require ($script:Counts.live -le 32) 'NATIVE_HANDLE_LIMIT'
}

function Use-Tail([int] $Calls=1) {
    Require ([Diagnostics.Stopwatch]::GetTimestamp() -lt $CleanupDeadlineTicks) 'CLOSE_WINDOW_EXPIRED'
    Require ($script:Counts.tailCalls + $Calls -le ($PhaseTailLimit - $script:movedWorkCloses)) 'CLOSE_RESERVE_USED'
    $script:Counts.tailCalls += $Calls
}


function Use-CloseBudget([int] $Calls = 1, [switch] $InWork) {
    if ($InWork -and [Diagnostics.Stopwatch]::GetTimestamp() -lt $WorkDeadlineTicks -and
        $script:movedWorkCloses + $Calls -le $WorkCloseLimit -and
        $script:Counts.calls + $Calls -le $PhaseCallLimit) {
        $script:Counts.calls += $Calls
        $script:Counts.last = 'VERIFIED_WORK_CLOSE'
        $script:movedWorkCloses += $Calls
        return $true
    }
    Use-Tail $Calls
    # A known work close may be performed under the failure reserve, but the
    # caller must stop at that point after accounting and closing it once.
    return (-not [bool]$InWork)
}

function Close-Owned([IntPtr] $Handle, [switch] $InWork) {
    Require $script:Held.Contains($Handle) 'CLOSE_NOT_OWNED'
    $chargedAsPlanned = Use-CloseBudget -InWork:$InWork
    $script:Counts.closeCalls++
    # An admitted close owns the sole dispatch. A budget rejection above
    # has left the handle available for ordinary failure cleanup.
    [void]$script:Held.Remove($Handle)
    try {
        $ok = $Native::CloseHandle($Handle)
        $win = [Runtime.InteropServices.Marshal]::GetLastWin32Error()
    } catch {
        $script:ClosingIssues.Add('CLOSE_DISPATCH_UNKNOWN')
        throw
    }
    if ($ok -eq 0) {
        $script:ClosingIssues.Add("CLOSE_EFFECT_UNKNOWN_$win")
        throw [InvalidOperationException]::new("CLOSE_EFFECT_UNKNOWN_$win")
    }
    $script:Counts.live--
    Require $chargedAsPlanned 'VERIFIED_WORK_CLOSE_FALLBACK'
}

function Try-Open([string] $Path, [uint32] $Mask, [uint32] $Share, [uint32] $Disposition, [bool] $Directory) {
    $flags = [uint32]0x00200000
    if ($Directory) { $flags = [uint32]($flags -bor 0x02000000) }
    Use-Budget 'CREATE_FILE'
    $h = $Native::CreateFileW($Path,$Mask,$Share,[IntPtr]::Zero,$Disposition,$flags,[IntPtr]::Zero)
    $win = [Runtime.InteropServices.Marshal]::GetLastWin32Error()
    if ($h.ToInt64() -eq -1) { return @{ h=$h; error=$win } }
    Hold-Handle $h
    return @{ h=$h; error=0 }
}

function Require-Open($Result) {
    Require ($Result.error -eq 0 -and $Result.h.ToInt64() -ne -1) "OPEN_WIN32_$($Result.error)"
    return $Result.h
}

function Hex([byte[]] $Raw, [int] $Offset, [int] $Length) {
    return [BitConverter]::ToString($Raw,$Offset,$Length).Replace('-','').ToLowerInvariant()
}

function Hash-Bytes([byte[]] $Raw, [int] $Count = $Raw.Length) {
    $hash = [Security.Cryptography.SHA256]::Create()
    try { return (Hex ($hash.ComputeHash($Raw,0,$Count)) 0 32) }
    finally { $hash.Dispose() }
}

function Handle-Facts([IntPtr] $Handle, [string] $Path, [bool] $Directory, [hashtable] $Earlier) {
    if ($null -ne $Earlier) {
        Require (-not $Directory -and $Earlier.handle -eq $Handle -and $script:Held.Contains($Handle) -and
            [string]::Equals($Earlier.path,$Path,[StringComparison]::OrdinalIgnoreCase) -and
            $Earlier.id -cmatch '\A[0-9a-f]{48}\z') 'FILE_FACTS_ORIGINAL_HANDLE'
    }
    # Reuse the independently checked, still-held C root for fixed slot paths.
    $relativeObject = if ($Directory) {
        $Path -ine 'C:\' -and $Folders.Values -contains $Path
    } else {
        $Path.StartsWith(($Root + '\'),[StringComparison]::OrdinalIgnoreCase) -and
            $Names.Values -contains $Path.Substring($Root.Length+1)
    }
    if ($Directory -and -not $relativeObject) {
        $tag = [byte[]]::new(8)
        Use-Budget 'FILE_TAG' -Read $tag.Length
        Require ($Native::GetFileInformationByHandleEx($Handle,9,$tag,8) -ne 0) 'FILE_TAG_UNKNOWN'
        $attributes = [BitConverter]::ToUInt32($tag,0)
    } else {
        # On x64 IO_STATUS_BLOCK has two pointer-sized slots. The second holds the returned byte count.
        $io = [long[]]::new(2)
        $all = [byte[]]::new(384)
        Use-Budget 'FILE_ALL_INFORMATION' -Read ($all.Length + 16)
        $status = $Native::NtQueryInformationFile($Handle,$io,$all,$all.Length,18)
        Require ($status -eq 0 -and $io[1] -ge 100 -and $io[1] -le $all.Length) 'FILE_ALL_INFORMATION_UNKNOWN'
        $nameBytes = [BitConverter]::ToUInt32($all,96)
        Require ($nameBytes -gt 0 -and ($nameBytes -band 1) -eq 0 -and
            $nameBytes -le ($io[1] - 100) -and $all[61] -eq [int]$Directory) 'FILE_ALL_INFORMATION_UNUSABLE'
        $attributes = [BitConverter]::ToUInt32($all,32)
    }
    Require (($attributes -band 0x400) -eq 0 -and (($attributes -band 0x10) -ne 0) -eq $Directory) 'OBJECT_KIND_OR_REPARSE'
    $fileId = if ($null -ne $Earlier) {
        $Earlier.id
    } else {
        $id = [byte[]]::new(24)
        Use-Budget 'FILE_ID' -Read $id.Length
        Require ($Native::GetFileInformationByHandleEx($Handle,18,$id,24) -ne 0) 'FILE_ID_UNKNOWN'
        Hex $id 0 24
    }
    $result = @{ id=$fileId }
    if (-not $Directory) {
        $result.handle = $Handle
        $result.path = $Path
    }
    if ($relativeObject) {
        Require ($script:Dirs.ContainsKey('volume') -and $script:Held.Contains($script:Dirs.volume.handle) -and
            $Path.StartsWith('C:\',[StringComparison]::OrdinalIgnoreCase)) 'HANDLE_VOLUME_ANCHOR'
        $relative=[Text.Encoding]::Unicode.GetString($all,100,[int]$nameBytes)
        Require ($all[60] -eq 0 -and $result.id.Substring(0,16) -ceq $script:Dirs.volume.id.Substring(0,16) -and
            [string]::Equals($relative,$Path.Substring(2),[StringComparison]::OrdinalIgnoreCase)) 'HANDLE_VOLUME_NAME_MISMATCH'
    } else {
        $resolved = [Text.StringBuilder]::new(512)
        Use-Budget 'FINAL_FILENAME' -Read 1024
        $count = $Native::GetFinalPathNameByHandleW($Handle,$resolved,512,0)
        Require ($count -gt 0 -and $count -lt 512 -and
            [string]::Equals($resolved.ToString(),('\\?\' + $Path),[StringComparison]::OrdinalIgnoreCase)) 'HANDLE_PATH_MISMATCH'
    }
    if (-not $Directory) {
        $result.links = [BitConverter]::ToUInt32($all,56)
        Require ($result.links -gt 0 -and ($Path -ieq $Image -or $result.links -eq 1) -and
            $all[60] -eq 0) 'FILE_LINK_OR_DELETE_PENDING'
        $result.size = [BitConverter]::ToInt64($all,48)
    }
    return $result
}

function Get-Descriptor([IntPtr] $Handle, [int] $Capacity = 4096) {
    $bytes = [byte[]]::new($Capacity)
    $actual = 0
    Use-Budget 'GET_SECURITY' -Read $bytes.Length
    Require ($Native::GetKernelObjectSecurity($Handle,7,$bytes,$bytes.Length,[ref]$actual) -ne 0 -and
        $actual -gt 0 -and $actual -le $bytes.Length) 'DESCRIPTOR_UNKNOWN'
    $acl = [Security.AccessControl.RawSecurityDescriptor]::new($bytes,0)
    Require ($null -ne $acl.Owner -and $null -ne $acl.DiscretionaryAcl) 'DESCRIPTOR_UNUSABLE'
    return @{ bytes=$bytes; sha=(Hash-Bytes $bytes $actual); owner=$acl.Owner.Value
        protected=(($acl.ControlFlags -band [Security.AccessControl.ControlFlags]::DiscretionaryAclProtected) -ne 0) }
}

function Check-AccessDenied($Descriptor, [uint32[]] $Masks) {
    # All masks are concrete file rights. On an ordinary, allow-only DACL,
    # membership in the maximum granted mask replaces separate checks.
    # Preserve fail-closed behavior on conditional, deny or other ACEs.
    $sd = [Security.AccessControl.RawSecurityDescriptor]::new($Descriptor.bytes,0)
    Require ($null -ne $sd.DiscretionaryAcl -and $sd.DiscretionaryAcl.Count -gt 0) 'ACCESS_MASK_DACL_DOMAIN'
    foreach ($ace in $sd.DiscretionaryAcl) {
        Require ($ace -is [Security.AccessControl.CommonAce] -and -not $ace.IsCallback -and
            $ace.AceQualifier -eq [Security.AccessControl.AceQualifier]::AccessAllowed) 'ACCESS_MASK_DACL_DOMAIN'
    }
    $mapping = [byte[]] @(0x89,0,0x12,0, 0x16,1,0x12,0, 0xA0,0,0x12,0, 0xFF,1,0x1F,0)
    $capacity = if ($ordinaryCapture) { 128 } else { 1024 }
    $privileges = [byte[]]::new($capacity)
    $length = $privileges.Length
    $granted = 0
    $access = 0
    Use-Budget 'ACCESS_CHECK_MAXIMUM_ALLOWED' -Read $privileges.Length
    Require ($Native::AccessCheck($Descriptor.bytes,$script:Token,0x02000000,$mapping,$privileges,
        [ref]$length,[ref]$granted,[ref]$access) -ne 0) 'ACCESS_CHECK_UNKNOWN'
    Require ($access -ne 0 -or $granted -eq 0) 'ACCESS_MASK_UNCONFIRMED'
    $grantedMask = [BitConverter]::ToUInt32([BitConverter]::GetBytes([int]$granted),0)
    foreach ($mask in $Masks) {
        Require ($mask -ne 0 -and (($mask -band ($mask - 1)) -eq 0)) 'ACCESS_MASK_NOT_SINGLE_RIGHT'
        if (($grantedMask -band $mask) -ne 0) { Fail "UNEXPECTED_EFFECTIVE_ACCESS_$mask" }
    }
}
function Read-Object([string] $Path, [int] $Limit, [long] $ExpectedLength = -1,
    [switch] $WithDescriptor, [string] $PinnedSourceId, [int] $DescriptorCapacity = 4096,
    [switch] $CloseInWork) {
    $sourceOnly = -not [string]::IsNullOrEmpty($PinnedSourceId)
    $complete = $false
    $h = Require-Open (Try-Open $Path 0x20081 1 3 $false)
    try {
        $facts = Handle-Facts $h $Path $false
        Require ($facts.size -ge 0 -and $facts.size -le $Limit -and
            ($ExpectedLength -lt 0 -or $facts.size -eq $ExpectedLength)) 'CONTENT_LENGTH_OUT_OF_SCOPE'
        if ($sourceOnly) {
            Require ($facts.id -ceq $PinnedSourceId -and
                $facts.id.Substring(0,16) -ceq $script:Dirs.tool.id.Substring(0,16)) 'PROTECTED_SOURCE_ID'
        }
        $sha = [Security.Cryptography.SHA256]::Create()
        try {
            $data = $null
            if (-not $sourceOnly -and $Limit -le 64KB) { $data = [byte[]]::new([int]$facts.size) }
            $chunk = if ($sourceOnly) { 16KB } else { 64KB }
            $buf = [byte[]]::new([int][Math]::Min($chunk,[Math]::Max(1,$facts.size)))
            $offset = 0
            while ($offset -lt $facts.size) {
                $ask = [int][Math]::Min($buf.Length,$facts.size-$offset)
                $got = 0
                Use-Budget 'READ_FILE' -Read $ask
                Require ($Native::ReadFile($h,$buf,$ask,[ref]$got,[IntPtr]::Zero) -ne 0 -and $got -eq $ask) 'READ_UNKNOWN_OR_SHORT'
                [void]$sha.TransformBlock($buf,0,$got,$buf,0)
                if ($null -ne $data) { [Array]::Copy($buf,0,$data,$offset,$got) }
                $offset += $got
            }
            [void]$sha.TransformFinalBlock([byte[]]::new(0),0,0)
            $facts.sha = Hex $sha.Hash 0 32
            $facts.data = $data
        } finally { $sha.Dispose() }
        if ($sourceOnly) {
            # Read-only sharing excludes writes and deletion throughout. The
            # closing observation still uses this exact native handle.
            $end = Handle-Facts $h $Path $false $facts
            Require ($end.id -ceq $facts.id -and $end.size -eq $facts.size) 'PROTECTED_SOURCE_END_CHANGED'
        }
        if ($WithDescriptor) { $facts.sd = Get-Descriptor $h $DescriptorCapacity }
        $complete = $true
        return $facts
    } finally { Close-Owned $h -InWork:($complete -and $CloseInWork) }
}

function Fixture-Path([string] $Name) {
    Require ($Names.ContainsKey($Name)) 'UNLISTED_PATH'
    return $Root + '\' + $Names[$Name]
}

function Read-AdminRecord([string] $Name, [string] $ExpectedSha, [switch] $CloseInWork) {
    $item = Read-Object (Fixture-Path $Name) 8192 -WithDescriptor -CloseInWork:$CloseInWork
    Require ($item.sha -ceq $ExpectedSha -and $item.sd.protected -and
        $item.sd.owner -in @('S-1-5-18','S-1-5-32-544')) 'ADMIN_RECORD_PROVENANCE'
    Check-AccessDenied $item.sd @(0x2,0x4,0x10000,0x40000,0x80000)
    Require ($item.data.Length -gt 0) 'EMPTY_ADMIN_RECORD'
    return (ConvertFrom-Json -InputObject ($Utf8.GetString($item.data)) -ErrorAction Stop)
}

function Observe-Absent([string] $Name) {
    $r = Try-Open (Fixture-Path $Name) 0x80 7 3 $false
    if ($r.error -eq 0) { Close-Owned $r.h }
    return ($r.error -eq 2)
}

function Write-AndFlush([IntPtr] $H, [byte[]] $Raw) {
    $written = 0
    Use-Budget 'WRITE_NEW_LEAF' -Write $Raw.Length
    Require ($Native::WriteFile($H,$Raw,$Raw.Length,[ref]$written,[IntPtr]::Zero) -ne 0 -and
        $written -eq $Raw.Length) 'WRITE_EFFECT_UNKNOWN'
    Use-Budget 'FLUSH_NEW_LEAF'
    Require ($Native::FlushFileBuffers($H) -ne 0) 'FLUSH_EFFECT_UNKNOWN'
}


function Race-ClaimOpen([string] $Path) {
    Require ([string]::Equals($Path,(Fixture-Path 'claim'),[StringComparison]::OrdinalIgnoreCase)) 'NATIVE_RACE_FIXED_LEAF'
    Use-Budget 'TWO_CONCURRENT_CREATE_NEW' -Calls 2
    # One barrier, two thread creations, starts, arrivals and joins, and one barrier release.
    Use-Budget 'RACE_LIFECYCLE_ADMISSION' -Calls 10
    $type = Load-ScopedNative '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AQBaAAAAAAAEAAAAAAAAAAAAAAABAGMAAAAAAAMAAgAEAAIABQACAAAAAAAAPE1vZHVsZT4AQ0MwMl9GT1VSX1BIQVNFX1I1X1BVQkxJQ19QUkVDT01QSUxFRF9SQUNFX1YxLmRsbABBdHRlbXB0AENDMDJQdWJsaWNSYWNlAFJlc3VsdABtc2NvcmxpYgBTeXN0ZW0AT2JqZWN0AENyZWF0ZUZpbGUAcmVzdWx0cwBTeXN0ZW0uVGhyZWFkaW5nAFRocmVhZAB3b3JrZXJzAEJhcnJpZXIAZ2F0ZQBzdGFydGVkAGdldF9EcmFpbmVkAHNldF9EcmFpbmVkAGdldF9JbldpbmRvdwBzZXRfSW5XaW5kb3cAZ2V0X0ZpcnN0AGdldF9TZWNvbmQATWlsbGlzAFN1Ym1pdABPbmNlAC5jdG9yADxEcmFpbmVkPmtfX0JhY2tpbmdGaWVsZAA8SW5XaW5kb3c+a19fQmFja2luZ0ZpZWxkAERyYWluZWQASW5XaW5kb3cARmlyc3QAU2Vjb25kAGdldF9Jc3N1ZWQAc2V0X0lzc3VlZABnZXRfT3JpZ2luYWwAc2V0X09yaWdpbmFsAGdldF9FcnJvcgBzZXRfRXJyb3IAPElzc3VlZD5rX19CYWNraW5nRmllbGQAPE9yaWdpbmFsPmtfX0JhY2tpbmdGaWVsZAA8RXJyb3I+a19fQmFja2luZ0ZpZWxkAElzc3VlZABPcmlnaW5hbABFcnJvcgBwYXRoAGFjY2VzcwBzaGFyaW5nAGF0dHJpYnV0ZXMAY3JlYXRlAGZsYWdzAHRlbXBsYXRlAHZhbHVlAGRlYWRsaW5lAHRhcmdldAByZXN1bHQAU3lzdGVtLlJ1bnRpbWUuQ29tcGlsZXJTZXJ2aWNlcwBDb21waWxhdGlvblJlbGF4YXRpb25zQXR0cmlidXRlAFJ1bnRpbWVDb21wYXRpYmlsaXR5QXR0cmlidXRlAENDMDJfRk9VUl9QSEFTRV9SNV9QVUJMSUNfUFJFQ09NUElMRURfUkFDRV9WMQBTeXN0ZW0uUnVudGltZS5JbnRlcm9wU2VydmljZXMARGxsSW1wb3J0QXR0cmlidXRlAGtlcm5lbDMyLmRsbABDcmVhdGVGaWxlVwBDb21waWxlckdlbmVyYXRlZEF0dHJpYnV0ZQBTeXN0ZW0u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cgBzAGkAbwBuAAAAMAAuADAALgAwAC4AMAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAgAAAMAAAAUD8AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA' '7422eaab0723bf302cc28314efcabcbe13c40be85be1b6722bdf765f10b28776' 'CC02PublicRace.Attempt'
    $prior = [Activator]::CreateInstance($type)
    $script:PendingNativeRace = $prior
    try {
        $prior.Once($Path,$WorkDeadlineTicks)
    } finally {
        if (-not $prior.Drained) {
            $script:ClosingIssues.Add('RACE_WORKER_EFFECT_OR_OWNERSHIP_UNKNOWN')
        }
    }
    Require $prior.Drained 'RACE_COMPLETION_UNKNOWN'
    $results = @(foreach ($slot in @($prior.First,$prior.Second)) {
        $h = $slot.Original
        if ($h.ToInt64() -ne -1) { Hold-Handle $h }
        @{ issued=$slot.Issued; h=$h; error=$slot.Error }
    })
    $script:PendingNativeRace = $null
    Require ($prior.InWindow -and $results.Count -eq 2) 'RACE_COMPLETION_UNKNOWN'
    Require ($results[0].issued -and $results[1].issued) 'RACE_ISSUE_UNKNOWN'
    return $results
}

function Same-Run($Record, [string] $Schema) {
    Require ($Record.schema -ceq $Schema -and $Record.run -ceq $Plan.run -and
        $Record.sourceSha -ceq $SourceSha256) 'RECEIPT_SCOPE_MISMATCH'
}

function Classify-Slot([bool] $CommittedAndMatched, [bool] $FreshAndAbsent) {
    if ($CommittedAndMatched -and -not $FreshAndAbsent) { return 'CONSUMED' }
    if ($FreshAndAbsent -and -not $CommittedAndMatched) { return 'NOT_CONSUMED' }
    return 'UNKNOWN'
}

function Confirm-True($Value) {
    return ($Value -is [bool] -and $Value)
}

function Confirm-Fresh($Before) {
    Same-Run $Before 'cc02-slot-phase-2'
    Require ($Before.phase -ceq 'ObserverBefore' -and $Before.verdict -ceq 'PASS' -and
        $Before.tokenSid -ceq $OrdinarySid -and $Before.initialSha -ceq $InitialSha256 -and
        $Before.bootId -ceq $BootId -and (Confirm-True $Before.facts.directoryRightsDenied) -and
        (Confirm-True $Before.facts.aAbsent) -and (Confirm-True $Before.facts.bAbsent) -and
        $Before.bCreateCalls -eq 0) 'FRESHNESS_RECEIPT_INCOMPLETE'
}

function Confirm-Leaf($File, [string] $Id, [string] $Digest, [string] $Descriptor) {
    Require ($File.id -ceq $Id -and $File.sha -ceq $Digest -and $File.sd.sha -ceq $Descriptor) 'LEAF_ID_BYTES_OR_DACL_MISMATCH'
}

function Probe-OrdinaryLeaf([string] $Name, $Observed) {
    $path = Fixture-Path $Name
    # Keep the leaf pinned without denying writers by sharing mode. Query
    # delete access through AccessCheck so the held handle cannot mask a grant
    # as ERROR_SHARING_VIOLATION. Trial writes only acquire an existing handle.
    $pin = Require-Open (Try-Open $path 0x20080 3 3 $false)
    try {
        $first = Handle-Facts $pin $path $false
        Require ($first.id -ceq $Observed.id) 'DENIAL_TARGET_CHANGED'
        $sd = Get-Descriptor $pin 320
        Require ($sd.sha -ceq $Observed.sd.sha) 'DENIAL_DESCRIPTOR_CHANGED'
        Check-AccessDenied $sd @(0x2,0x4,0x10000,0x40000,0x80000)
        foreach ($mask in @(0x2,0x4,0x40000,0x80000)) {
            $q = Try-Open $path $mask 7 3 $false
            if ($q.error -eq 0) {
                Close-Owned $q.h
                Fail "ORDINARY_LEAF_UNEXPECTED_ACCESS_$mask"
            }
            $script:Log.facts["$Name-mask-$mask"] = $q.error
            Require ($q.error -eq 5) "ORDINARY_DENIAL_NOT_OBSERVED_$($q.error)"
        }
        Require ((Handle-Facts $pin $path $false $first).id -ceq $Observed.id) 'DENIAL_TARGET_CHANGED'
    } finally { Close-Owned $pin }
}

try {
    $frequency = [Diagnostics.Stopwatch]::Frequency
    $now = [Diagnostics.Stopwatch]::GetTimestamp()
    Require ($WorkDeadlineTicks -gt $now -and $WorkDeadlineTicks - $now -le 60 * $frequency -and
        $CleanupDeadlineTicks -ge $WorkDeadlineTicks -and
        $CleanupDeadlineTicks - $WorkDeadlineTicks -le 30 * $frequency) 'UNAPPROVED_TIME_WINDOW'
    $script:WindowVerified = $true
    Require ([Environment]::Is64BitProcess -and $PSVersionTable.PSVersion.Major -eq 5 -and
        $PSVersionTable.PSVersion.Minor -ge 1) 'UNEXPECTED_INTERPRETER'
    Require ([string]::Equals($PSCommandPath,(Fixture-Path 'tool'),[StringComparison]::OrdinalIgnoreCase)) 'PROTECTED_SCRIPT_PATH_REQUIRED'
    $Native = New-NativeMethods
    $namedCapture = $PSBoundParameters.ContainsKey('CaptureId') -and $PSBoundParameters.ContainsKey('CaptureServerPid')
    if ($ordinaryCapture) {
        Require $namedCapture 'ORDINARY_CAPTURE_BINDING_REQUIRED'
        for ($index=1; $index -le 2; $index++) {
            $left=$WorkDeadlineTicks-[Diagnostics.Stopwatch]::GetTimestamp()
            Require ($left -gt 0) 'CAPTURE_CONNECT_DEADLINE'
            $wait=[int][Math]::Min(4500,[Math]::Max(1,$left*1000/$frequency))
            Use-Budget 'CREATE_CAPTURE_CLIENT'
            $pipe=[IO.Pipes.NamedPipeClientStream]::new('.',("cc02-slot-$CaptureId-$Phase-$index"),[IO.Pipes.PipeDirection]::Out)
            $lanes.Add($pipe)
            Use-Budget 'ATTACH_CAPTURE_LANE'
            $pipe.Connect($wait)
            $server=[uint32]0
            Use-Budget 'VERIFY_CAPTURE_SERVER' -Read 4
            Require ($Native::GetNamedPipeServerProcessId($pipe.SafePipeHandle,[ref]$server) -ne 0 -and
                $server -eq $CaptureServerPid) 'CAPTURE_SERVER_IDENTITY'
            $raw=$pipe.SafePipeHandle.DangerousGetHandle()
            $standard=-10-$index
            Use-Budget 'BIND_NATIVE_CAPTURE_LANE'
            Require ($Native::SetStdHandle($standard,$raw) -ne 0) 'CAPTURE_HANDLE_SET'
            Use-Budget 'READ_BOUND_NATIVE_HANDLE'
            Require ($Native::GetStdHandle($standard) -eq $raw) 'CAPTURE_HANDLE_READBACK'
        }
    } else {
        Require (-not $PSBoundParameters.ContainsKey('CaptureId') -and
            -not $PSBoundParameters.ContainsKey('CaptureServerPid')) 'CUSTODY_STREAM_SCOPE'
    }
    Use-Budget 'GET_INHERITED_STDOUT'
    $stdout = $Native::GetStdHandle(-11)
    Require ($stdout -ne [IntPtr]::Zero -and $stdout -ne [IntPtr](-1)) 'INHERITED_STDOUT_MISSING'
    Use-Budget 'CURRENT_IDENTITY' -Read 512
    $identity = [Security.Principal.WindowsIdentity]::GetCurrent()
    try {
        $principal = [Security.Principal.WindowsPrincipal]::new($identity)
        Require (-not $principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator) -and
            -not $identity.IsSystem -and $identity.ImpersonationLevel -eq
            [Security.Principal.TokenImpersonationLevel]::None) 'STANDARD_PRIMARY_TOKEN_REQUIRED'
        $script:Log.tokenSid = $identity.User.Value
        $account = $identity.Name
        $script:Token = [IntPtr]::Zero
        Use-Budget 'DUPLICATE_QUERY_TOKEN'
        Require ($Native::DuplicateToken($identity.Token,2,[ref]$script:Token) -ne 0) 'DUPLICATE_TOKEN_UNKNOWN'
        Hold-Handle $script:Token
    } finally { Use-Tail; $identity.Dispose() }

    Use-Budget 'SELF_PROCESS_HANDLE'
    $self = $Native::GetCurrentProcess()
    $created = [long]0
    $exited = [long]0
    $kernel = [long]0
    $user = [long]0
    Use-Budget 'SELF_PROCESS_TIMES' -Read 32
    Require ($Native::GetProcessTimes($self,[ref]$created,[ref]$exited,[ref]$kernel,[ref]$user) -ne 0 -and
        $created -gt 0) 'SELF_PROCESS_TIME_UNKNOWN'
    $script:Log.created = [string]$created
    $imageName = [Text.StringBuilder]::new(512)
    $size = 512
    Use-Budget 'SELF_PROCESS_IMAGE' -Read 1024
    Require ($Native::QueryFullProcessImageNameW($self,0,$imageName,[ref]$size) -ne 0 -and
        [string]::Equals($imageName.ToString(),$Image,[StringComparison]::OrdinalIgnoreCase)) 'WRONG_MAPPED_IMAGE'

    foreach ($entry in $Folders.GetEnumerator()) {
        $h = Require-Open (Try-Open $entry.Value 0x20080 3 3 $true)
        $facts = Handle-Facts $h $entry.Value $true
        $script:Dirs[$entry.Key] = @{ handle=$h; id=$facts.id; sd=(Get-Descriptor $h 320) }
    }
    $Plan = Read-AdminRecord 'initial' $InitialSha256 -CloseInWork
    Require ($Plan.imageFileId -ceq 'b15eeaec8deaec5e325c2200000001000000000000000000' -and
        $Plan.imageSha256 -ceq $ImageSha -and $Plan.imageLength -eq 495616) 'INTERPRETER_PIN_ABSENT'
    $observedImage = Require-Open (Try-Open $Image 0x80 1 3 $false)
    $imageObserved = $false
    try {
        $interpreter = Handle-Facts $observedImage $Image $false
        Require ($interpreter.id -ceq $Plan.imageFileId -and $interpreter.size -eq $Plan.imageLength) 'INTERPRETER_PIN_MISMATCH'
        $imageObserved = $true
    } finally { Close-Owned $observedImage -InWork:$imageObserved }
    Require ($Plan.schema -ceq 'cc02-slot-initial-2' -and $Plan.sourceSha -ceq $SourceSha256 -and
        $Plan.bootId -ceq $BootId -and $Plan.run -cmatch '\A[0-9a-f]{32}\z' -and
        $Plan.priorSuites -eq 0 -and (Confirm-True $Plan.fresh) -and
        $Plan.ownerSid -match '\AS-1-5-21-(?:[0-9]+-){3}[0-9]+\z' -and
        $Plan.ownerSid -cne $OrdinarySid) 'INITIAL_SCOPE_OR_FRESHNESS'
    Require ($Plan.stagingSd -cmatch '\A[0-9a-f]{64}\z' -and $Plan.publishedSd -cmatch '\A[0-9a-f]{64}\z' -and
        $Plan.claimSd -cmatch '\A[0-9a-f]{64}\z' -and $Plan.stagingSd -cne $Plan.publishedSd) 'PUBLICATION_DESCRIPTOR_PINS'
    $script:Log.run = $Plan.run
    $ordinary = $Phase -in @('ObserverBefore','ObserverAfter')
    if ($ordinary) {
        Require ($script:Log.tokenSid -ceq $OrdinarySid) 'WRONG_ORDINARY_TOKEN'
    } else {
        Require ($script:Log.tokenSid -ceq $Plan.ownerSid -and
            $account -ieq ([Environment]::MachineName + '\G2CC02SlotV1')) 'WRONG_CUSTODIAN_TOKEN'
    }

    foreach ($entry in $Folders.GetEnumerator()) {
        $dir = $script:Dirs[$entry.Key]
        $pin = $Plan.folders.($entry.Key)
        Require ($dir.id -ceq $pin.id -and $dir.sd.sha -ceq $pin.sd) 'FOLDER_ID_OR_DACL_MISMATCH'
        Require ($dir.id.Substring(0,16) -ceq $script:Dirs.root.id.Substring(0,16)) 'VOLUME_MISMATCH'
        if ($entry.Key -notin @('volume','parent')) {
            Require ($dir.sd.protected -and $dir.sd.owner -in @('S-1-5-18','S-1-5-32-544')) 'ROOT_OR_SUBDIRECTORY_UNPROTECTED'
        }
    }
    Check-AccessDenied $script:Dirs.verifier.sd @(0x2,0x4,0x40,0x10000,0x40000,0x80000)
    if ($ordinary) {
        foreach ($name in @('volume','parent','root','tool','staging','published','authority')) {
            $masks = @(0x40,0x10000,0x40000,0x80000)
            if ($name -notin @('volume','parent')) { $masks += @(0x2,0x4) }
            Check-AccessDenied $script:Dirs[$name].sd $masks
        }
        $script:Log.facts.directoryRightsDenied = $true
    }
    Require ($Plan.sourceFileId -cmatch '\A[0-9a-f]{48}\z' -and
        ($Plan.sourceLength -is [int] -or $Plan.sourceLength -is [long]) -and
        $Plan.sourceLength -ge 40427 -and $Plan.sourceLength -le 64KB) 'PROTECTED_SOURCE_PIN_MISSING'
    $source = Read-Object (Fixture-Path 'tool') 64KB $Plan.sourceLength -PinnedSourceId $Plan.sourceFileId -CloseInWork
    Require ($source.sha -ceq $SourceSha256) 'PROTECTED_SOURCE_DIGEST_MISMATCH'
    $source=$null

    $fixtureSha = Hash-Bytes $Fixture
    $claimRaw = [Text.Encoding]::ASCII.GetBytes("CC02-SLOT-V1 CLAIM $($Plan.run)" + [char]10)
    $claimSha = Hash-Bytes $claimRaw
    switch ($Phase) {
        'ObserverBefore' {
            $script:Log.facts.aAbsent = Observe-Absent 'claim'
            $script:Log.facts.bAbsent = Observe-Absent 'fresh'
            Require ($script:Log.facts.aAbsent -and $script:Log.facts.bAbsent) 'INITIAL_ABSENCE_NOT_PROVED'
        }

        'Writer' {
            Require ($PhaseEvidenceSha256 -cmatch '\A[0-9a-f]{64}\z') 'PRE_OBSERVER_PIN_MISSING'
            Confirm-Fresh (Read-AdminRecord 'before' $PhaseEvidenceSha256 -CloseInWork)
            $script:Log.facts.beforeSha = $PhaseEvidenceSha256
            Require ((Observe-Absent 'stage') -and (Observe-Absent 'published') -and
                (Observe-Absent 'claim') -and (Observe-Absent 'fresh')) 'PROTECTED_TARGETS_NOT_FRESH'
            $stagePath = Fixture-Path 'stage'
            $publishedPath = Fixture-Path 'published'
            $stageHandle = Require-Open (Try-Open $stagePath 0x40020080 0 1 $false)
            try {
                $beforeMove = Handle-Facts $stageHandle $stagePath $false
                Require ($beforeMove.id.Substring(0,16) -ceq $script:Dirs.published.id.Substring(0,16) -and
                    (Get-Descriptor $stageHandle 320).sha -ceq $Plan.stagingSd) 'STAGING_VOLUME_OR_DACL'
                $script:Log.facts.stageId = $beforeMove.id
                Write-AndFlush $stageHandle $Fixture
                $script:Log.facts.stageFlush = $true
            } finally { Close-Owned $stageHandle }
            $script:Log.facts.stageWriteHandleClosed = $true
            Use-Budget 'MOVEFILEEX_SAME_VOLUME_NO_REPLACE'
            $moved = $Native::MoveFileExW($stagePath,$publishedPath,8)
            $moveError = [Runtime.InteropServices.Marshal]::GetLastWin32Error()
            $script:Log.facts.moveWin32 = if ($moved -ne 0) { 0 } else { $moveError }
            Require ($moved -ne 0 -and (Observe-Absent 'stage')) 'PUBLISH_NOT_CONFIRMED'
            $published = Read-Object $publishedPath 7 7 -WithDescriptor -DescriptorCapacity 320
            # Rename must preserve the private staging descriptor. The
            # administrator authorizes public reading only after termination.
            Confirm-Leaf $published $beforeMove.id $fixtureSha $Plan.stagingSd
            $script:Log.facts.pendingPublishSd = $published.sd.sha
            $script:Log.facts.publishedId = $published.id
            $script:Log.facts.fixtureSha = $published.sha

            $claimPath = Fixture-Path 'claim'
            $race = @(Race-ClaimOpen $claimPath)
            $script:Log.facts.raceCodes = @($race | ForEach-Object { $_.error })
            $winners = @($race | Where-Object { $_.error -eq 0 })
            $losers = @($race | Where-Object { $_.error -in @(80,183) })
            if ($race.Count -eq 2 -and $winners.Count -eq 2) { Fail 'TWO_EXCLUSIVE_WINNERS' }
            Require ($race.Count -eq 2 -and $winners.Count -eq 1 -and $losers.Count -eq 1) 'EXCLUSIVE_COMPETITION_UNCONFIRMED'
            $winner = $winners[0].h
            try {
                $claim = Handle-Facts $winner $claimPath $false
                Require ($claim.id.Substring(0,16) -ceq $script:Dirs.authority.id.Substring(0,16) -and
                    (Get-Descriptor $winner 320).sha -ceq $Plan.claimSd) 'CLAIM_VOLUME_OR_DACL'
                $script:Log.facts.claimId = $claim.id
                Write-AndFlush $winner $claimRaw
                $script:Log.facts.claimFlush = $true
            } finally { Close-Owned $winner }
            $readback = Read-Object $claimPath $claimRaw.Length $claimRaw.Length -WithDescriptor -DescriptorCapacity 320
            Confirm-Leaf $readback $claim.id $claimSha $Plan.claimSd
            $script:Log.facts.claimSha = $readback.sha
            # The independent custodian-of-evidence confirms directory syncs
            # and actual process exit before sealing restart.json.
            $script:Log.facts.directorySyncRequiresSeal = $true
        }

        default {
            Require ($PhaseEvidenceSha256 -cmatch '\A[0-9a-f]{64}\z') 'RESTART_PIN_MISSING'
            $rest = Read-AdminRecord 'restart' $PhaseEvidenceSha256 -CloseInWork
            Same-Run $rest 'cc02-slot-restart-2'
            Require ($rest.initialSha -ceq $InitialSha256 -and $rest.bootId -ceq $BootId -and
                (Confirm-True $rest.originalTerminalObserved) -and $rest.oldExitCode -eq 0 -and
                (Confirm-True $rest.suiteContinuity) -and (Confirm-True $rest.stageSync) -and
                (Confirm-True $rest.publishedSync) -and (Confirm-True $rest.authoritySync) -and
                (Confirm-True $rest.originalStdoutEof) -and (Confirm-True $rest.originalStderrEof) -and
                (Confirm-True $rest.publishedAclConfirmed) -and $rest.stagingSd -ceq $Plan.stagingSd -and
                $rest.publishedSd -ceq $Plan.publishedSd -and
                $rest.beforeSha -cmatch '\A[0-9a-f]{64}\z' -and $rest.writerSha -cmatch '\A[0-9a-f]{64}\z') 'RESTART_SEAL_INCOMPLETE'
            Confirm-Fresh (Read-AdminRecord 'before' $rest.beforeSha -CloseInWork)
            $old = Read-AdminRecord 'writer' $rest.writerSha -CloseInWork
            Same-Run $old 'cc02-slot-phase-2'
            $confirmedRace = @($old.facts.raceCodes)
            Require ($confirmedRace.Count -eq 2 -and
                @($confirmedRace | Where-Object { $_ -eq 0 }).Count -eq 1 -and
                @($confirmedRace | Where-Object { $_ -in @(80,183) }).Count -eq 1) 'WRITER_RACE_RECEIPT_MISMATCH'
            Require ($old.phase -ceq 'Writer' -and $old.verdict -ceq 'PASS' -and
                $old.initialSha -ceq $InitialSha256 -and $old.bootId -ceq $BootId -and
                $old.tokenSid -ceq $Plan.ownerSid -and $old.pid -eq $rest.oldPid -and
                $old.created -ceq $rest.oldCreated -and $old.facts.beforeSha -ceq $rest.beforeSha -and
                $old.bCreateCalls -eq 0 -and $old.facts.moveWin32 -eq 0 -and
                (Confirm-True $old.facts.stageFlush) -and (Confirm-True $old.facts.stageWriteHandleClosed) -and
                (Confirm-True $old.facts.claimFlush) -and
                $old.facts.publishedId -ceq $rest.publishedId -and $old.facts.stageId -ceq $rest.publishedId -and
                $old.facts.claimId -ceq $rest.claimId -and $old.facts.claimSha -ceq $rest.claimSha -and
                $old.facts.fixtureSha -ceq $rest.fixtureSha -and
                $old.facts.pendingPublishSd -ceq $rest.stagingSd) 'WRITER_RECEIPT_MISMATCH'
            Require (([long]$rest.oldCreated) -gt 0 -and ([long]$rest.oldExited) -ge ([long]$rest.oldCreated) -and
                $created -gt ([long]$rest.oldExited)) 'NEW_PROCESS_NOT_PROVED'
            $script:Log.facts.oldPid = $rest.oldPid
            $script:Log.facts.oldCreated = $rest.oldCreated
            $script:Log.facts.originalTerminalSealed = $true
            $script:Log.facts.a = 'UNKNOWN'
            $script:Log.facts.b = 'UNKNOWN'
            $script:Log.facts.simulatedU = Classify-Slot $false $false

            $readPub = Read-Object (Fixture-Path 'published') 7 7 -WithDescriptor -DescriptorCapacity 320
            Confirm-Leaf $readPub $rest.publishedId $fixtureSha $Plan.publishedSd
            Require ($rest.claimSha -ceq $claimSha -and $rest.fixtureSha -ceq $fixtureSha -and
                (Observe-Absent 'stage')) 'RECOVERY_SEALED_FACTS_MISMATCH'
            $readClaim = Read-Object (Fixture-Path 'claim') $claimRaw.Length $claimRaw.Length -WithDescriptor -DescriptorCapacity 320
            Confirm-Leaf $readClaim $rest.claimId $claimSha $Plan.claimSd
            if ($ordinary) {
                Probe-OrdinaryLeaf 'published' $readPub
                Probe-OrdinaryLeaf 'claim' $readClaim
            } else {
                # Pin the confirmed claim so the duplicate trial cannot reach a
                # different or now-missing leaf. CREATE_NEW requests no write body.
                $claimPath = Fixture-Path 'claim'
                $pin = Require-Open (Try-Open $claimPath 0x80 3 3 $false)
                try {
                    Require ((Handle-Facts $pin $claimPath $false).id -ceq $rest.claimId) 'DUPLICATE_PIN_CHANGED'
                    $dup = Try-Open $claimPath 0x40020080 0 1 $false
                    $script:Log.facts.duplicateWin32 = $dup.error
                    if ($dup.error -eq 0) { Close-Owned $dup.h; Fail 'DUPLICATE_CREATED' }
                    Require ($dup.error -in @(80,183)) 'DUPLICATE_NOT_CONFIRMED'
                } finally { Close-Owned $pin }
                $same = Read-Object $claimPath $claimRaw.Length $claimRaw.Length -WithDescriptor -DescriptorCapacity 320
                Confirm-Leaf $same $rest.claimId $claimSha $Plan.claimSd
            }
            $script:Log.facts.a = Classify-Slot $true $false
            $script:Log.facts.b = Classify-Slot $false (Observe-Absent 'fresh')
            Require ($script:Log.facts.b -ceq 'NOT_CONSUMED') 'B_FRESHNESS_NO_LONGER_PROVABLE'
            $script:Log.facts.claimId = $rest.claimId
            $script:Log.facts.publishedId = $rest.publishedId
        }
    }
    Require ([Diagnostics.Stopwatch]::GetTimestamp() -lt $WorkDeadlineTicks) 'WORK_FINISHED_LATE'
    $script:Log.verdict = 'PASS'
} catch {
    $script:Log.verdict = if ($script:Denied) { 'FAIL' } else { 'UNKNOWN' }
    $caught=$_.Exception
    $tag=$caught.Data['CC02Issue']
    if ($tag -is [string] -and $tag -cmatch '\A[A-Z][A-Z0-9_]{0,95}\z') { $script:Log.issue=$tag }
    else {
        $script:Log.issue='UNEXPECTED_EXCEPTION'
        $script:Log.exceptionType=Get-FixedFailureLabel $caught
        if ($script:Log.exceptionType -ceq 'UNCLASSIFIED_EXCEPTION_TYPE') { $script:Log.verdict='UNKNOWN' }
    }
} finally {
    if (-not $script:ClosingIssues.Contains('RACE_WORKER_EFFECT_OR_OWNERSHIP_UNKNOWN')) {
        $remainingHandles = $script:Held.ToArray()
        [Array]::Reverse($remainingHandles)
        foreach ($remainingHandle in $remainingHandles) {
            try { Close-Owned $remainingHandle }
            catch { $script:ClosingIssues.Add('OUTER_CLOSE_NOT_CONFIRMED') }
        }
    }
    if ($script:ClosingIssues.Count -ne 0 -or $script:Counts.live -ne 0 -or
        [Diagnostics.Stopwatch]::GetTimestamp() -ge $CleanupDeadlineTicks) {
        $script:Log.verdict = 'UNKNOWN'
    }
    $script:Log.closeIssues = $script:ClosingIssues.ToArray()
    $script:Log.accounting = $script:Counts
    $script:Log.stdoutReservedBytes = 8192
    if ($script:WindowVerified -and $stdout -ne [IntPtr]::Zero -and $stdout -ne [IntPtr](-1) -and
        [Diagnostics.Stopwatch]::GetTimestamp() -lt $CleanupDeadlineTicks) {
        try {
            $wire = Get-BoundedReport
            $sent = 0
            Use-Tail
            # Direct synchronous write has no managed output buffer to flush.
            # The inherited handle stays OS-owned; the reader observes true EOF.
            Require ($Native::WriteFile($stdout,$wire,$wire.Length,[ref]$sent,[IntPtr]::Zero) -ne 0 -and
                $sent -eq $wire.Length) 'STDOUT_EFFECT_UNKNOWN'
        } catch { $script:Log.verdict = 'UNKNOWN' }
    }
    # These non-inherited standard lanes are owned by this process through its exit.
    # The receiver reconciles both EOFs against the original process object's terminal signal.
    [GC]::KeepAlive($lanes)
    if ([Diagnostics.Stopwatch]::GetTimestamp() -ge $CleanupDeadlineTicks) { $script:Log.verdict = 'UNKNOWN' }
}
if ($script:Log.verdict -ceq 'PASS') { exit 0 }
if ($script:Log.verdict -ceq 'FAIL') { exit 1 }
exit 2
