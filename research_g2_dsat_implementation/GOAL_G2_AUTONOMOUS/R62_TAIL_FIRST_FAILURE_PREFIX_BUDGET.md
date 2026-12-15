# R62 最终文件的首个失败、可保留前缀与外层费用

**冻结控制器的七阶段输出存在可精确计费的物理前缀。** 第一个写入故障会中止后续正文，已开流仍需关闭。末尾失败所产生的原管道诊断可与之前已经确认的文件共存。36 个普通基线及单故障投影、7 个 cap 拒绝与 2 个组合故障投影均复用了冻结源码。以下只据具名内存场景证明顺序和请求语义。 [原收尾](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1231) · [前一轮 Witness 预留与交错](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_WITNESS_RESERVE_INTERLEAVING.md)

## 固定切点与操作顺序

切点在 P 已完成前段观察与 `cleanup`、并成功写出 `SOURCE_AND_PLATFORM_LOCK.json` 之后。此后写 `P_STOP_AND_EXIT`，关原 Witness，再顺序写下表中其余六份。一个写阶段正常时只发一次正文请求，并执行 flush、fsync、close。末级 `PROBE_RECEIPT.json` 先序列化当时已有 `writer.records`，再开始自身写入。因此它即使可读且宣告原有本地观察通过，也只包含此前的协议状态。其自己的持久化、关闭和 P 的退出继续由独立外层负责。 [原每个文件的写与 close](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:427) · [原 `PROBE_RECEIPT` 构造](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1252)

从冻结摘要 `bdfcd8a6ff0a66536aa6640aa588ed638e3174939c2c91ed5667ce65da2d3d73` 的源码提取完整 `Evidence`、`main`、`canonical` 和 `controller` 中从 `local_ok` 开始的原尾部。父日志、进程、管道和文件都是具名内存替身，原输入与退出标志稳定。纯合成输出为 stdout 64 字节和 stderr 7 字节，另有一条 64 字节 stdout 的原 IO Hex 记录。正常对照结束后共写 4,570 字节。对每一列名分别把第一故障置于写前异常、接收 1 字节的短写、flush、fsync、close，35 组均执行原 `main` 的异常接管。另对同一行恢复正常输入，将该文件 cap 精确降为该行实际请求减 1，核对 7 个本地写前拒绝。未导入实际驱动入口，真实 OS 文件、Job 和目标运行均为零。 [原 Witness 单条写](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:447) · [原 `main` 的外层错误保留](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1308)

| 首个故障的阶段 | 正常请求字节 | 本阶段 cap 拒绝时已收费 | 通过配额后故障时已收费 | 完整正文已写但后续失败时保有的尾部正文 |
|---|---:|---:|---:|---:|
| Witness 的 STOP 或文件关闭 | 714 | 0 | 714 | 714 |
| `stdout.raw` | 64 | 714 | 778 | 778 |
| `stderr.raw` | 7 | 778 | 785 | 785 |
| `PROCESS_AND_JOB_IDENTITIES.json` | 750 | 785 | 1,535 | 1,535 |
| `OWNERSHIP_LEDGER.json` | 926 | 1,535 | 2,461 | 2,461 |
| `EXIT_AND_CLEANUP.json` | 795 | 2,461 | 3,256 | 3,256 |
| `PROBE_RECEIPT.json` | 1,314 | 3,256 | 4,570 | 4,570 |

表内只计这七段增量。前段原 Writer、票据、管道和根资料另计。通过 cap 后但未接受正文即失败时，实际可见正文为前一阶段累计量，已收费仍为当前阶段累计量。短写的本对照只使实际可见正文加 1，整段请求费用照计。flush、fsync 或 close 出错的当前文件可能已有完整可见正文，协议状态仍保留 `UNKNOWN`。普通文件失败后各自的 `Evidence.records` 都保持 `UNKNOWN`。Witness 若在该事件写入、flush 或 fsync 失败，当前事件的完整请求留作 `prefix.unknown`。若 Witness 的 close 本身失败，已确认的事件正文不会被撤销，关闭状态仍未获得确认。相应后继正文一律为 0。每组在这七个内存流上各恰好尝试关闭一次。 [原写入费用、返回及 `UNKNOWN`](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:427) · [原 Witness 确认与未知记录](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:455)

## 可以共存的错误，以及禁止错误合计的边界

