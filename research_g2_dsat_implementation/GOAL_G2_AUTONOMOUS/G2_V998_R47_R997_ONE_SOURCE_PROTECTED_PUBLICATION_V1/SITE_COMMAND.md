# V998 R47 R997 单文件保护发布

在 PID 14520 的同一个管理员 Windows PowerShell 窗口执行整行一次。

```powershell
if ($PID -ne 14520 -or (Get-Process -Id $PID).StartTime.ToFileTimeUtc().ToString() -cne '134413599898703617') { throw 'V998_CONSOLE_INSTANCE_CHANGED' }; $g2Path='D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\G2_V998_R47_R997_ONE_SOURCE_PROTECTED_PUBLICATION_V1\publish_from_existing_console.ps1'; $g2Expected='f6167a1976547a7aeec18b4ce848a0a6c84b52f9aad2ae09469d4d73b0c81ef2'; $g2Stream=[IO.File]::OpenRead($g2Path); try { $g2Bytes=[byte[]]::new(15849); if($g2Stream.Length -ne $g2Bytes.Length){throw 'V998_WRAPPER_LENGTH'}; $g2Offset=0; while($g2Offset -lt $g2Bytes.Length){$g2Read=$g2Stream.Read($g2Bytes,$g2Offset,$g2Bytes.Length-$g2Offset); if($g2Read -le 0){throw 'V998_WRAPPER_SHORT'}; $g2Offset+=$g2Read}; $g2Sha=[Security.Cryptography.SHA256]::Create(); try {$g2Actual=([BitConverter]::ToString($g2Sha.ComputeHash($g2Bytes))).Replace('-','').ToLowerInvariant()} finally {$g2Sha.Dispose()}; if($g2Actual -cne $g2Expected){throw 'V998_WRAPPER_SHA'}; & ([ScriptBlock]::Create([Text.UTF8Encoding]::new($false,$true).GetString($g2Bytes))) -ExpectedWrapperSha256 $g2Expected } finally {$g2Stream.Dispose()}
```
