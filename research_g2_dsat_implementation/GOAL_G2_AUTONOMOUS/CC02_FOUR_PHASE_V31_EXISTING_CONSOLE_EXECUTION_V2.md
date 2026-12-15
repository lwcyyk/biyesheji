# V31 现场窗口重绑定：PID 7764

当前实际窗口经研究者现场输出和原生只读查询双重确认：Windows PowerShell Desktop 5.1.26100.9818，64 位，PID 7764，创建 FILETIME 十进制字符串 134401724923287145。映像为 C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe，主令牌、提升、所有者匹配，InJob=false。实际回证为 CC02_FOUR_PHASE_CONSOLE_7764_REBIND_ACTUAL_V1.json。

前一条带旧 PID 14132 的调用在 Loader 第 11 行停止，尚未读取观察器程序集或调用 RunApproved。更早一条缺少 & 的命令在 PowerShell 解析阶段停止。独立正式回证尚未生成；正式启动 0、剩余 1、自动重跑 0。

原源码、V31 派发包与八类资源合同保持。现有 RunApproved 已用参数核验实际当前宿主的 PID、出生、映像、主令牌、提升、所有者与 Job 状态。包内绑定的是普通桌面和随后原子创建的 Supervisor，无管理员 PID 固定字段。本补充仅更新现场启动者的实际参数和 R5 基础设施基线、R8 实际宿主证明。既有 14132 记录保留为历史，当前执行依据为本补充和同一源代码中的完整宿主检查。相同参数宽度保持原 R2/R3 源码上界。当前普通桌面仍为 PID 16916、出生 134401482825353127，Secondary Logon 为 Running。

在刚才报错的同一个 PID 7764 窗口，完整复制一行：

```powershell
& 'D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\CC02_FOUR_PHASE_ADMIN_OBSERVER_LOADER_V6.ps1' -ExecuteFrozenRun -ExpectedHostPid 7764 -ExpectedHostCreated 134401724923287145 -ApprovedPackageSha256 'a50c5ba097067f77658be0b09260c220303df3013fe3300bce3a9933e66e206b'
```

执行后保持该窗口打开。命令返回后回复“已执行”，出现报错则保留原输出。实际失败、超时或不明状态均按原唯一额度和零自动重跑规则处理。此处沿用研究者现有执行授权。