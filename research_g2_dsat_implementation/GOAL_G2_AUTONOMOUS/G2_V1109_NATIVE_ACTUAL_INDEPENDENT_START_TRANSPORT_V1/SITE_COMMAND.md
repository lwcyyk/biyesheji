# V1109 独立 START 合成引用管道诊断

在原管理员 Windows PowerShell 执行一次。回传终端末行，异常时保留窗口和原始回证。

```powershell
if ($PID -ne 14520 -or (Get-Process -Id $PID).StartTime.ToFileTimeUtc().ToString() -cne '134413599898703617') { throw 'V1109_CONSOLE_INSTANCE_CHANGED' }; $g2Path='D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\G2_V1109_NATIVE_ACTUAL_INDEPENDENT_START_TRANSPORT_V1\start_transport_from_existing_console.ps1'; $g2Expected='0d27a3e180375fc620d2bcba0ad1347fc3a2d4e5c8c10f8559df940a8a4cfc34'; $g2Reader=[IO.BinaryReader]::new([IO.File]::OpenRead($g2Path)); try { if ($g2Reader.BaseStream.Length -ne 13571) { throw 'V1109_WRAPPER_LENGTH' }; $g2Bytes=$g2Reader.ReadBytes(13571); if ($g2Bytes.Length -ne 13571) { throw 'V1109_WRAPPER_SHORT' }; $g2Sha=[Security.Cryptography.SHA256]::Create(); try { $g2Actual=([BitConverter]::ToString($g2Sha.ComputeHash($g2Bytes))).Replace('-','').ToLowerInvariant() } finally { $g2Sha.Dispose() }; if ($g2Actual -cne $g2Expected) { throw 'V1109_WRAPPER_SHA' }; & ([ScriptBlock]::Create([Text.UTF8Encoding]::new($false,$true).GetString($g2Bytes))) -ExpectedWrapperSha256 $g2Expected } finally { $g2Reader.Dispose() }
```
