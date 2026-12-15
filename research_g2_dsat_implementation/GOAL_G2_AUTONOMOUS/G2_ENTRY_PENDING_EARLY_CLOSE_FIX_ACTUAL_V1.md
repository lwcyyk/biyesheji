# Entry 已确认关闭的继承句柄登记修复

## 已复现的问题

现有 Entry 的 `g2_root_birth_move_providers` 在发出每个窄权限副本并确认继承属性后，关闭原继承句柄。结束时 `g2_pending_register_remaining` 遇到已关闭条目会增加 `unresolved` 并设 UNKNOWN；`hold` 还会复用已关闭表项，因此仅按当前原始句柄值搜索不能可靠追溯此前关闭。

使用原 Entry 函数和两个真实事件句柄：未提前关闭时，收尾登记／释放均通过，关闭 2、未解决 0；一个句柄提前成功关闭时，收尾登记和 `release_all` 返回 false，虽然最后确认关闭 2 个句柄，仍记录未解决 1、UNKNOWN。两次原进程均退出 0、双 EOF。此复现覆盖一个真实已确认关闭的场景；正式发行链当前被其他资格门阻止。

## 隔离修复与实际组件

候选在继承向量中增加逐项 `early_closed`。来源转交调用包装器：核对该句柄属于尚未记录的继承来源，只有 `close_held` 返回成功后才记录这一项。收尾对已确认项目使用保存的结果，其余句柄仍按原流程登记、关闭和计数。重复／不匹配身份保持失败与 UNKNOWN；未发出或返回不明的关闭不会被记为成功。发行资格门保留。

23 个真实继承句柄的组件中，实际复用 11 对来源元数据／映射节与现有 `g2_root_birth_move_providers`：正常分支 22 个来源转交、66 次工作调用，已确认提前关闭 22，最终关闭 23、未解决 0、活体 0；首个复制后预算不足分支保留 UNKNOWN，最终 23 个继承句柄均取得关闭记录。另一个直接关闭预算门对照在调用前拒绝，提前关闭标记为 0，后续收尾确认关闭 2 个句柄。独立组件原柄终态、退出码 0 与 stdout/stderr EOF 均有回证，11 个父端来源守卫保持至子进程终态。

这些对照未实际触发 `CloseHandle` 已发出而返回不明的系统故障；该路径仍须独立验证。组件未创建真实 Root、发行者或 Job，也未证明完整正式链的代际／失败路径。

## 构建和预算增量

发行候选为 **248,320 字节**、SHA-256 `c85f02378a57587c8ac0adc56e9ec42852821f83abbeb84e59f0283604dddac0`；诊断候选为 261,632 字节、SHA-256 `2e2fb93c1b3924d5f049b59f89249d8ae0d86c38f5900e5096d76b61d2e367ce`。两种候选严格编译成功，既有准入／分配自检和发行入口拒绝对照通过。x64 实测 `G2PendingGrants` 为 256 字节，较原布局 232 字节增加 **24 字节**；成功转交具名组件仍计 66 个工作调用，新增内存循环的时间上界待计。

相对前一发行 Entry，文件增加 **512 字节**。若沿用 V225 的条件来源账、恰含一次 Entry 完整读取且其他条件不变，30,333 字节余量变为 **29,821 字节**；它仍是条件算术，未覆盖全部来源与失败路径。新 Entry 尚未发布，也未与实际 Keeper 发行者、动态计划、Root/S 和完整 R1–R8、2 MiB／32 MiB 证据重绑定。

首次基线及转交夹具各有一次严格编译警告失败，修正夹具初始化后的输出和原失败记录均保留。正式 Native 启动 0 次，剩余 1 次，G2 未完成。

- [原实现对照](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ENTRY_PENDING_EARLY_CLOSE_FIX_V1/baseline.terminal.json)
- [真实来源句柄转交](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ENTRY_PENDING_EARLY_CLOSE_FIX_V1/terminal.json)
- [关闭前预算拒绝](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ENTRY_PENDING_EARLY_CLOSE_FIX_V1/close_budget.terminal.json)
- [结构体布局](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ENTRY_PENDING_EARLY_CLOSE_FIX_V1/layout.terminal.json)
- [候选 Entry](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ENTRY_PENDING_EARLY_CLOSE_FIX_V1/entry_candidate.c) · [转交接线](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ENTRY_PENDING_EARLY_CLOSE_FIX_V1/g2_native_root_birth_v3.h) · [构建与自检](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ENTRY_PENDING_EARLY_CLOSE_FIX_V1/verify.terminal.json)
