# V847 管理员保护发布

在已绑定的管理员 Windows PowerShell 窗口中粘贴下面整行并执行一次。控制台 PID 为 11848。命令仅新增两份固定代码和独立终态回证。完成后回传最后一行，错误则原样回传。

```powershell
$g2Path='D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\G2_V847_R47_REFUSAL_ARCHIVE_PAIR_PUBLICATION_V1\publish_from_existing_console.ps1'; $g2Expected='3ef850a303b3ef4676d4b39aff58f65e829893b80af115d93b07a83b5cd85570'; $g2Stream=[IO.FileStream]::new($g2Path,[IO.FileMode]::Open,[IO.FileAccess]::Read,[IO.FileShare]::Read); try { $g2Bytes=[byte[]]::new(15319); if($g2Stream.Length -ne $g2Bytes.Length){throw 'V847_WRAPPER_LENGTH'}; $g2Offset=0; while($g2Offset -lt $g2Bytes.Length){$g2Read=$g2Stream.Read($g2Bytes,$g2Offset,$g2Bytes.Length-$g2Offset); if($g2Read -le 0){throw 'V847_WRAPPER_SHORT'};$g2Offset+=$g2Read}; $g2Sha=[Security.Cryptography.SHA256]::Create(); try {$g2Actual=([BitConverter]::ToString($g2Sha.ComputeHash($g2Bytes))).Replace('-','').ToLowerInvariant()} finally {$g2Sha.Dispose()}; if($g2Actual -cne $g2Expected){throw 'V847_WRAPPER_SHA'}; & ([ScriptBlock]::Create([Text.UTF8Encoding]::new($false,$true).GetString($g2Bytes))) -ExpectedWrapperSha256 $g2Expected } finally {$g2Stream.Dispose()}
```

预期返回 V847_PUBLICATION_TERMINAL_EVIDENCE_READY。出现错误或 UNKNOWN 后保留原输出，停止重复派发。
