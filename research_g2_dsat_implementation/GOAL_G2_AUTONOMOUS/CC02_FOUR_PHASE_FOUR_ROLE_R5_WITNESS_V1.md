# CC02 四角色 R5 重叠窗口的终态证据

## 可证伪的分离声明

输入族是同时包括独立外围、Supervisor、Runner 和一个活动 Probe 的四角色合成范围。具体反例取 Supervisor、Runner、活动 Probe 的峰值分别为 40、100、60 MiB，外围取已实测的 106,258,432 字节工作集峰值。旧 V5 的三个信任域求和为 209,715,200 字节，低于 256 MiB。加入第四角色后为 315,973,632 字节，超过 47,538,176 字节。这里按构造数据证伪三角色见证的外推，未把跨时点数据当成实际同时峰值。

度量为每个重叠角色都有身份绑定的峰值、过限或缺证时拒绝、R2 明示调用和完整证据可回读性。最强常规基线是各进程原对象的 Windows 生命周期峰值保守合计。对于这一反例，它必须查看第四角色，不能用内层成功作替代。本候选沿用该方法，由实际外围本进程在 Supervisor 已退出并确认两路 EOF 后，以一次内核查询覆盖已经结束的四角色并存窗口。先核原独立文件、Supervisor 真实终态和有效内层，才发这一次查询，用同一候选回执物理保存实测值。

只有内联有效分支可发第四角色查询，定位失败分支无法达到它。预测前一轮内联收尾 127 加 1 到 128，定位失败保持 128。若因迟到、内层状态未知、超额或采样失败仍能确认合格，或定位失败能计入此查询，则推翻候选。覆盖的是重叠窗口，采样后的仅外围尾段仍需证明其独立峰值受限。外围首次创建时刻实查若此前未入账，另计工作 1 次和读请求 32 字节。 [V5 峰值合计](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_OUTER_TERMINAL_WITNESS_V5.cs.txt:123>) · [R2 两分支](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_DIRECTORY_SYNC_AND_SECRET_RELEASE_V1.md>) · [实际控制台计量](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_R3_FOUR_ROLE_R5_READONLY_V1.json>)

## 接线与实测

V6 在同一外围进程用 `GetProcessTimes` 取得原生出生时刻。拿到经启封授权且绑定原 Supervisor 句柄的 V4 保管实例后，既有等待、真实退出、双 EOF、启封区核验和内层有效性仍先执行。在内联证据有效时，V6 对当前外围的伪句柄实际调用 `K32GetProcessMemoryInfo`，用内核工作集与私有提交峰值检查四角色重叠。超额时保留合法的内层正文摘要且登记 UNKNOWN。缺峰值时保留未知，未完成或超时观测均沿旧保管门。候选在原 256 字节槽内使用格式 `CC02ORC3`，偏移 188、192、200、208、216 分别写外围 PID、出生 FILETIME、两个峰值、采样单调时标。标志位 32 表示实际已测，标志位 64 表示已核重叠范围达到上限条件。整个回执仍由同一原柄写、同步并读回。物理候选只有在实际按时观察后才能用于后续验收。 [见证 V6](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_OUTER_TERMINAL_WITNESS_V6.cs.txt>) · [保管 V4 接线](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_OUTER_ARM_CUSTODY_V4.cs.txt>)

五项公开对照执行了真实的轻量 .NET 外围、原子进程句柄、双路 EOF 和同柄读回。Runner 与 Probe 的峰值记录为显式夹具输入。通过、仅第四角色超额和晚观察各实发 9 项核心调用。子进程真实退出 37 或内联损坏时分别实发 8 项，均无第四角色查询。仅第四角色超额的输入中，三个内部角色恰在阈值上。过限回执没有验收标记，保持内层原摘要。晚观察分支在截止后没有提供确认或回执摘要。两条等于上限和超过 1 字节的算术通道按阈值拒绝。 [公开实测](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_FOUR_ROLE_R5_WITNESS_ACTUAL_V1.json>)

公开 .NET 外围五项对照观察到的最大工作集和私有提交分别为 29,523,968 和 8,871,936 字节。计数属于夹具，实际四角色环境和包含最后回执的独立尾部峰值仍待实证。Linked V31 候选为 78,848 字节，SHA-256 为 `547bbeb2ff615f9e43d651cf15684b5dd414993e87cf05d723103a382169dc12`，MVID 为 `999ddce2-1e0b-448b-9b2f-e82bfa7508ba`。它保留库形态，未安装为实际执行入口。 [联编候选](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_FOUR_ROLE_R5_CANDIDATE_V1.dll>)

## 计费和实际缺项

| 可达分支 | 原条件收尾 | 外围采样增量 | 现条件收尾 |
|---|---:|---:|---:|
| 有效内联，含其后续过限、提交失败与观察超时 | 127 | 1 | 128 |
| 定位失败或此前已无有效内联 | 128 | 0 | 128 |

外层封存含观察后的预留分别为 10 和 9 次。有效内联分支读取请求增加 80 字节。外围出生 FILETIME 的首次实查计 1 次及 32 字节。沿前账，若实际外围尚未为这项实查付费，工作条件数从 894 到 895。若同时还需另付先前两项 Supervisor 初始身份观察，则为 897。实际启动、双路收集、各阶段真实峰值和未返 I/O 的完整成本均要并入同次证据。当前余量不能代替联合审批。

管理员窗口的冻结只读预检仍未落盘。正式启动 0 次，单次额度保留。G2 继续 active，四角色重叠回执已经有候选归档能力，实际合格入口、采样后尾段及完整 R1–R8 尚缺。 [现场只读预检入口](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_EXISTING_CONSOLE_PREFLIGHT_V1.md:22>)
