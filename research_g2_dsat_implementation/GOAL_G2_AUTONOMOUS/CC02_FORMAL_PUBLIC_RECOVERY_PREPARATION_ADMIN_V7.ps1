#requires -Version 5.1
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
$base='D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS'
$source=Join-Path $base 'CC02_PUBLIC_RECOVERY_REHEARSAL_V7\scripts\cc02_windows_host.py'
$authority=Join-Path $base 'CC02_PUBLIC_RECOVERY_REHEARSAL_V7\authority.json'
$receipt=Join-Path $base 'CC02_FORMAL_PUBLIC_RECOVERY_PREPARATION_ACTUAL_V7.json'
$utf8=[Text.UTF8Encoding]::new($false,$true)
if([IO.File]::Exists($receipt)){throw 'PUBLIC_PREPARATION_ONCE'}
$file=[IO.FileStream]::new($source,[IO.FileMode]::Open,[IO.FileAccess]::Read,[IO.FileShare]::Read)
$p=$null
$result=[ordered]@{schema='cc02-public-derived-preparation-v1';at=[DateTimeOffset]::Now.ToString('o');state='UNKNOWN';formalSourceReads=0;formalStarts=0;actualOriginalReads=0}
try{
 $hash=[Security.Cryptography.SHA256]::Create()
 try{$sha=([BitConverter]::ToString($hash.ComputeHash($file))).Replace('-','').ToLowerInvariant()}finally{$hash.Dispose()}
 if($sha -cne 'ce18a10a72f28f90f3b7ab8ca18287a36eccd756d8bcd610bc5153a54a38fa23'){throw 'PUBLIC_HOST_SHA'}
 $p=[Diagnostics.Process]::new();$p.StartInfo=[Diagnostics.ProcessStartInfo]::new()
 $p.StartInfo.FileName='C:\Program Files\Python314\python.exe'
 $p.StartInfo.Arguments='-I -S -B -u -X utf8 "'+$source+'" --prepare-session "'+$authority+'" --authority-sha256 d5382fd101541651b09f00aeadd84db6997225cbf13d8799de4275286d9c5d4b'
 $p.StartInfo.UseShellExecute=$false;$p.StartInfo.CreateNoWindow=$true
 $p.StartInfo.RedirectStandardInput=$true;$p.StartInfo.RedirectStandardOutput=$true;$p.StartInfo.RedirectStandardError=$true
 $p.StartInfo.StandardOutputEncoding=$utf8;$p.StartInfo.StandardErrorEncoding=$utf8
 if(-not $p.Start()){throw 'PUBLIC_PREPARATION_START'}
 $result.pid=$p.Id;$result.created=$p.StartTime.ToFileTimeUtc().ToString()
 $stdout=$p.StandardOutput.ReadToEndAsync();$stderr=$p.StandardError.ReadToEndAsync();$p.StandardInput.Close()
 if(-not $p.WaitForExit(30000)){throw 'PUBLIC_PREPARATION_TIMEOUT'}
 if(-not $stdout.Wait(5000) -or -not $stderr.Wait(5000)){throw 'PUBLIC_PREPARATION_STREAMS_UNKNOWN'}
 $result.exit=$p.ExitCode;$result.stdout=$stdout.Result;$result.stderr=$stderr.Result;$result.stdoutEof=$true;$result.stderrEof=$true
 if($p.ExitCode -eq 0 -and $stderr.Result.Length -eq 0){$result.state='PUBLIC_PREPARED'}
}catch{
 $result.issue=$_.Exception.GetType().FullName;$result.message=$_.Exception.Message
 if($null -ne $p -and -not $p.HasExited){$p.Kill();$null=$p.WaitForExit(5000)}
}finally{
 if($null -ne $p){$p.Dispose()};$file.Dispose()
 $raw=$utf8.GetBytes(($result|ConvertTo-Json -Depth 12 -Compress)+[char]10)
 $f=[IO.FileStream]::new($receipt,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::Read)
 try{$f.Write($raw,0,$raw.Length);$f.Flush($true)}finally{$f.Dispose()}
}