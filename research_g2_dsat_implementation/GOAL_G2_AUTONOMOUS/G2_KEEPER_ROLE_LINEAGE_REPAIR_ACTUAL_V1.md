# Keeper 角色身份一致性隔离修复

在独立候选目录中，将跨报告身份检查接入 `g2_keeper_join_claimed_receipts`，原候选和历史回证保持原字节。检查采用已有 JSON 字段：Root 报告中的 S PID／创建时间必须与 S 报告的 `before_own_report.self` 一致；S 的子进程 PID 必须区别于同时存活的 Root 和 S，子进程创建及退出须落在 S 生命周期内。缺字段、身份不符或时间无法确认时拒绝合入。此检查使用现有进程身份事实，不增加研究机制。

## 组件结果

V2 独立组件沿用 V200 的角色解析和四路快照合入，得到以下实际结果：

| 项目 | 结果 |
| --- | --- |
| 历史样本的原解析 | 2 个形状通过、25 个错误形状拒绝，与 V200 一致 |
| 历史组合的新增身份检查 | 拒绝：缺 S 自报且 S／P 身份相同 |
| 有效身份及时间形状 | 1 个通过 |
| 缺字段、身份冲突、时间错配、重复字段 | 10 个拒绝 |
| 修正 S/P 身份并补齐 S 自报的完整合成报告与四路快照 | 组合通过 |

组件原进程 PID 52828，以同一原柄核对出生与退出，退出码 0；stdout、stderr 各自到 EOF，已知句柄终态 0，正式 Native 启动 0。角色报告与流身份为合成数据，物理文件元数据沿用既有组件；该结果未覆盖受保护报告原件、声明读回或真实发行者。

## 构建与费用

隔离 Entry 诊断版和发行候选均以 `/W4 /WX` 编译成功；现有准入及分配组件自检通过，发行版诊断入口与缺参路径按预期拒绝。所有五个组件进程均有原柄终态及双 EOF。发行候选 247,808 字节，SHA-256 `b38dcbff7bfd1fb441520c59eaebbeee429034fb2578881222d971eb308138fb`，PE `SizeOfImage` 为 1,454,080 字节，尚未发布。它比 V199 的 Entry 候选增加 1,024 个文件字节，映像范围不变。

若 V199 的 32 MiB 条件账确实包含一次旧 Entry 完整读、其他假设与费用不变，则本文件增长使该账面余量从 32,893 减至 31,869 字节。新增 JSON 扫描、栈、时间、异常及所有仍未计价的来源／失败费用没有因此得到证明；该数字只是条件算术。报告格式和原文保持，检查增加解析工作；实际受保护读回、完整运行时与联合预算仍待实测或证明。

## 当前状态

候选仍受发行者及父来源资格门约束。真实受保护 Root/S 报告、声明和完整 `g2_keeper_join_claimed_receipts` 正向读回尚未验证；P/H/L/W 和 B–H、R1–R8、2 MiB／32 MiB 同次全路径预算仍待证。正式 Native 启动 0 次、剩余 1 次，完整 G2 未完成。

- [隔离检查源码](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_KEEPER_LINEAGE_REPAIR_CANDIDATE_V1/g2_keeper_role_lineage_v1.h)，SHA-256 `7e316dbba0fd8685ab2f0dbf2e9a5d7485feda37f88b40a15a4848fad43452b8`。
- [合成组合组件回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_KEEPER_LINEAGE_REPAIR_CANDIDATE_V1/terminal_v2.json)与[Entry 自检](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_KEEPER_LINEAGE_REPAIR_CANDIDATE_V1/verify.terminal.json)。
- [候选构建记录](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_KEEPER_LINEAGE_REPAIR_CANDIDATE_V1/builds.json)。
