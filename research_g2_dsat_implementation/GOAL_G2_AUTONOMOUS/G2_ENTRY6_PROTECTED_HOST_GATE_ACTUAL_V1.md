# Entry6 保护副本的实际宿主拒绝

提升观察器分别对 `--await-protected-plan` 和 `--dispatch-protected-plan` 发起一次固定预检。每次均先对 V118 的保护副本进行完整 SHA-256 校验，以原文件柄保管到子进程终态。每个 Entry6 原进程挂起时均核到实际保护映像路径、同账户提升主令牌和已有 Job 成员身份，再通过原线程柄恢复。

| 预检 | 原进程 PID | 创建／退出 FILETIME | 退出 | 结果 |
| --- | ---: | --- | ---: | --- |
| 等待计划入口 | 45488 | `134404454485963325`／`134404454486556620` | 2 | `NATIVE_ADMISSION_REJECTED` |
| 带原因的派发入口 | 49864 | `134404455090845298`／`134404455091286939` | 2 | `ENTRY_EXPECTED_HOST_AUTHORITY` |

带原因的入口回证显示 `create_issued=false`、`resume_issued=false`，原始流身份仍为空。外层挂起时和原进程身份回证均观察到该进程继承 Job。回报码将主令牌准备和 Job 判断归入同一宿主权限门，回证没有单列该次 `IsProcessInJob` 的返回值。当前结果证明这一路径在实际宿主权限门关闭；外部原柄证明该子进程在恢复前已位于 Job 中。

两次原进程均有独立退出码及 stdout／stderr 原始字节，观察器均记录两路 EOF 和句柄关闭。此处的管道采集器将 `ReadFile` 返回空或 `PeekNamedPipe` 返回 Win32 109 视作 EOF，结果记录不区分两种接口路径。两个观察器的已知末态句柄均为 0。保护源原柄各自持续到对应原进程终态。

两个入口预检均读取计划 0 次，未创建 Root、S、P 或新 Job。正式 Native 启动仍为 0，剩余 1 次。当前工具启动的提升进程继承 Job，正式派发仍需要在实际无 Job 的受信宿主完成来源和资源资格；这些预检不消费正式额度。

- [等待计划入口原始回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ENTRY6_PROTECTED_PREFLIGHT_IN_JOB_ACTUAL_V1.json)
- [派发入口原因及原进程回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ENTRY6_PROTECTED_DISPATCH_JOB_GATE_ACTUAL_V1.json)
- [派发入口 stdout 原字节](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ENTRY6_PROTECTED_DISPATCH_JOB_GATE_STDOUT.raw)
