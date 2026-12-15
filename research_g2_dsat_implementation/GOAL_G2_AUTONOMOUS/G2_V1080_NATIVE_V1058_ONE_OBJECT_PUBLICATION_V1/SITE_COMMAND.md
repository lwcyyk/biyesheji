# V1080 现场保护发布

在原管理员 Windows PowerShell 窗口执行一次。成功时回传 V1080_PUBLICATION_TERMINAL_EVIDENCE_READY。遇到其他状态时回传原始输出并保留现场。

```powershell
if ($PID -ne 14520 -or (Get-Process -Id $PID).StartTime.ToFileTimeUtc().ToString() -cne '134413599898703617') { throw 'V1080_CONSOLE_INSTANCE_CHANGED' }; $g2Path='D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\G2_V1080_NATIVE_V1058_ONE_OBJECT_PUBLICATION_V1\publish_from_existing_console.ps1'; $g2Expected='9d5017f83614e1ca42dc731d76133e8e4734b0c90703b3eaf769469ef2120e01'; $g2Stream=[IO.File]::OpenRead($g2Path); try { $g2Bytes=[byte[]]::new(14535); if($g2Stream.Length -ne $g2Bytes.Length){throw 'V1080_WRAPPER_LENGTH'}; $g2Offset=0; while($g2Offset -lt $g2Bytes.Length){$g2Read=$g2Stream.Read($g2Bytes,$g2Offset,$g2Bytes.Length-$g2Offset); if($g2Read -le 0){throw 'V1080_WRAPPER_SHORT'}; $g2Offset+=$g2Read}; $g2Sha=[Security.Cryptography.SHA256]::Create(); try {$g2Actual=([BitConverter]::ToString($g2Sha.ComputeHash($g2Bytes))).Replace('-','').ToLowerInvariant()} finally {$g2Sha.Dispose()}; if($g2Actual -cne $g2Expected){throw 'V1080_WRAPPER_SHA'}; & ([ScriptBlock]::Create([Text.UTF8Encoding]::new($false,$true).GetString($g2Bytes))) -ExpectedWrapperSha256 $g2Expected } finally {$g2Stream.Dispose()}
```
