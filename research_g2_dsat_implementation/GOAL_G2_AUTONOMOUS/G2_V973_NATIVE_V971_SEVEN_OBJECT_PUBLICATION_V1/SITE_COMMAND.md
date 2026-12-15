# V973 现场保护发布

在已绑定的管理员 Windows PowerShell 窗口复制整行执行一次，成功返回 V973_PUBLICATION_TERMINAL_EVIDENCE_READY。

```powershell
if ($PID -ne 14520 -or (Get-Process -Id $PID).StartTime.ToFileTimeUtc().ToString() -cne '134413599898703617') { throw 'V973_CONSOLE_INSTANCE_CHANGED' }; $g2Path='D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\G2_V973_NATIVE_V971_SEVEN_OBJECT_PUBLICATION_V1\publish_from_existing_console.ps1'; $g2Expected='b221870809c911f9e874df2b11fce3371e2b09afb1d9ff2a90215759f567ed98'; $g2Stream=[IO.File]::OpenRead($g2Path); try { $g2Bytes=[byte[]]::new(16322); if($g2Stream.Length -ne $g2Bytes.Length){throw 'V973_WRAPPER_LENGTH'}; $g2Offset=0; while($g2Offset -lt $g2Bytes.Length){$g2Read=$g2Stream.Read($g2Bytes,$g2Offset,$g2Bytes.Length-$g2Offset); if($g2Read -le 0){throw 'V973_WRAPPER_SHORT'}; $g2Offset+=$g2Read}; $g2Sha=[Security.Cryptography.SHA256]::Create(); try {$g2Actual=([BitConverter]::ToString($g2Sha.ComputeHash($g2Bytes))).Replace('-','').ToLowerInvariant()} finally {$g2Sha.Dispose()}; if($g2Actual -cne $g2Expected){throw 'V973_WRAPPER_SHA'}; & ([ScriptBlock]::Create([Text.UTF8Encoding]::new($false,$true).GetString($g2Bytes))) -ExpectedWrapperSha256 $g2Expected } finally {$g2Stream.Dispose()}
```
