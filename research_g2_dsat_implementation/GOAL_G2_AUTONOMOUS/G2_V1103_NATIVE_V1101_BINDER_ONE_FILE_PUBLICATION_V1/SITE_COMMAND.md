# V1103 单文件保护发布

在原管理员 Windows PowerShell 窗口执行一次。回传末行，异常时保留窗口和回证。

```powershell
if ($PID -ne 14520 -or (Get-Process -Id $PID).StartTime.ToFileTimeUtc().ToString() -cne '134413599898703617') { throw 'V1103_CONSOLE_INSTANCE_CHANGED' }; $g2Path='D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\G2_V1103_NATIVE_V1101_BINDER_ONE_FILE_PUBLICATION_V1\publish_from_existing_console.ps1'; $g2Expected='d192a1a9408b48760c0603070af41f0c051562478b40b50474220affa90798bb'; $g2Reader=[IO.BinaryReader]::new([IO.File]::OpenRead($g2Path)); try { if ($g2Reader.BaseStream.Length -ne 14553) { throw 'V1103_WRAPPER_LENGTH' }; $g2Bytes=$g2Reader.ReadBytes(14553); if ($g2Bytes.Length -ne 14553) { throw 'V1103_WRAPPER_SHORT' }; $g2Sha=[Security.Cryptography.SHA256]::Create(); try { $g2Actual=([BitConverter]::ToString($g2Sha.ComputeHash($g2Bytes))).Replace('-','').ToLowerInvariant() } finally { $g2Sha.Dispose() }; if ($g2Actual -cne $g2Expected) { throw 'V1103_WRAPPER_SHA' }; & ([ScriptBlock]::Create([Text.UTF8Encoding]::new($false,$true).GetString($g2Bytes))) -ExpectedWrapperSha256 $g2Expected } finally { $g2Reader.Dispose() }
```