已确认的前段锁存在时，所有 42 个单故障对照都进入原 `AVAILABLE_ROLE_CHANNEL_PREFIX` 分支。其 raw stdout/stderr Hex 和 `explicit_IO_prefix` 与该次固定前缀相同。`OWNERSHIP_LEDGER.json` 已确认后，若 `EXIT_AND_CLEANUP.json` 或 `PROBE_RECEIPT.json` 出错，先前文件里已经保存的同一 IO 对象或原始正文仍存在，外部终端可再表示一次。`main` 抛出总异常之前，`local_ok` 的值只记录本地 OS 判据。普通终端是否完整呈现所有对象和回尾，在实际 stderr、外侧捕获、持久化和可恢复性中分别计。 [原终端分支](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1323) · [已有晚 Receipt 的具名外层样本](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_SINGLE_COPY_R6_R7_BUDGET.json)

两项组合对照也从原源码得到。首先使 STOP `fsync` 抛错，再让上述七个未尝试关闭的流都在 `main.finally` 抛错。虽然目前可见的尾部正文只有 **714 字节**，异常组实际有 **9** 个直接成员，即主同步错误、角色通道前缀以及七个关闭错误。其次让 `OWNERSHIP_LEDGER` 写入和它自己的 finally 关闭都抛错，并令另外两个未关闭的末尾文件也拒绝关闭。异常组有 **4** 个直接成员。第一成员是关闭错误，原写入错误在同一成员的 `__context__` 内。只数直接成员或只记最后 OSError 会少计失败事实。两项对照仅说明冻结 Python 的组合顺序，没有启动实际控制器 P。 [原 Writer 的 finally](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:438) · [原全部未尝试流的关闭顺序](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1330)

在上述前置锁和无并发写入的新尾部切点，最高 **9 个**直接成员来自 `2 + 未标记已尝试关闭的流数`。仍要单独处理每个成员的参数、异常链和渲染。此数不限制原 `cleanup` 中已有的多条错误，也不构成 native、CRT 或操作系统的通用故障上界。`P_STOP_AND_EXIT` 本身写失败会阻止一切后续 Receipt 正文，不能把这一条的完整 STOP 写失败与另一条已写 STOP 之后的 Receipt 写失败同时收费。原 P 工作错误作为已完成 STOP 的 payload 字段时，仍能与后续 Receipt 失败共存。故障类别按发生位置和实际保留状态区分。 [原 `failure` 进入 STOP 与末状态](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1235)

## 同次资源的正确合账

把切点之前的统一费用记为 `C0`，在七阶段的具名分支中令 `b_i` 为该次状态使第 `i` 个阶段原源码实际要提交的完整字节。若首个失败在第 `j` 阶段，并令 `u_j` 表示实际完整请求费用是否已经预扣，`r_j` 表示实际保有的当前阶段正文量，则 P 的 R6 阶段分量及合法留存分别按

`R6_P(j)=Σ_(i<j) b_i+u_j·b_j`，`R7_P(j)=Σ_(i<j) b_i+r_j`。

当前阶段在写前 cap 拒绝时 `u_j=0`，短写和后续失败时 `u_j=1`。`r_j` 保留实际返回／读取状态或合法保守区间。正常用完整顺序计账。完整证明应在同一条真实分支上另加当次外部原文、异常链和观察者的追加费用，然后在全部适用分支取最大。形式为 `C0+max_j,op (R6_P(j)+E6_j,op)`，R7 按同一个 `j,op`、实际共存时点及外部 `E7` 取最大。两式只分解阶段，没有一份未证的全域 `E6/E7` 常数可以代替真实输入和故障域。 [R59 的累计与存量定义](D:/毕业设计/research_g2_dsat_implementation/2026-11-17_r59/R59_EIGHT_RESOURCE_COST_AND_APPROVAL.json)

此切点在固定七个已开流、无额外写产物及每流一次关闭的成功／受控故障模型下，共 **7** 次关闭尝试。第 `j` 个阶段之前已收的正常阶段每个至多 3 次写／flush／fsync，故 `j` 从 0 开始时，这个具名尾部每条的明示 I/O 次数至多 `3j + q + 7`，`q` 是当前阶段已经进入的写／flush／fsync 尝试数。完整正常尾部上界 28。STOP 的 fsync 故障并七关闭拒绝时，原对照有 10 次明示操作尝试，三次进入 STOP 的文件操作及七次关闭。实际时钟、隐式调用、完整 C 终端和 ROOT 的费用仍分别核定。 [旧完整正常后缀的 28 次预算](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_STOP_DISPATCH_WITNESS_AND_RESERVE.md:38)

`R62_TAIL_FIRST_FAILURE_PREFIX_AND_CLOSE_CHAIN_VERIFIED_STATICALLY`。下一项对同次外层 G/H 终端的 `E6/E7` 按实际首次失败与延迟关闭链核上界，再合入全局 2 MiB，不将互斥输出或重复错误省略。正式目标、CC02 恢复及动态回归均未进入。本轮没有修改工程程序或引入候选机制。 [当前 B–H 状态](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/FINAL_ACCEPTANCE.md:19)
