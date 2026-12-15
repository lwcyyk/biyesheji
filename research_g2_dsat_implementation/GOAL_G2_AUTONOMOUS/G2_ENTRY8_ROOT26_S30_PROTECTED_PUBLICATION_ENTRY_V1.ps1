#requires -Version 5.1
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$g2Root = 'D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS'
$g2Journal = Join-Path $g2Root 'G2_ENTRY8_ROOT26_S30_PUBLICATION_LAUNCH_V1.jsonl'
$g2Script = Join-Path $g2Root 'G2_ENTRY8_ROOT26_S30_PROTECTED_PUBLISH_V1.py.txt'
$g2Expected = '967b75c4ab306f7d15ca09d470578c6df82ab948a51effb317ca29327fa4fd0d'
$g2Python = 'C:\Program Files\Python314\python.exe'
$g2Targets = @(
    'D:\G2-CC02-FormalHostCode-V1\g2_native_entry_authority_v2.exe',
    'D:\G2-CC02-FormalHostCode-V1\g2_native_outer_entry_v26.exe',
    'D:\G2-CC02-FormalHostCode-V1\g2_native_supervisor_v30.exe'
)

if ((Get-FileHash -LiteralPath $g2Script -Algorithm SHA256).Hash.ToLowerInvariant() -cne $g2Expected) {
    throw 'PUBLISHER_SOURCE_SHA_MISMATCH'
}
foreach ($g2Target in $g2Targets) {
    if (Test-Path -LiteralPath $g2Target) { throw 'PUBLICATION_TARGET_ALREADY_EXISTS' }
}
if (Test-Path -LiteralPath (Join-Path $g2Root 'G2_ENTRY8_ROOT26_S30_PROTECTED_PUBLICATION_ACTUAL_V1.json')) {
    throw 'PUBLICATION_RECEIPT_ALREADY_EXISTS'
}

$g2Stream = [IO.File]::Open($g2Journal, [IO.FileMode]::CreateNew, [IO.FileAccess]::Write, [IO.FileShare]::Read)
function Write-G2Event([System.Collections.IDictionary] $Event) {
    $line = ($Event | ConvertTo-Json -Compress -Depth 8) + "`n"
    $raw = [Text.UTF8Encoding]::new($false).GetBytes($line)
    $g2Stream.Write($raw, 0, $raw.Length)
    $g2Stream.Flush($true)
}

$g2Process = $null
try {
    Write-G2Event ([ordered]@{state='START_REQUESTED';publisherSha=$g2Expected;at=[DateTimeOffset]::Now.ToString('o')})
    $g2Args = @'
-I -S -B -X utf8 -c "from _sha2 import sha256;p='D:\\\u6bd5\u4e1a\u8bbe\u8ba1\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\G2_ENTRY8_ROOT26_S30_PROTECTED_PUBLISH_V1.py.txt';f=open(p,'rb');b=f.read(4786);f.close();assert len(b)==4785 and sha256(b).hexdigest()=='967b75c4ab306f7d15ca09d470578c6df82ab948a51effb317ca29327fa4fd0d';exec(compile(b,p,'exec'),{'__name__':'__main__','__file__':p})"
'@
    $g2Process = Start-Process -FilePath $g2Python -ArgumentList $g2Args -Verb RunAs -WindowStyle Hidden -PassThru
    $g2Created = $g2Process.StartTime.ToUniversalTime().ToFileTimeUtc().ToString()
    Write-G2Event ([ordered]@{state='PROCESS_CREATED';pid=$g2Process.Id;created=$g2Created;at=[DateTimeOffset]::Now.ToString('o')})
    $g2Process.WaitForExit()
    $g2Process.Refresh()
    Write-G2Event ([ordered]@{state='TERMINAL';pid=$g2Process.Id;created=$g2Created;exit=$g2Process.ExitCode;at=[DateTimeOffset]::Now.ToString('o')})
} catch {
    Write-G2Event ([ordered]@{state='START_OR_OBSERVATION_ERROR';type=$_.Exception.GetType().FullName;message=$_.Exception.Message;at=[DateTimeOffset]::Now.ToString('o')})
    throw
} finally {
    if ($null -ne $g2Process) { $g2Process.Dispose() }
    $g2Stream.Dispose()
}
