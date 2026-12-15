# V1093 空 Y Job 的工作集限制现场对照

在原管理员 Windows PowerShell 窗口执行一次。返回末行，异常时保留窗口与原始回证。

```powershell
if ($PID -ne 14520 -or (Get-Process -Id $PID).StartTime.ToFileTimeUtc().ToString() -cne '134413599898703617') { throw 'V1093_CONSOLE_INSTANCE_CHANGED' }; $g2Path='D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\G2_V1093_NATIVE_Y_SCOPED_R5_EXISTING_CONSOLE_V1\run_from_bound_console.ps1'; $g2Expected='034d1fec9f7bb1308d825433c474d83fce993f7d5382327d6e550a8eb1925e8d'; $g2Reader=[IO.BinaryReader]::new([IO.File]::OpenRead($g2Path)); try { if ($g2Reader.BaseStream.Length -ne 8598) { throw 'V1093_WRAPPER_LENGTH' }; $g2Bytes=$g2Reader.ReadBytes(8598); if ($g2Bytes.Length -ne 8598) { throw 'V1093_WRAPPER_SHORT' }; $g2Sha=[Security.Cryptography.SHA256]::Create(); try { $g2Actual=([BitConverter]::ToString($g2Sha.ComputeHash($g2Bytes))).Replace('-','').ToLowerInvariant() } finally { $g2Sha.Dispose() }; if ($g2Actual -cne $g2Expected) { throw 'V1093_WRAPPER_SHA' }; & ([ScriptBlock]::Create([Text.UTF8Encoding]::new($false,$true).GetString($g2Bytes))) -ExpectedWrapperSha256 $g2Expected } finally { $g2Reader.Dispose() }
```
