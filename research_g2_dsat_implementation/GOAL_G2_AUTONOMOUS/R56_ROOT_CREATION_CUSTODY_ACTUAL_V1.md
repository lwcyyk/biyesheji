# R56 ROOT 创建 H 的返回槽与所有权状态

原 ROOT 路径在 `CreateProcessW` 成功返回后登记进程和线程句柄；若登记期间抛异常，H 侧 `Native.ownership_unknown` 没有在 ROOT 路径设置。若调用返回尚未被 ROOT 记录即中断，`state.created` 也可能缺失。旧收尾又在未确认恢复时清除远端预留，可能把未完成的句柄交付误记为零。

隔离候选把创建阶段明确记录为 `NOT_ISSUED`、`DISPATCHING`、`RETURNED_FALSE`、`RETURNED_SUCCESS` 和 `OWNED`。联合两槽门拒绝发生在调用入口前；进入调用入口后，异常或失败返回使 `ownership_unknown=true`，并保留四个未登记远端槽。成功返回后仅把返回槽视作原句柄，逐项登记；任一登记异常继续保持 UNKNOWN。ROOT 回执增加待确认 Native 调用名及所有权状态，原 R57 与来源／资源门仍在。

## 对照

六种原源码 AST 与候选的内存替身分别覆盖额度前拒绝、模拟成功后返回丢失、失败返回、第一／第二柄登记异常及两柄登记成功。旧路径在具名失败模型中未设所有权 UNKNOWN 且将远端预留归零；候选在四种已进入或可能进入调用的失败模型中保留 UNKNOWN 和 4 个远端槽。额度门拒绝时，候选标记 `NOT_ISSUED` 并可清除预留。替身不构成真实 Win32 故障证据。

另一次独立组件对固定 Python 发出一次实际 `CreateProcessW`，请求 `CREATE_SUSPENDED`，实际返回成功；随后在第一个句柄登记处注入 Python 异常。候选记录 `RETURNED_SUCCESS` 和所有权 UNKNOWN。组件从返回的原进程及线程柄核 PID/TID，对未调用 ResumeThread 的合成子进程发出一次终止，确认原进程退出码 1380139844，再确认两柄关闭返回。该对照没有创建正式 ROOT/H 或 Job，也没有声称 Windows 自发产生登记异常。

## 构建与限制

候选为 **52,257 字节**，SHA-256 `9ff24baea2ef04f4a46fb395f790b4089492f6de944196ef43419855ab547983`；较 V237 源码增加 1,470 字节。原源码未变，除新增 helper 和 `main` 以外的顶层 AST 保持一致。调用由原 `native.good` 改为一次 `native.call` 加同等成功判断，具名路径不增加显式 `CreateProcessW` 次数。

对非空 `state`，新增阶段和最大 32 位 Win32 错误字段的具名紧凑 JSON 增量为 67 字节；空待确认 API 与所有权字段的具名回执增量为 56 字节，单条新增 UNKNOWN 事件追加到非空列表为 93 字节。实际 pending 表、其他失败输出、日志、锁与内存费用均需另计。这不是完整容量上界。

已发出调用但返回槽未知的真实 OS 故障、未知句柄的持续保管和独立外层终态仍未证明。候选对未知状态只登记和拒绝成功，不能据此宣称未知原柄已保全或完成关闭；Job、管道及 SDK 的其他失败槽继续单列。候选未发布，正式 R56、原 28／54 和正式 Native 未启动；正式 Native 已记录 0 次、剩余 1 次。V228 与 V234 的历史 UNKNOWN 保留，均未重跑。

- [ROOT 候选](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_ROOT_CREATION_CUSTODY_CANDIDATE_V1/root_provider.py)
- [六种实际 AST 内存对照](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_ROOT_CREATION_CUSTODY_CANDIDATE_V1/projection.terminal.json)
- [真实创建、注入登记异常和终态](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_ROOT_CREATION_CUSTODY_CANDIDATE_V1/real_child.outer.terminal.json)
