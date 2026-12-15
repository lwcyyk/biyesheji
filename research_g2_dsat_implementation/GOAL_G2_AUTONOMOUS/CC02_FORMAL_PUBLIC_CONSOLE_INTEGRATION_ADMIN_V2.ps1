#requires -Version 5.1
$ErrorActionPreference='Stop'
$base='D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS'
$dll=Join-Path $base 'CC02_FORMAL_CONSOLE_OBSERVER_PUBLIC_V3.dll'
$bytes=[IO.File]::ReadAllBytes($dll)
$sha=[Security.Cryptography.SHA256]::Create()
try{$hash=([BitConverter]::ToString($sha.ComputeHash($bytes))).Replace('-','').ToLowerInvariant()}finally{$sha.Dispose()}
if($hash -cne 'e429542431c369228d2950d968f9919d009c11b545568798555da6cf984cd7a1'){throw 'PUBLIC_CONSOLE_SOURCE'}
$assembly=[Reflection.Assembly]::Load($bytes)
$me=[Diagnostics.Process]::GetCurrentProcess()
try{$born=$me.StartTime.ToFileTimeUtc()}finally{$me.Dispose()}
$r=[CC02FormalConsoleObserverV3Public]::Run($PID,$born,'D:\G2-CC02-PublicHostCode-V18\cc02_windows_host_ce18a10a72f28f90.py','ce18a10a72f28f90f3b7ab8ca18287a36eccd756d8bcd610bc5153a54a38fa23','D:\G2-CC02-PublicHostCode-V18\session_1ce4637398b65421c0c468a9d6172f9c.json','8e9d137c7b27c14606f8d7a361a9340f51dd52db07b5a674cb0935d53600e37c','467014615a5255aca450ae88100dd2caf887da87657f00e3c2171ec44a685aec','D:\G2-CC02-PublicRecovery-V18\audit\99b06a69b21e50618293b35d1c482f8e\1ce4637398b65421c0c468a9d6172f9c\console.bin',32768)
if($r.ReceiptCloseReturned){$f=[IO.FileStream]::new($r.Receipt,[IO.FileMode]::Open,[IO.FileAccess]::Read,[IO.FileShare]::None);try{$sealedLength=$f.Length}finally{$f.Dispose()}}
else{$sealedLength=$null}
if($r.ReceiptCloseReturned){
    $raw=[IO.File]::ReadAllBytes($r.Receipt);$o=[BitConverter]::ToInt32($raw,72);$e=[BitConverter]::ToInt32($raw,76)
    $u=[Text.UTF8Encoding]::new($false,$true)
    $bridge=[ordered]@{state='PUBLIC_EXECUTION_TERMINAL';stdout=$u.GetString($raw,512,$o);stderr=$u.GetString($raw,512+$o,$e);exit=$r.Exit;stdoutEof=$r.StdoutEof;stderrEof=$r.StderrEof}
    $f=[IO.FileStream]::new((Join-Path $base 'CC02_FORMAL_PUBLIC_RECOVERY_EXECUTION_ACTUAL_V7.json'),[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::Read)
    try{$b=$u.GetBytes(($bridge|ConvertTo-Json -Depth 5 -Compress)+[char]10);$f.Write($b,0,$b.Length);$f.Flush($true)}finally{$f.Dispose()}
}
$report=[ordered]@{schema='cc02-public-console-integration-v1';result=$r;exclusiveReopenLength=$sealedLength;formalStarts=0;ordinaryInputsRead=0;publicOnly=$true;dllSha256='e429542431c369228d2950d968f9919d009c11b545568798555da6cf984cd7a1';manifest='D:\G2-CC02-PublicHostCode-V18\session_1ce4637398b65421c0c468a9d6172f9c.json'}
$out=Join-Path $base 'CC02_FORMAL_PUBLIC_CONSOLE_INTEGRATION_ACTUAL_V2.json'
$raw=[Text.UTF8Encoding]::new($false).GetBytes(($report|ConvertTo-Json -Depth 12 -Compress)+[char]10)
$f=[IO.FileStream]::new($out,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::Read)
try{$f.Write($raw,0,$raw.Length);$f.Flush($true)}finally{$f.Dispose()}
