# V876 真实管道诊断

在管理员 Windows PowerShell PID 32396 执行一次。

```powershell
$g2Path='D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\G2_V876_NATIVE_ACTUAL_PRECOMMIT_TRANSPORT_V1\transport_from_existing_console.ps1'; $g2Expected='67f11285c7a9a7b84feb475079c6d13dff31a950532026661de2ca773012d851'; $g2Stream=[IO.FileStream]::new($g2Path,[IO.FileMode]::Open,[IO.FileAccess]::Read,[IO.FileShare]::Read); try { $g2Bytes=[byte[]]::new(12800); if($g2Stream.Length -ne $g2Bytes.Length){throw 'V876_WRAPPER_LENGTH'}; $g2Offset=0; while($g2Offset -lt $g2Bytes.Length){$g2Read=$g2Stream.Read($g2Bytes,$g2Offset,$g2Bytes.Length-$g2Offset); if($g2Read -le 0){throw 'V876_WRAPPER_SHORT'};$g2Offset+=$g2Read}; $g2Sha=[Security.Cryptography.SHA256]::Create(); try {$g2Actual=([BitConverter]::ToString($g2Sha.ComputeHash($g2Bytes))).Replace('-','').ToLowerInvariant()} finally {$g2Sha.Dispose()}; if($g2Actual -cne $g2Expected){throw 'V876_WRAPPER_SHA'}; & ([ScriptBlock]::Create([Text.UTF8Encoding]::new($false,$true).GetString($g2Bytes))) -ExpectedWrapperSha256 $g2Expected } finally {$g2Stream.Dispose()}
```
