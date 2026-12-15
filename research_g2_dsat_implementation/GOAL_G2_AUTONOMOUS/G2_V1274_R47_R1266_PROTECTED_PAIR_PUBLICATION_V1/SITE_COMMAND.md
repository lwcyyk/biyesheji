# V1274 一次保护发布

限原管理员 Windows PowerShell 窗口 PID 14520，创建时刻 134413599898703617。仅创建配对源码和独立退出回证，不启动任何正式回归。保留原文件和失败现场，出现任何错误均停止。

```powershell
$f='D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\G2_V1274_R47_R1266_PROTECTED_PAIR_PUBLICATION_V1\publish_from_existing_console.ps1'; $h='24413434e80b4a7720fda552f3f66d38db95849c63a5e172f2a8c645ef99c0ee'; $s=[IO.File]::OpenRead($f); try { if($s.Length -ne 16534 -or (Get-FileHash -InputStream $s -Algorithm SHA256).Hash -ine $h){throw 'V1274_SOURCE_CHANGED'}; & $f -ExpectedWrapperSha256 $h } finally { $s.Dispose() }
```

一次成功标记为 V1274_PUBLICATION_TERMINAL_EVIDENCE_READY。发布后须由普通入口独立回读。首次失败或状态不明时不得重发。
