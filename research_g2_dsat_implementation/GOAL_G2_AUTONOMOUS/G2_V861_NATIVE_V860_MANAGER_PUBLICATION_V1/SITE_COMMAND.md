# V861 管理员保护发布

在已绑定的管理员 Windows PowerShell 窗口 PID 5896 中复制下面整行执行一次。只新增已核 V860 代码和独立原进程终态回证。请回传最后一行，错误则原样回传。

```powershell
$g2Path='D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\G2_V861_NATIVE_V860_MANAGER_PUBLICATION_V1\publish_from_existing_console.ps1'; $g2Expected='15c302819116bad60811859e87243921ce5e70331fdbd70bcecd6a20ca40e2d3'; $g2Stream=[IO.FileStream]::new($g2Path,[IO.FileMode]::Open,[IO.FileAccess]::Read,[IO.FileShare]::Read); try { $g2Bytes=[byte[]]::new(15240); if($g2Stream.Length -ne $g2Bytes.Length){throw 'V861_WRAPPER_LENGTH'}; $g2Offset=0; while($g2Offset -lt $g2Bytes.Length){$g2Read=$g2Stream.Read($g2Bytes,$g2Offset,$g2Bytes.Length-$g2Offset); if($g2Read -le 0){throw 'V861_WRAPPER_SHORT'};$g2Offset+=$g2Read}; $g2Sha=[Security.Cryptography.SHA256]::Create(); try {$g2Actual=([BitConverter]::ToString($g2Sha.ComputeHash($g2Bytes))).Replace('-','').ToLowerInvariant()} finally {$g2Sha.Dispose()}; if($g2Actual -cne $g2Expected){throw 'V861_WRAPPER_SHA'}; & ([ScriptBlock]::Create([Text.UTF8Encoding]::new($false,$true).GetString($g2Bytes))) -ExpectedWrapperSha256 $g2Expected } finally {$g2Stream.Dispose()}
```

预期返回 V861_PUBLICATION_TERMINAL_EVIDENCE_READY。若出现错误或 UNKNOWN，保留现场和原输出并停止重复派发。
