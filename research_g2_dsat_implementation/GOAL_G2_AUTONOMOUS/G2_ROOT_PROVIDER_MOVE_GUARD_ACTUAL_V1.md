# Root 来源句柄逐个转交：组件回证

## 具名容量冲突与修复

在 V219 的批量预留候选与合成启动序列中，39 个继承句柄接管后，增加真实管道两端和两个查询句柄，登记活体为 43；再批量预留 22 个来源副本超过 64，故转交前以 `FORMAL_PROVIDER_FORWARD_RESERVATION` 拒绝，已登记 43 个句柄全部关闭。该结果来自普通账户组件，并非正式 Root 执行。

隔离候选复用既有逐个复制、确认继承属性后关闭旧句柄的工程模式。实现先检查全部来源已登记且不重复、输出数组不与来源重叠；每次登记一个窄权限副本，确认属性后关闭其原句柄。合格发行者须持续保管完整来源原柄，直至整个子树终态；正式发行者资格仍待证。

## 四项组件实际结果

| 分支 | 观察结果 | 登记句柄峰值 | 工作增量 | 收尾关闭 |
| --- | --- | ---: | ---: | ---: |
| good | 43 个起步，22 个来源逐个转交，转交后仍为 43；仍有两个进程返回槽 | 44 | 66 | 43 |
| flags_budget | 第一次复制已发出、属性确认前预算耗尽；保留旧柄及新柄，UNKNOWN | 44 | 1 | 44 |
| close_budget | 新柄及属性已确认，旧柄关闭尚未发出即预算耗尽；旧柄及新柄均保留 | 44 | 2 | 44 |
| alias | 数组别名在复制前拒绝，22 个来源槽保留 | 43 | 0 | 43 |

四个组件各自原进程句柄确认退出 0、两路 EOF，父端 39 个启动副本与 11 个来源守卫关闭返回均已确认。组件采用真实文件元数据及文件节句柄，并使用人工输入构造边界。good 的 66 次转交工作调用为 22 次复制、22 次属性查询和 22 次旧柄关闭；原批量具名成功夹具为 44 次转交工作调用，旧来源句柄的关闭留在后续阶段。两种夹具不能直接相减得出正式全路径调用节省。移动将关闭提前，报告前 trace、失败路径及 R1/R2/R3 均需重新计价。

## 候选构建及准入

Root `root.exe` 为 242,176 字节，SHA-256 `f004e5c75bfc15095658720902ed7077981ed95aebffb39a78c89a8194566b7d`，PE SizeOfImage 1,417,216 字节。缺参数对照以原进程句柄确认退出码 2，stdout 与 stderr 均到 EOF。初始候选缺函数前置声明导致编译失败，初版源码留在 `root_cap_candidate.before_prototype.c`；加入声明后严格构建成功，当前构建记录和编译输出已保留。

Entry `release.exe` 为 247,808 字节，SHA-256 `9311a5ac80d73cbdffa2aac9775cbf8b76adfed5a7cc6e92a1d5850c9364d8ad`。其编译输入仅变更固定 Root 长度和 SHA；Root 固定路径维持 `CODE_PATH\g2_native_outer_entry_v31.exe`，角色谱系头文件与前版字节一致。既有 Entry 准入、分配自检及发行入口拒绝回证保留。两个候选均未发布，Entry 的父子身份资格门及 Root 的 `FORMAL_PROVIDER_S_FORWARDING_PENDING` 停止门仍在。

Root 较 V219 增长 1,024 字节；仅在旧账恰有一次完整 Root 来源读取且其余假设不变时，原有 31,357 字节条件余额变为 30,333 字节。这不是完整来源或执行预算结论。新候选缺少真实 `root_start_S`、真实 S、正式 Job 与发行链回证；真实 DuplicateHandle／CloseHandle 异常、未知返回、发行者长期保管及全路径配额仍待证。完整 R1–R8、2 MiB 与 32 MiB 保持未证明，实际超额状态 UNKNOWN。

调度 active，G2 未完成。正式 Native 启动 0 次，剩余 1 次。

- [原批量冲突](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ROOT_PRES_S_CAPACITY_COMPONENT_V1/terminal.json)
- [四个逐个转交组件](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ROOT_PRES_S_MOVE_COMPONENT_V1/terminal.json)
- [Root 缺参数回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ROOT_PROVIDER_MOVE_GUARD_CANDIDATE_V1/missing_args.terminal.json)
- [Entry 自检回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ENTRY_PROVIDER_MOVE_ROOT_REBIND_CANDIDATE_V1/verify.terminal.json)
