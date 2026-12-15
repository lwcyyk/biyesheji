# V1084 当前保护来源的 READY 诊断

在原管理员 Windows PowerShell 单次执行。回传终端状态。异常时保留原窗口与输出。

```powershell
if ($PID -ne 14520 -or (Get-Process -Id $PID).StartTime.ToFileTimeUtc().ToString() -cne '134413599898703617') { throw 'V1084_CONSOLE_INSTANCE_CHANGED' }; $g2Path='D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\G2_V1084_NATIVE_V1058_READY_SOURCE_WINDOW_V1\ready_from_existing_console.ps1'; $g2Expected='6d07b41130cccce3ec29d7b865ec1f0593599fa001d711d6f2ddd044957e6b10'; $g2Reader=[IO.BinaryReader]::new([IO.File]::OpenRead($g2Path)); try { if ($g2Reader.BaseStream.Length -ne 13977) { throw 'V1084_WRAPPER_LENGTH' }; $g2Bytes=$g2Reader.ReadBytes(13977); if ($g2Bytes.Length -ne 13977) { throw 'V1084_WRAPPER_SHORT' }; $g2Sha=[Security.Cryptography.SHA256]::Create(); try { $g2Actual=([BitConverter]::ToString($g2Sha.ComputeHash($g2Bytes))).Replace('-','').ToLowerInvariant() } finally { $g2Sha.Dispose() }; if ($g2Actual -cne $g2Expected) { throw 'V1084_WRAPPER_SHA' }; & ([ScriptBlock]::Create([Text.UTF8Encoding]::new($false,$true).GetString($g2Bytes))) -ExpectedWrapperSha256 $g2Expected } finally { $g2Reader.Dispose() }
```
