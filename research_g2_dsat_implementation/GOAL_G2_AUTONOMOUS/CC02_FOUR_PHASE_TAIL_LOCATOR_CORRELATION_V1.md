# CC02 收尾分支与定位失败证据

## 核验对象和可证伪边界

输入族为固定 Receiver V18 的内联最终回报、最大 99,168 字节的定位正文，以及缺独立终态、缺任一路 EOF、缺阶段链、正文短读和摘要错误。具体对照是同一公开原柄上的完整定位正文和少一个字节的文件。度量为实际定位读取请求、摘要与长度判定、是否能确证完整正文，以及这次读取是否与真实成功回报同次发生。现有强常规文件证据核查需要读取完整给定区间并计算摘要。源码预测在四个前置都满足时发一笔 99,169 字节请求，完整正文通过和损坏拒绝都必须计入这一笔。缺任一前置只保留定位字段，发零次正文读取。夹具直接调用当前源码取证方法，没有引入新的生产机制。

Runner V24 仅在仍有 pending 阶段且已见非空 stderr 时选择定位，走应保全的大失败正文路径。Receiver V18 的成功条件要求非定位。对照源为当前冻结 Runner V24、Receiver V18 和外围见证 V5。任何样本若显示定位正文被成功回报分支采用，或应验正文却零次读取，必须撤回此次分账。 [Runner 定位发送](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_RUNNER_V24.ps1:349>) · [Receiver 结果判定](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_SUPERVISOR_V18.ps1:636>)

## 局部回证

冻结 Receiver V18 的定位方法在公开源上通过八项对照。最大完整正文读回为 99,168 字节，按一笔 99,169 字节请求计费，摘要正确才置 `journalChecked=true`。短 1 字节和摘要失配都实际发出同一读请求并返回 `JOURNAL_RANGE_DIGEST`，未确认正文。缺定位、阶段链、原终态或任一路 EOF 的五项均为零读取。夹具直接使用原方法与原计量器，门条件是单元输入，两个自有文件均由创建原柄回收。它只实测定位方法，不证明实际子进程、完整失败路径或联合资源。 [八项原始结果](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_TAIL_LOCATOR_CORRELATION_ACTUAL_V1.json>)

## 可达分支的条件账

Receiver 收尾按末阶段原柄终态、峰值和释放 5 次，最终确认与正文或定位摘要 2 次，两路 EOF 2 次，Worker 终态与峰值 4 次，两路关闭 2 次，内层写、同步与截止观察 3 次。合计 18 次。定位正文实际回读才增 1 次。该回读要等 Worker 终态、阶段链和双 EOF 都确认完毕。定位分支无法成为 Receiver 的成功回报。外围在这一分支仍有真实退出、峰值及封存义务，不能把其请求扣除。 [Receiver 最终分支](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_SUPERVISOR_V18.ps1:601>) · [外围真实终态检查](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_OUTER_TERMINAL_WITNESS_V5.cs.txt:103>)

| 收尾账口径 | Probe | Runner | Receiver | 入口 | 外围封存及两闭 | 合计 |
|---|---:|---:|---:|---:|---:|---:|
| 内联成功条件 | 70 | 26 | 18 | 3 | 11 | 128 |
| 定位失败条件 | 70 | 26 | 19 | 3 | 11 | 129 |

保留失败路径的 129 次上界及此前 128 次硬限。当前证据能解释成功路径为何少一次，但短读和坏摘要都消耗真实调用，不能将失败正文验证冲销。整案仍缺实际外围的双流、关闭、保管和进程并存证据。正常段沿上轮条件结果 896，既往预检命令的现场派发和实际回证此次均未发现。无源码改动，正式四阶段、凭据读取和保护区写入均为 0。 [正常段前证](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_FRESH_MASTER_ARM_V1.md>) · [管理员活体预检](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_EXISTING_CONSOLE_PREFLIGHT_V1.md:22>)
