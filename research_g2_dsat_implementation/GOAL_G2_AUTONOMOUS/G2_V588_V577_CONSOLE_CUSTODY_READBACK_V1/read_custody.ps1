[CmdletBinding()]
param()

$ErrorActionPreference = 'Stop'

if ($PID -ne 30756 -or $PSVersionTable.PSEdition -cne 'Desktop') {
    throw 'V577_ORIGINAL_CONSOLE_REQUIRED'
}

$console = [Diagnostics.Process]::GetCurrentProcess()
try {
    $consoleCreated = $console.StartTime.ToFileTimeUtc().ToString()
} finally {
    $console.Dispose()
}
if ($consoleCreated -cne '134406621264898708') {
    throw 'V577_ORIGINAL_CONSOLE_CREATION_MISMATCH'
}

$binding = Get-Variable -Name G2V577PrivateHostCustody -Scope Global -ErrorAction SilentlyContinue
if ($null -eq $binding -or $null -eq $binding.Value) {
    throw 'V577_RETAINED_CONTEXT_MISSING'
}
$custody = $binding.Value
if ($custody.OriginalClosed -or [IntPtr]::Zero -eq $custody.Original) {
    throw 'V577_RETAINED_ORIGINAL_UNAVAILABLE'
}

$original = $custody.Original
$processId = [G2PublicationInteropV575]::GetProcessId($original)
$created = [G2PublicationInteropV575+FileTime]::new()
$exited = [G2PublicationInteropV575+FileTime]::new()
$kernel = [G2PublicationInteropV575+FileTime]::new()
$user = [G2PublicationInteropV575+FileTime]::new()
$ok = [G2PublicationInteropV575]::GetProcessTimes($original, [ref]$created, [ref]$exited, [ref]$kernel, [ref]$user)
if (-not $ok -or $processId -ne 43720 -or $created.Value.ToString() -cne '134409581279870878') {
    throw 'V577_RETAINED_MANAGER_INSTANCE_MISMATCH'
}

$wait = [G2PublicationInteropV575]::WaitForSingleObject($original, 0)
if ($wait -ne 0 -and $wait -ne 258) {
    throw 'V577_RETAINED_MANAGER_WAIT_UNCONFIRMED'
}
$exitCode = $null
if ($wait -eq 0) {
    $refresh = [G2PublicationInteropV575]::GetProcessTimes($original, [ref]$created, [ref]$exited, [ref]$kernel, [ref]$user)
    [uint32]$value = 0
    $exitConfirmed = [G2PublicationInteropV575]::GetExitCodeProcess($original, [ref]$value)
    if (-not $refresh -or -not $exitConfirmed -or $exited.Value -eq 0 -or
        $created.Value.ToString() -cne '134409581279870878') {
        throw 'V577_RETAINED_MANAGER_TERMINAL_UNCONFIRMED'
    }
    $exitCode = $value
}
$streams = @($custody.Streams)
if ($streams.Count -ne 2) {
    throw 'V577_RETAINED_STREAM_SET_UNCONFIRMED'
}
$lanes = @('stdout', 'stderr')
$streamEvidence = for ($index = 0; $index -lt $lanes.Count; $index++) {
    $stream = $streams[$index]
    $captured = $null
    if ($null -ne $stream.Bytes) {
        $captured = $stream.Bytes.Length
    }
    $taskState = 'ABSENT'
    if ($null -ne $stream.Task) {
        $taskState = $stream.Task.Status.ToString()
    }
    [ordered]@{
        Lane = $lanes[$index]
        CapturedBytes = $captured
        RecordedEOF = [bool]$stream.Eof
        ReadTaskState = $taskState
        ReadsIssued = $stream.Reads
        BytesRequested = $stream.Requests
        RawClosed = [bool]$stream.RawClosed
    }
}

[ordered]@{
    Schema = 'g2-v577-retained-console-readback/1'
    ConsolePid = $PID
    ConsoleCreated = $consoleCreated
    ManagerPid = $processId
    ManagerCreated = $created.Value.ToString()
    ManagerExitTimeSample = $exited.Value.ToString()
    ManagerWait = $wait
    ManagerExitCode = $exitCode
    Retained = [bool]$custody.Retained
    OriginalClosed = [bool]$custody.OriginalClosed
    RecordedIssueType = $custody.Issue
    Streams = @($streamEvidence)
} | ConvertTo-Json -Depth 4 -Compress
