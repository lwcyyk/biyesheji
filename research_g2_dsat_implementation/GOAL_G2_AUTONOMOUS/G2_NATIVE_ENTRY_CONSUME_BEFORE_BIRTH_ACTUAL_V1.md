# Native 入口持久消费与创建门

新增的入口消费模块以已绑定目录原柄建立 `ENTRY_consumed.json`。标记采用 `CREATE_NEW`，绑定目录 File ID、计划摘要、清单摘要，以及当前入口的 PID 和出生 FILETIME。文件同步后，在原柄上回到文件开头，核对同一物理 ID、精确长度、完整 SHA-256 和 EOF。再同步目录并用原柄复核目录身份。全部成功时，创建门接受同一入口和同一挂起启动准备的内存见证。原标记柄继续留到原子进程和 Job 终态。

| 实际合成路径 | 观测结果 |
| --- | --- |
| 尚无消费见证、改用另一启动准备 | 两项均拒绝，创建调用未发出 |
| 唯一正向路径 | 文件及目录同步返回，同柄读回 397 字节，随后创建并恢复 1 个合成子进程 |
| 同一原进程与 Job 收尾 | 退出 0，活跃数和 PID 清单归零，6 路封存通过，末态已知句柄 0 |
| 另一进程重开正常槽 | 同一目录 ID，Win32 80，子进程启动 0 次，原标记摘要一致 |
| 空标记失败分支 | `CREATE_NEW` 已成功，预算门在正文写入前拒绝，消费状态保持 UNKNOWN，空原件保留 |
| 另一进程重开空标记槽 | 同一目录 ID，Win32 80，子进程启动 0 次，空原件保留 |

所有四个外层进程均退出 0，记录显示对应正向或负向验收判据成立。正向外层选定工作／收尾调用为 203／124，峰值 29 柄。标记创建到最后目录身份确认实测 21 次调用。现有固定 JSON 字段及 PID、FILETIME 的最大十进制宽度给出 404 字节正文上界。同柄读回加 EOF 最多请求 405 字节。正式受保护路径的目录和标记访问检查、原柄终态复核及失败收尾须纳入联合账。

本结果覆盖普通工作区的 Windows 目录同步返回和进程重建后的拒绝。真实保护目录权源、系统重启或断电下的持久性、正式计划前缀及合并回证仍需各自证据。Native 入口 V3 与 V107 夹具原字节保留。正式入口的调用接线仍待受信加载、真实宿主及整个运行资源条件核验。

正式 Native、原 R56、原 28／54 本轮启动均为 0，正式 Native 仍余 1 次。已完成的 CC02 两案证据继续复用，G2 保持 active。

- [持久消费与创建门源码](D:/毕业设计/auth-lifecycle/native/g2_native_entry_consume_v1.h)
- [四个进程的实际回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ROOT_BIRTH_CONSUME_BUILD_V1/component.json)
- [正向原标记](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ROOT_BIRTH_CONSUME_BUILD_V1/slot/ENTRY_consumed.json)
- [空标记后的重开回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ROOT_BIRTH_CONSUME_BUILD_V1/reopen-partial.stdout.raw)
