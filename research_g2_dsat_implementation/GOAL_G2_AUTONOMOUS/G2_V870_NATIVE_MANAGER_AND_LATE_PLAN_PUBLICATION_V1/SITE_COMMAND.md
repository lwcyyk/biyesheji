# V870 两件代码保护发布

在 PID 32396 的现有管理员 Windows PowerShell 复制整行执行一次。预计最后一行是 `V870_PUBLICATION_TERMINAL_EVIDENCE_READY`。若报错或 UNKNOWN，回传原输出并保留现场。

```powershell
$g2Path='D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\G2_V870_NATIVE_MANAGER_AND_LATE_PLAN_PUBLICATION_V1\publish_from_existing_console.ps1'; $g2Expected='f46215f0f979d54df49b80edd5338cc08a5c9c1e776594c7b8bc9a193a311e28'; $g2Stream=[IO.FileStream]::new($g2Path,[IO.FileMode]::Open,[IO.FileAccess]::Read,[IO.FileShare]::Read); try { $g2Bytes=[byte[]]::new(15618); if($g2Stream.Length -ne $g2Bytes.Length){throw 'V870_WRAPPER_LENGTH'}; $g2Offset=0; while($g2Offset -lt $g2Bytes.Length){$g2Read=$g2Stream.Read($g2Bytes,$g2Offset,$g2Bytes.Length-$g2Offset); if($g2Read -le 0){throw 'V870_WRAPPER_SHORT'};$g2Offset+=$g2Read}; $g2Sha=[Security.Cryptography.SHA256]::Create(); try {$g2Actual=([BitConverter]::ToString($g2Sha.ComputeHash($g2Bytes))).Replace('-','').ToLowerInvariant()} finally {$g2Sha.Dispose()}; if($g2Actual -cne $g2Expected){throw 'V870_WRAPPER_SHA'}; & ([ScriptBlock]::Create([Text.UTF8Encoding]::new($false,$true).GetString($g2Bytes))) -ExpectedWrapperSha256 $g2Expected } finally {$g2Stream.Dispose()}
```
