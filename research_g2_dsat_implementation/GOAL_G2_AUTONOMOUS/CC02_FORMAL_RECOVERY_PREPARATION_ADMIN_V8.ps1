#requires -Version 5.1
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
$base='D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS'
$source='D:\毕业设计\auth-lifecycle\scripts\cc02_windows_host.py'
$authority=Join-Path $base 'CC02_FORMAL_SESSION_DELEGATION_V8.json'
$receipt=Join-Path $base 'CC02_FORMAL_RECOVERY_PREPARATION_ACTUAL_V8.json'
$utf8=[Text.UTF8Encoding]::new($false,$true)
if([IO.File]::Exists($receipt)){throw 'PUBLIC_PREPARATION_ONCE'}
$file=[IO.FileStream]::new($source,[IO.FileMode]::Open,[IO.FileAccess]::Read,[IO.FileShare]::Read)
$p=$null
$result=[ordered]@{schema='cc02-formal-delegated-preparation-v1';at=[DateTimeOffset]::Now.ToString('o');state='UNKNOWN';formalSourceReads=0;formalStarts=0;actualOriginalReads=0}
try{
 $hash=[Security.Cryptography.SHA256]::Create()
 try{$sha=([BitConverter]::ToString($hash.ComputeHash($file))).Replace('-','').ToLowerInvariant()}finally{$hash.Dispose()}
 if($sha -cne 'f47ff208f870f5efcc5fdeb2cbc8fd2824018f81cb20fadbb56bcd6ae166d185'){throw 'PUBLIC_HOST_SHA'}
 $p=[Diagnostics.Process]::new();$p.StartInfo=[Diagnostics.ProcessStartInfo]::new()
 $p.StartInfo.FileName='C:\Program Files\Python314\python.exe'
 $p.StartInfo.Arguments='-I -S -B -u -X utf8 "'+$source+'" --prepare-session "'+$authority+'" --authority-sha256 c18b78d08dd66e29abe868077f8859d165a2563de0787dbdb03589511a7eea0f'
 $p.StartInfo.UseShellExecute=$false;$p.StartInfo.CreateNoWindow=$true
 $p.StartInfo.RedirectStandardInput=$true;$p.StartInfo.RedirectStandardOutput=$true;$p.StartInfo.RedirectStandardError=$true
 $p.StartInfo.StandardOutputEncoding=$utf8;$p.StartInfo.StandardErrorEncoding=$utf8
 if(-not $p.Start()){throw 'PUBLIC_PREPARATION_START'}
 $result.pid=$p.Id;$result.created=$p.StartTime.ToFileTimeUtc().ToString()
 $stdout=$p.StandardOutput.ReadToEndAsync();$stderr=$p.StandardError.ReadToEndAsync();$p.StandardInput.Close()
 if(-not $p.WaitForExit(30000)){throw 'PUBLIC_PREPARATION_TIMEOUT'}
 if(-not $stdout.Wait(5000) -or -not $stderr.Wait(5000)){throw 'PUBLIC_PREPARATION_STREAMS_UNKNOWN'}
 $result.exit=$p.ExitCode;$result.stdout=$stdout.Result;$result.stderr=$stderr.Result;$result.stdoutEof=$true;$result.stderrEof=$true
 if($p.ExitCode -eq 0 -and $stderr.Result.Length -eq 0){$result.state='FORMAL_PREPARED'}
}catch{
 $result.issue=$_.Exception.GetType().FullName;$result.message=$_.Exception.Message
 if($null -ne $p -and -not $p.HasExited){$p.Kill();$null=$p.WaitForExit(5000)}
}finally{
 if($null -ne $p){$p.Dispose()};$file.Dispose()
 $raw=$utf8.GetBytes(($result|ConvertTo-Json -Depth 12 -Compress)+[char]10)
 $f=[IO.FileStream]::new($receipt,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::Read)
 try{$f.Write($raw,0,$raw.Length);$f.Flush($true)}finally{$f.Dispose()}
}