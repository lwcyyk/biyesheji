# R56 ROOT 父目录的实际身份与固定对照

对拟用 ROOT 路径的四级现有父目录，使用 V246 候选的 SDK `open`／`identity` 和 `Protection.ancestors`。夹具先逐一发现实际身份并关闭发现柄，再以这些身份作为本地输入打开并同时持有四个目录；各持有柄再次查询得到相同身份。四个目录均通过当前对象形状和最终路径检查。

| 目录 | 卷号与 File ID 组合值 |
| --- | --- |
| `D:\` | `ea66413a6641093105000000000005000000000000000000` |
| `D:\毕业设计` | `ea66413a66410931901d0300000003000000000000000000` |
| `D:\毕业设计\research_g2_dsat_implementation` | `ea66413a664109315ffe1800000002000000000000000000` |
| `D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS` | `ea66413a66410931a73c1b00000002000000000000000000` |

前后查询时正式 `R56_ROOT_QUALIFICATION_V1` 目录均未出现；本次未创建该目录。SDK 跟踪的四个持有柄在对照后均关闭，已跟踪活体与保留句柄归零。具名发现、固定、二次同柄查询及关闭总计 **64 次 I/O／Win32 charge、12,960 个请求字节、64 次时钟 charge**；解释器、SDK 装载、两个路径存在检查及外层退出费用另计。发现与固定之间存在关闭／重开间隔，本记录用于实际身份样本和函数行为对照，不能作为跨阶段连续保管或独立发行者的证明。

执行发生在普通账户夹具，仅查询现有目录；未读取凭据、改 ACL、创建 ROOT 或启动正式 Native。实际发行者仍需独立确定父目录预绑定、在使用窗口持续持有对象并完成受保护 ROOT 创建；ROOT 源码、运行时、2 MiB／32 MiB 及完整 R1–R8 继续待证。正式 Native 上次登记启动 0 次、剩余 1 次。

- [目录身份与逐项计数](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_ROOT_ANCESTOR_PIN_COMPONENT_V1/actual.json)
- [实际候选方法对照程序](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_ROOT_ANCESTOR_PIN_COMPONENT_V1/probe.py)
