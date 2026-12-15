# Keeper 与 Entry 新候选的交接对照

本轮将既有普通账户 Keeper 诊断组件绑定 V227 的 Entry 诊断映像；它使用合成出生摘要帧和临时诊断流，不生成正式计划，也不启动正式 Native。

首个 `good` 对照中，Keeper 和 Entry 的原始进程终态分别记录退出 2 与 4；两者 stdout／stderr 均记录 EOF。Entry 报 `JOINT_SYNTHETIC_BIRTH_DIGEST_MISMATCH`，其接管的 25 个继承句柄均记录关闭、未解决 0。Keeper 报已知句柄末态 0，发送端及启动副本已关闭，记录 `formal_issuer_qualified=false`。外层验收因期望成功而抛出断言，终态文件保留 **UNKNOWN**；异常发生在外层显式关闭原进程句柄的语句之前，故该关闭返回缺少直接回证。保留全部原始文件与 UNKNOWN，未自动重跑。

静态对照确认：发送侧在重绑定时把帧内合成计划路径改到本轮目录，V227 Entry 诊断分支仍要求 `G2_KEEPER_PLAN_HANDOFF_BUILD_V1/fixture-plan.json`。这两个路径不同足以令帧绑定表达式为 false；回证没有保存该帧的独立原始副本，因此不能据此单独断言摘要部分的内容已通过。诊断路径不代表受保护正式计划。

已在独立 V2 源码中将发送路径恢复为接收端固定的合成路径，并把诊断输出改为 V2 目录；只读确认固定合成路径当前不存在。V2 严格编译成功，50,688 字节，SHA-256 `42f3dab5c53963a705f9020f5f023021656ce9ca8c42a84da7c968b2695a6bb4`。V2 尚未运行。正式发行者的权源、动态受保护计划、来源连续保管与完整资源账继续待证。

## 具名失败费用

本次 Keeper 显式来源请求 **12,579,316 字节**、元数据缓冲请求 99,920 字节、工作 586／收尾 40 次、峰值已知句柄 48；Entry 请求 4,096 字节管道和 1,172 字节元数据缓冲，工作 36／收尾 25 次。与 V208 的另一成功诊断相比，Keeper 来源请求多 550 字节，与诊断 Entry 映像增长 512 字节及输出读取增长 38 字节在数值上相等；两个进程走了不同分支，该差额不是正式成功路径或全局预算上界。外层、加载器、隐式 I/O 和全部失败域仍单列。

首次对照的真实进程状态及结果以上述记录为准。G2 未完成；正式 Native 启动 0 次，剩余 1 次。

- [UNKNOWN 外层及真实进程终态](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_KEEPER_EARLY_CLOSE_REBIND_COMPONENT_V1/good.terminal.json)
- [Entry 原始 stdout](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_KEEPER_EARLY_CLOSE_REBIND_COMPONENT_V1/good-entry-stdout.raw)
- [接收端固定路径](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ENTRY_PENDING_EARLY_CLOSE_FIX_V1/entry_candidate.c:1056)
- [V2 源码及构建](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_KEEPER_EARLY_CLOSE_REBIND_COMPONENT_V2/build.json)
