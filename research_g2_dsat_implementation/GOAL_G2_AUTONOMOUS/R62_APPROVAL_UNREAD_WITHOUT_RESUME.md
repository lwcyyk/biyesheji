# R62 从已证未恢复判定 Approval 未读

冻结 R62 先挂起创建三个子角色。**在角色只能经冻结路径恢复且实际发起链已核的条件下，证明它始终未获恢复，可以判定该角色没有读取 Approval，即使其物理出生仍未知。** 单看缺出生报告、`P_resume_permit_issued` 未置位、`child.resumed` 未置位或发送报错都不够。现有完整 P 所有权账本可以为部分前缀提供覆盖实际调用的依据，前提是它的全量、已闭合状态和物理来源获得独立认证。 [冻结创建及恢复](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:803) · [既有出生前缀与单条结果域](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_APPROVAL_ADMISSION_PREFIX_AND_READ_RECEIPT.md)

## 三条实际恢复路径

- **H_s。** P 在挂起创建和验证 H_s 后直接调用 `resume`。它先执行原生 `ResumeThread`，之后才判断返回的挂起计数、写本地 `resumed`，并向 H_s 发 `BOOTSTRAP`。没有 `BOOTSTRAP` 本身无法证明 H_s 未开始运行。冻结 H_s 在收取业务引导之前就先执行 `admit`。 [直接恢复顺序](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:852) · [真实角色入口](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1276)
- **L_s。** H_s 真实挂起创建 L_s。P 在验证来自 H_s 的出生帧、进程对象及 R/O 归属后，经 H_s 的已核通道发送 `RESUME(L_s)`。H_s 需验证真实上游身份和确切对象匹配后才执行原生恢复。 [P 的 L 许可](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1172) · [匹配实际下游的恢复检查](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:920)
- **W_s。** L_s 真实挂起创建 W_s 并尝试加入 I。P 收到并验证从 L_s 经 H_s 转发的出生帧，导入实际 W_s，核验 R/O/I 并按原位置关闭查询副本后才发送 `RESUME(W_s)`。H_s 识别不是自己的直接子角色许可后按冻结分支转交，L_s 需同样验证上游、角色和对象才能恢复 W_s。缺 W_s 的出生帧仍可能对应未上报的挂起子进程，R3 的实际创建及终结责任不消失。 [P 的 W 许可](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1185) · [挂起出生和失报边界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_W_BIRTH_AND_JOB_ATTACHMENT_BOUNDARY.md)

## 能形成「未读」判定的证据

证据须绑定实际一次尝试、固定进程链和已验程序。所有可能创建对应角色的调用都使用 `CREATE_SUSPENDED`，已排除外部恢复路径、其它写端和重复授权。须证实能继续恢复的授权动作已终结或被封闭。只读到中途账本快照时，应保留未来动作风险。

| 角色 | 完整已付账本中的可检验条件 | 在上述作用域内能推出的事实 |
|---|---|---|
| H_s | 已完整、静止的 `Native_P` 和 `pending` 均无对应的 `ResumeThread` 调用；P 只有这一条直接恢复边 | 无论 H_s 曾否挂起创建，H_s 没有执行 `admit`，H_s 的 Approval 未读。经同一固定树的后续 L_s、W_s 也未出生。 |
| L_s | 已完成并认证的 `explicit_IO_P` 覆盖 P 向真实 H_s 控制端点的全部写请求；其中没有发出或可能发出 `RESUME(L_s)` 的请求 | L_s 可能已挂起出生，仍不会运行至 Approval 读取。同一固定树的 W_s 未出生。 |
| W_s | 同等完整的 `explicit_IO_P` 中没有向实际 H_s 发出或可能发出 `RESUME(W_s)` 的请求 | W_s 的 Approval 可判 `UNREAD`。W_s 是否已挂起出生和是否已终结继续按独立进程证据判断。 |

`Native.call` 在实际 API 之前登记 pending，返回后把结果放入 log 再移除 pending。冻结 `bytes_write` 在实际写入前登记整个拟写帧的 `original_payload_hex`，然后调用原生写。外层可在同一来源、控制管道所有权及完整性均已证时核这些记录。验证须按原帧头、规范对象、角色和端点来确定范围。记录不完整、目的端点不明、某条相关写入只得到未知返回或记录证明可能已有完整帧时，不能使用该否定证明。已写前缀及遥测覆盖也须核，不能因同案没有已确认许可就假定所有传输都不存在。 [调用及 pending 登记](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:557) · [完整拟发帧及计数](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:674) · [P 末态账本落点](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1243)

## 两种标志缺失的最小对照

只提取冻结 `Native.call`、`good`、`bytes_write`、`resume` 等原函数。原生动作、见证写入与内存计量均由替身承担，未调用目标或真实的恢复 API。

| 内存对照 | 原生替身见到的动作 | 后置布尔状态 |
|---|---|---|
| 计量器在帧账本登记前拒绝 | 发送零次，接收端零帧，写调用分项空 | P 的许可标志仍为假 |
| 替身完整接收一份 73 字节的合成恢复帧；随后故障发生于 Native 见证 | 接收一帧，写前登记保留拟发原文，返回量记录 73 | P 的许可标志仍为假 |
| H_s 的模拟原生恢复返回 1，Native 见证随后失败 | 已调用恢复一次，Native log 有返回 1 | `child.resumed` 仍为假，后续引导未发送 |

这证明两类标志都晚于可能产生外部作用的动作。真实已发不明、取消或发送失败后，继续核接收侧及实际被恢复的进程。过去自有管道实验已核真实取消返回 995 和零计数时，独立接收端仍可能有 4,096 字节前缀。该实证给出前缀保全约束，本轮没有把它记成正式恢复帧已到达。 [原许可标志时点](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1183) · [已实测取消作用边界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_W_INDEPENDENT_ENDPOINT_BIRTH_AND_ACK_CUTOFF.md)

## 对逐案证据和资源的影响

只有完成上述否定证明的实际角色，才可登记该角色 **0 次 Approval 正文请求**。如同案按 `a+1` 保留一次实际角色读，在完整 CC01 宽度 `a≤124921` 下，这可以从该已证前缀的具名读取模型中最多排除 **124,922 字节**请求。未观测发行和已发未知继续按同案故障范围留额。此处不减记可能已出生的进程、其它角色、保护方、已接受的实际管道字节或终止操作，也不据此缩减事前批准的最大资源。 [单次正文请求范围](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_APPROVAL_SAME_FILE_EXPLICIT_OFFSET.md)

已付的 `OWNERSHIP_LEDGER.json` 若确实完整持久并受到独立认证，可以同时承载上述有限的否定证明，无须为同一拟发帧再写一份持久副本。若故障先于账本落盘或失去完整控制链，仍须由获准的外层持有可核的阶段事实、原进程或端点，否则保留 `UNKNOWN`。原预 Writer 早拒绝两案在读取门之前的结论来自原拒绝谓词，不依赖任何假定新增的 Native 账本。 [早拒绝原阶段](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FORMAL_INPUT_AND_STAGE_BOUNDARY.md)

`R62_UNREAD_FROM_PROVEN_NO_RESUME_WITH_LEDGER_COMPLETENESS`。下一项沿此边界审查正式监督者是否能够在 P 提前终止后仍持有完整调用及端点的证据，独立核未恢复、恢复未知与真实读回三类结果。本轮仅核读冻结代码并用内存替身复核。工程源码、正式输入、权限与所有正式执行保持原记录。 [当前集中审批](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/HUMAN_APPROVAL_BUNDLE_CURRENT_V1.json)
