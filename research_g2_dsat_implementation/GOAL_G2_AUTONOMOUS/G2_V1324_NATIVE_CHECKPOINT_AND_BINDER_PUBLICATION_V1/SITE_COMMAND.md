# V1324 四件 Native 源码保护发布

仅限原管理员 Windows PowerShell 窗口 PID 14520，创建时间 134413599898703617。仅执行一次，保留相同窗口与回证。此步骤只复制四份固定源码和一份独立退出回证，正式运行继续保留。

```powershell
if ($PID -ne 14520 -or (Get-Process -Id $PID).StartTime.ToFileTimeUtc().ToString() -cne '134413599898703617') { throw 'V1324_CONSOLE_INSTANCE_CHANGED' }; $g2Path='D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\G2_V1324_NATIVE_CHECKPOINT_AND_BINDER_PUBLICATION_V1\publish_from_existing_console.ps1'; $g2Expected='3becfced46dd1b7a5202401b232d4d3e8e269182e2cd37f416a21e61a3f6e990'; $g2Reader=[IO.BinaryReader]::new([IO.File]::OpenRead($g2Path)); try { if ($g2Reader.BaseStream.Length -ne 14753) { throw 'V1324_WRAPPER_LENGTH' }; $g2Bytes=$g2Reader.ReadBytes(14753); if ($g2Bytes.Length -ne 14753) { throw 'V1324_WRAPPER_SHORT' }; $g2Sha=[Security.Cryptography.SHA256]::Create(); try { $g2Actual=([BitConverter]::ToString($g2Sha.ComputeHash($g2Bytes))).Replace('-','').ToLowerInvariant() } finally { $g2Sha.Dispose() }; if ($g2Actual -cne $g2Expected) { throw 'V1324_WRAPPER_SHA' }; & ([ScriptBlock]::Create([Text.UTF8Encoding]::new($false,$true).GetString($g2Bytes))) -ExpectedWrapperSha256 $g2Expected } finally { $g2Reader.Dispose() }
```

成功标记为 `V1324_PUBLICATION_TERMINAL_EVIDENCE_READY`。请保留输出。遇到错误、状态不明或窗口重建，请保留原样并停止，禁止重发。若已通过合并入口执行本项，直接复用该次回证。
