#requires -Version 5.1
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
$base='D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS'
$receipt=Join-Path $base 'CC02_FORMAL_PUBLIC_RUNTIME_ADMIN_ACTUAL_V4.json'
if([IO.File]::Exists($receipt)){throw 'PUBLIC_RUNTIME_RECEIPT_EXISTS'}
$utf8=[Text.UTF8Encoding]::new($false,$true)
$identity=[Security.Principal.WindowsIdentity]::GetCurrent()
if(-not ([Security.Principal.WindowsPrincipal]::new($identity)).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)){throw 'ADMINISTRATOR_REQUIRED'}
$result=[ordered]@{schema='cc02-formal-public-runtime-administrator-receipt-v1';at=[DateTimeOffset]::Now.ToString('o');state='UNKNOWN';administrator=$identity.Name;formalStarts=0;formalInputReads=0;publicRuntimeAttempts=0}
$file=$null;$p=$null
try{
    $prepared=$utf8.GetString([IO.File]::ReadAllBytes((Join-Path $base 'CC02_FORMAL_PREPARE_ADMIN_ACTUAL_V7.json')))|ConvertFrom-Json
    if($prepared.state -cne 'PREPARED' -or $prepared.exit -ne 0){throw 'PREPARATION_NOT_CONFIRMED'}
    $binding=$prepared.stdout|ConvertFrom-Json
    $file=[IO.FileStream]::new($binding.host,[IO.FileMode]::Open,[IO.FileAccess]::Read,[IO.FileShare]::Read)
    $sha=[Security.Cryptography.SHA256]::Create()
    try{$seen=([BitConverter]::ToString($sha.ComputeHash($file))).Replace('-','').ToLowerInvariant()}finally{$sha.Dispose()}
    if($file.Length -ne 132725 -or $seen -cne 'a336c1aad7108b7bb8052df0e097295bb833fd59aa888df29427d66b90d8c6e7'){throw 'PROTECTED_SOURCE_BINDING'}
    $p=[Diagnostics.Process]::new()
    $p.StartInfo=[Diagnostics.ProcessStartInfo]::new()
    $p.StartInfo.FileName='C:\Program Files\Python314\python.exe'
    $p.StartInfo.Arguments='-I -S -B -u -X utf8 "'+$binding.host+'" --qualify-runtime "'+$binding.manifest+'" --manifest-sha256 '+$binding.manifest_sha256
    $p.StartInfo.UseShellExecute=$false;$p.StartInfo.CreateNoWindow=$true
    $p.StartInfo.RedirectStandardInput=$true;$p.StartInfo.RedirectStandardOutput=$true;$p.StartInfo.RedirectStandardError=$true
    $p.StartInfo.StandardOutputEncoding=$utf8;$p.StartInfo.StandardErrorEncoding=$utf8
    if(-not $p.Start()){throw 'PUBLIC_RUNTIME_START_FAILED'}
    $result.publicRuntimeAttempts=1;$result.pid=$p.Id;$result.created=$p.StartTime.ToFileTimeUtc().ToString()
    $stdout=$p.StandardOutput.ReadToEndAsync();$stderr=$p.StandardError.ReadToEndAsync();$p.StandardInput.Close()
    if(-not $p.WaitForExit(150000)){throw 'PUBLIC_RUNTIME_TIMEOUT'}
    if(-not $stdout.Wait(5000) -or -not $stderr.Wait(5000)){throw 'PUBLIC_RUNTIME_EOF_UNKNOWN'}
    $result.exit=$p.ExitCode;$result.stdout=$stdout.Result;$result.stderr=$stderr.Result
    $result.stdoutEof=$true;$result.stderrEof=$true
    $result.peakWorking=$p.PeakWorkingSet64;$result.peakPrivateCommit=$p.PeakPagedMemorySize64
    if($p.ExitCode -eq 0 -and $stderr.Result.Length -eq 0){$result.state='PASS'}
    # Export only the preparation/runtime qualification objects; no original
    # Policy or Approval input is opened by this administrative wrapper.
    $result.preparation=$utf8.GetString([IO.File]::ReadAllBytes($binding.preparation.path))|ConvertFrom-Json
    if($stdout.Result.Length -gt 0){
        $summary=$stdout.Result|ConvertFrom-Json
        if($null -ne $summary.evidence){$result.runtimeEvidence=$utf8.GetString([IO.File]::ReadAllBytes($summary.evidence.path))|ConvertFrom-Json}
    }
}catch{
    $result.issue=$_.Exception.GetType().FullName;$result.message=$_.Exception.Message
    if($null -ne $p -and -not $p.HasExited){$p.Kill();$null=$p.WaitForExit(5000)}
}finally{
    if($null -ne $p){$p.Dispose()};if($null -ne $file){$file.Dispose()};$identity.Dispose()
    $raw=$utf8.GetBytes(($result|ConvertTo-Json -Depth 20 -Compress)+[char]10)
    $out=[IO.FileStream]::new($receipt,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::Read)
    try{$out.Write($raw,0,$raw.Length);$out.Flush($true)}finally{$out.Dispose()}
}
