# V785 V784 驱动与管理器保护发布

在 PID 11848 的原管理员 Windows PowerShell 窗口执行整行一次。成功末行为 V785_PUBLICATION_TERMINAL_EVIDENCE_READY。若报错，保留现场并回传原样输出。

```powershell
$g2Wrapper='D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\G2_V785_NATIVE_V784_PAIRED_PUBLICATION_V1\publish_from_existing_console.ps1'; $g2Stream=[IO.FileStream]::new($g2Wrapper,[IO.FileMode]::Open,[IO.FileAccess]::Read,[IO.FileShare]::Read); try { $g2Bytes=[byte[]]::new(15087); if($g2Stream.Length -ne $g2Bytes.Length){throw 'V785_WRAPPER_LENGTH'}; $g2Offset=0; while($g2Offset -lt $g2Bytes.Length){$g2Read=$g2Stream.Read($g2Bytes,$g2Offset,$g2Bytes.Length-$g2Offset); if($g2Read -le 0){throw 'V785_WRAPPER_SHORT'}; $g2Offset+=$g2Read}; $g2Sha=[Security.Cryptography.SHA256]::Create(); try {$g2Hash=([BitConverter]::ToString($g2Sha.ComputeHash($g2Bytes))).Replace('-','').ToLowerInvariant()} finally {$g2Sha.Dispose()}; if($g2Hash -cne 'ca4d5a9e82d91609d25da7193250258d44de3f65ca2b0b30d8b6b70624490744'){throw 'V785_WRAPPER_SHA'}; & ([ScriptBlock]::Create([Text.UTF8Encoding]::new($false,$true).GetString($g2Bytes))) -ExpectedWrapperSha256 $g2Hash } finally {$g2Stream.Dispose()}
```
