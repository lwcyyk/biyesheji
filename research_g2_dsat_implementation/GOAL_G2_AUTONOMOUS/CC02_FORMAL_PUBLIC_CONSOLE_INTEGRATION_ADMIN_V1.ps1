#requires -Version 5.1
$ErrorActionPreference='Stop'
$base='D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS'
$dll=Join-Path $base 'CC02_FORMAL_CONSOLE_OBSERVER_PUBLIC_V2.dll'
$bytes=[IO.File]::ReadAllBytes($dll)
$sha=[Security.Cryptography.SHA256]::Create()
try{$hash=([BitConverter]::ToString($sha.ComputeHash($bytes))).Replace('-','').ToLowerInvariant()}finally{$sha.Dispose()}
if($hash -cne '970c59da24579395a78686bfcfe8fb5fc1a1d86ba8e6d74a33d89eadc3f81521'){throw 'PUBLIC_CONSOLE_SOURCE'}
$assembly=[Reflection.Assembly]::Load($bytes)
$me=[Diagnostics.Process]::GetCurrentProcess()
try{$born=$me.StartTime.ToFileTimeUtc()}finally{$me.Dispose()}
$r=[CC02FormalConsoleObserverV2Public]::Run($PID,$born,'D:\G2-CC02-PublicHostCode-V17\cc02_windows_host_378a9f5b921b971f.py','378a9f5b921b971f14dfde08a92a014af85619ced336b04574855ce602744fbc','D:\G2-CC02-PublicHostCode-V17\session_54ec78ab85d8062e474a447337590336.json','71edcd968c1a7bf9fb611e45eca0be2873adb12f0c5c8d3818fcc9c2a1edb8f2','467014615a5255aca450ae88100dd2caf887da87657f00e3c2171ec44a685aec','D:\G2-CC02-PublicRecovery-V17\audit\3eef3cd48de33b1cd3501bd8ad9a4fef\54ec78ab85d8062e474a447337590336\console.bin',32768)
if($r.ReceiptCloseReturned){$f=[IO.FileStream]::new($r.Receipt,[IO.FileMode]::Open,[IO.FileAccess]::Read,[IO.FileShare]::None);try{$sealedLength=$f.Length}finally{$f.Dispose()}}
else{$sealedLength=$null}
$report=[ordered]@{schema='cc02-public-console-integration-v1';result=$r;exclusiveReopenLength=$sealedLength;formalStarts=0;ordinaryInputsRead=0;publicOnly=$true;dllSha256='970c59da24579395a78686bfcfe8fb5fc1a1d86ba8e6d74a33d89eadc3f81521';manifest='D:\G2-CC02-PublicHostCode-V17\session_54ec78ab85d8062e474a447337590336.json'}
$out=Join-Path $base 'CC02_FORMAL_PUBLIC_CONSOLE_INTEGRATION_ACTUAL_V1.json'
$raw=[Text.UTF8Encoding]::new($false).GetBytes(($report|ConvertTo-Json -Depth 12 -Compress)+[char]10)
$f=[IO.FileStream]::new($out,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::Read)
try{$f.Write($raw,0,$raw.Length);$f.Flush($true)}finally{$f.Dispose()}
