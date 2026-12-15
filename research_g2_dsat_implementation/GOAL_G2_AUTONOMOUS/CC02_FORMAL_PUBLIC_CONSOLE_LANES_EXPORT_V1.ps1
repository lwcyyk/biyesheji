$ErrorActionPreference='Stop'
$base='D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS'
$summary=Get-Content -LiteralPath (Join-Path $base 'CC02_FORMAL_PUBLIC_CONSOLE_INTEGRATION_ACTUAL_V1.json') -Raw|ConvertFrom-Json
$raw=[IO.File]::ReadAllBytes($summary.result.Receipt)
$o=[BitConverter]::ToInt32($raw,72);$e=[BitConverter]::ToInt32($raw,76)
$u=[Text.UTF8Encoding]::new($false,$true)
$out=[ordered]@{stdout=$u.GetString($raw,512,$o);stderr=$u.GetString($raw,512+$o,$e);bytes=$raw.Length;headerBase64=[Convert]::ToBase64String($raw,0,512)}
$f=[IO.FileStream]::new((Join-Path $base 'CC02_FORMAL_PUBLIC_CONSOLE_LANES_ACTUAL_V1.json'),[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::Read)
try{$b=$u.GetBytes(($out|ConvertTo-Json -Depth 6 -Compress)+[char]10);$f.Write($b,0,$b.Length);$f.Flush($true)}finally{$f.Dispose()}
