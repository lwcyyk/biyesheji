#requires -Version 5.1
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
$base='D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS'
$source='D:\毕业设计\auth-lifecycle\scripts\cc02_windows_host.py'
$authority=Join-Path $base 'CC02_FORMAL_SESSION_DELEGATION_V3.json'
$output=Join-Path $base 'CC02_FORMAL_PREPARE_ADMIN_ACTUAL_V5.json'
$utf8=[Text.UTF8Encoding]::new($false,$true)
$identity=[Security.Principal.WindowsIdentity]::GetCurrent()
$principal=[Security.Principal.WindowsPrincipal]::new($identity)
if(-not $principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)){throw 'ELEVATED_DIRECTORY_OWNER_REQUIRED'}
if([IO.File]::Exists($output)){throw 'PREPARATION_RECEIPT_EXISTS'}
$inputFile=$null
$p=$null
$result=[ordered]@{schema='cc02-formal-admin-preparation-receipt-v1';at=[DateTimeOffset]::Now.ToString('o');state='UNKNOWN';administrator=$identity.Name;formalInputReads=0;formalStarts=0;automaticReruns=0}
try{
    $inputFile=[IO.FileStream]::new($source,[IO.FileMode]::Open,[IO.FileAccess]::Read,[IO.FileShare]::Read,4096)
    if($inputFile.Length -ne 130042){throw 'SOURCE_LENGTH'}
    $raw=[byte[]]::new(130042)
    $offset=0
    while($offset -lt $raw.Length){$n=$inputFile.Read($raw,$offset,$raw.Length-$offset);if($n -le 0){throw 'SOURCE_SHORT_READ'};$offset+=$n}
    $hash=[Security.Cryptography.SHA256]::Create()
    try{$sha=([BitConverter]::ToString($hash.ComputeHash($raw))).Replace('-','').ToLowerInvariant()}finally{$hash.Dispose()}
    if($sha -cne '1684d9e996d24d1d47f9e9118a2d43b4b2ab4be8807d7a39a63408ebfa861dc2'){throw 'SOURCE_SHA'}
    $bootstrap="import sys; raw=sys.stdin.buffer.read(262145); __file__=sys.argv[1]; sys.argv=sys.argv[1:]; exec(compile(raw,__file__,'exec'),globals())"
    $p=[Diagnostics.Process]::new()
    $p.StartInfo=[Diagnostics.ProcessStartInfo]::new()
    $p.StartInfo.FileName='C:\Program Files\Python314\python.exe'
    $p.StartInfo.Arguments='-I -S -B -u -X utf8 -c "'+$bootstrap+'" "'+$source+'" --prepare-session "'+$authority+'" --authority-sha256 5b69a0f3ce8df28e9e0d7382a292371e8bc433d3f7c48e5fdbc5edd6f6841241'
    $p.StartInfo.UseShellExecute=$false
    $p.StartInfo.CreateNoWindow=$true
    $p.StartInfo.RedirectStandardInput=$true
    $p.StartInfo.RedirectStandardOutput=$true
    $p.StartInfo.RedirectStandardError=$true
    $p.StartInfo.StandardOutputEncoding=$utf8
    $p.StartInfo.StandardErrorEncoding=$utf8
    if(-not $p.Start()){throw 'PREPARATION_PROCESS_NOT_CREATED'}
    $result.pid=$p.Id
    $result.created=$p.StartTime.ToFileTimeUtc().ToString()
    $stdout=$p.StandardOutput.ReadToEndAsync()
    $stderr=$p.StandardError.ReadToEndAsync()
    $p.StandardInput.BaseStream.Write($raw,0,$raw.Length)
    $p.StandardInput.Close()
    if(-not $p.WaitForExit(150000)){throw 'PREPARATION_TIMEOUT'}
    if(-not $stdout.Wait(5000) -or -not $stderr.Wait(5000)){throw 'PREPARATION_STREAM_EOF_UNKNOWN'}
    $result.exit=$p.ExitCode
    $result.stdout=$stdout.Result
    $result.stderr=$stderr.Result
    $result.stdoutEof=$true
    $result.stderrEof=$true
    if($p.ExitCode -eq 0 -and $stderr.Result.Length -eq 0){$result.state='PREPARED'}
}catch{
    $result.issue=$_.Exception.GetType().FullName
    $result.message=$_.Exception.Message
    if($null -ne $p -and -not $p.HasExited){$p.Kill();$null=$p.WaitForExit(5000)}
}finally{
    if($null -ne $p){$p.Dispose()}
    if($null -ne $inputFile){$inputFile.Dispose()}
    $identity.Dispose()
    $bytes=$utf8.GetBytes(($result|ConvertTo-Json -Depth 12 -Compress)+[char]10)
    $file=[IO.FileStream]::new($output,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::Read)
    try{$file.Write($bytes,0,$bytes.Length);$file.Flush($true)}finally{$file.Dispose()}
}
