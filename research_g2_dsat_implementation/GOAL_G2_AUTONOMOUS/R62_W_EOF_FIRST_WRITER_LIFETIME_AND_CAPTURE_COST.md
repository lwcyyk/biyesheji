# W 的 EOF 先到分支与两条写端生命周期

冻结 R62 对 W 的 stdout EOF 与 stderr EOF 采取不同动作。直接保全 W stderr 时，旧 stderr 管道的空写端一旦提前关闭，就可能改写 L 的第一道拒绝和上行故障帧。把该写端留到 L 退出也会妨碍 L 在退出前收完读线程。另有一条冻结代码本身的依赖。若 H 尚在等 L stderr，且其到 L 的控制写柄仍开，L 的 `up` 读者可能在 L 报错前一直未完成。本轮在原函数内存投影中区分了两种待收尾端点，并重算三条具名保全路线。 [上一轮六路观察边界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_SIX_OUTPUT_STREAMS_COMPATIBILITY.md)

## 1. 具名轨迹的事件顺序

采用旧故障图。L 已发第九条 `l_boot_w`，W 未发 `WORKER_READY`，L 首先消费 W stdout 的 `down` EOF，H 随后首先消费 L stderr 段并发一个错误帧，P 在看到该帧后停止 R。此处 EOF 先到指**实际消费者的先后**，不能单凭它判断 W 的 stderr 系统调用在物理上何时开始或返回。已观察的普通组件证明两流可分开到达。冻结 W 的全真实调度仍未执行。若要按 **2,532 字节** 给 W 原文费用，须证明具名原文实际全部由 W 发出并被选定物理端点接受，然后才可列为最终原文明细。W 若先被 I 或 R 终止，只保全实际已发生的输出和未决调用，不为满足样本字节数延迟原 Stop。 [旧具名支路和首次输出范围](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_W_SOURCE_EOF_FIRST_CAPTURE_AND_BUDGET.md)

冻结 `spawn` 将创建的 `werr` 同时传作真实标准错误句柄和 argv 中的绑定值。创建后，L 关闭自己的 `werr`，保有 `rerr`，由 `down.err` 读取。若只把 W 继承的 `werr` 换成独立文件，L 的旧管道在无其它写者时可以在 W 尚未恢复前就开始报告 EOF。普通文件变空也不能充当同管道的 EOF。用同一空负载比较两个原分支的投影结果：

| 实际首先传给分派器的事件 | 原 R62 本地错误 | 原上行发送 |
|---|---|---|
| W stdout，`down` 的 EOF | `DESCENDANT_CHANNEL_CLOSED` | 未从这个分支发错误帧。 |
| W stderr，`down.err` 的 EOF | `DESCENDANT_STDERR_OR_EXIT` | 发 `DESCENDANT_CHANNEL_FAILURE`，`original_wire_hex` 为空且 `observation` 为 `{"EOF":true}`。 |

两条均实际复用相同的原 AST 分支，使用内存发送替身捕获参数。它们不构成实际目标 Job 或真实管道故障复现。差异表明任何早关旧 stderr 写端的接线，都要像保留真实原文那样保留原 `down` 先到的事件条件。 [werr 的创建、交付和父侧关闭](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:803) · [L 的真实分派](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:941) · [普通文件暂空的实测](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_OWNED_STDERR_FILE_ZERO_WITH_LIVE_WRITER.json)

## 2. 两条待完成读取的独立证据

### 为旧 stderr 保留的写端

若标准直接文件路线保留 L 的旧 `down.err`，并由外层持有其一个空写柄以防止提前 EOF，旧读者在此柄上仍按实际管道读取。设 A 是 L 已消费 W stdout EOF 的可归因事实，B 是 L 核该 stderr 读者是否收尾的实际点。若由空写柄本身保证「stdout 先判定且 stderr 清理正常」，可要求 A 之后释放，并证实该读者在 B 前结束。等 L 退出才释放无法满足这一条件。在原 `child_role` 中，`finally` 先调用 `cleanup`，读线程 join 在该函数返回前发生，L 之后才退出。若空写柄留到 L 退出，且该读取已实际挂起、没有获准的独立取消，就得到「读者要 EOF 才能正常结束，EOF 要等 L 已退出」的依赖。有限 join 返回后的未完成状态是可区分的失败出口。 [真实读线程等待](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:796) · [子角色的 finally](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:955)

### H 到 L 的 `up` 写端

原 `current_stdio` 说明 L 的继承 stdin 由 CRT 持有，不在 Native 自有关闭表中。但是 `Bus.join_after_stop` 仍核 `up` 读线程。若在具名分支中，L 的 `up` 已挂起等下一头部，H 仍保留 L stdin 的写柄并等待 L 的 stderr，L 不会仅因 W 或 I 终止就解除这笔 `up` 读。若 H 只在吃到 L 终端错误后才走自己的清理，它不能在 L 此次 join 之前以该路径释放 L stdin 写柄。而 L 的默认终端异常来自 `child_role` 的 `finally cleanup` 返回以后的 `main`。这里形成原协议内部的因果环，等待超期、独立准入失败或获准取消可以使程序采取失败出口。这个结论的前提包括该读确实在途、没有独立可证的其它输入或写端终结。它不把所有实际 W 故障都认成这一分支。 [原 CRT 句柄归属规则](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:864) · [H 转发失败及清理](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:951) · [L 的最后异常产物](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1323)

### 原清理函数的四组独立投影

从冻结 R62 提取 `cleanup`、`Bus.join_after_stop`、Native 关闭及观察等原函数。四组都给定同一个合成 W 已退出和 I 零成员回证，而将 `up`、`down.err` 读者按是否仍挂起分别送入。无实际 Win32、项目导入或文件写入。诊断中的两个 `LIVE_READER_HANDLE_QUARANTINED` 是同一 stderr 柄在两个关闭循环中均被先验守卫拒绝，没有产生两次真实 CloseHandle。 [原 CloseHandle 门](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:597) · [原两个关闭循环及最终状态](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:988)

| L 的挂起读者 | I 空 | `CLEANUP_CONFIRMED` | 原函数剩余状态 |
|---|---|---|---|
| 无 | true | true | 自有柄及 pending 均清空。 |
| 仅 `down.err` | true | false | 该自有 pipe 柄未关闭，pending 1，含读者未回收及隔离异常。 |
| 仅 `up` | true | false | Native 自有柄均关，CRT 负责的 `up` 仍有 pending 1。报 `PIPE_READ_REAP_UNKNOWN`。 |
| 两者均挂起 | true | false | stderr 自有柄未关，pending 2，同样不能证 L 清理。 |

原模型向三个 reader 各发出 1 秒的替身 join 请求。实际 Windows 等待及剩余时限仍各自核验。L 的 `child_role` 不保存 `cleanup` 返回对象用于成功判定。后续 `main` 中的 `native_pending` 或 raw 仍可支持各自的结论。外侧验证不能从 L 按预期抛错、W 退出或 I 空之一推断 L 所有读者已退。 [原失败前缀保留字段](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1323) · [已有普通保持写端导致 EOF 缺失的证据](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G2_PARSER_AND_TERMINAL_BOUNDARY.json)

### 取消的完成结果须另行记录

旧普通管道实测中，取消请求成功后，实际 ReadFile 返回 995，读线程随后回收，写端此时仍开。关闭最后写端才另见 109。本轮把 109 和 995 分别送进冻结 `Native.bytes_read` 与 `Bus.reader` 的内存投影。两者均对同一下一帧头请求 4 字节。109 产生队列 EOF，emergency 为零。995 产生一个带 `errno=995` 的 emergency，队列无 EOF。因此即使后来获准的外层取消得到真实完成回证，按现冻结口径依然是一条读失败证据；`cleanup` 的全确认条件要求 emergency 为空。验收应保留实际取消、线程回收、最后写端和 EOF 各自的结果，并确认取消指向确切线程及本案允许的在途操作。若额外授权只针对一笔具体读，还要排除请求完成后线程已经进入另一笔 I/O 的竞态。 [原普通取消对照](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G2_SYNCHRONOUS_PIPE_CANCEL_BOUNDARY.json) · [原 109 与其它错误分支](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:658) · [原读者失败入口](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:767)

## 3. W 原文从出生起保全的三条费用边

使用同一成功保管前缀与 EOF 先到的既有条件账，取 W 实际已接受正文 `W=2,532`，旧 R6 已计原 W 管道写一次，旧 R7 尚无独立 W 原件。继续保留旧具名 L 终端占位及其它项目，不因改变传输猜测后段还能抵扣。以下新增费用均针对实际完整原文的该样本；部分写、短读、时钟、对象交易和所有权另核。 [旧 EOF 首到 R6/R7 原账](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_W_SOURCE_EOF_FIRST_R6_R7_LEDGER.json) · [标准直接文件已证组件](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_W_STDERR_OBJECT_FINALIZATION_AND_CAPACITY.md)

| 预置路线 | R6 旧其它项不动的具名基础 | R7 基础 | 针对 W 原文的额外显式读取 | 对 L 的已核责任 |
|---|---:|---:|---:|---|
| W 直接写单份物理原件，不送到 L | 987,816 | 997,878 | 一次完整加哨兵复核 2,533 | 可保护确已写出的 W 原文。若用空写柄，只能有条件地保持第一道 stdout EOF 拒绝。L 原 raw 和它的终端诊断不能因此匹配原具名样本。 |
| W 直接写单份原件，S 读取并向 L 原式 stderr 传输 | 990,348 | 997,878 | 若传输的实时取回与物理封存后完整验证各付一次，至少 5,065 | 保留 P 原有 stdout 控制和 L 的 stdout EOF 时序。实际 W 原件到 L 的 stderr 切分、作用域与观察点要绑定，读端终结须另验。 |
| W 发到 S 独占管道，S 向 L 原式传输并再持久存一份 | 992,880 | 997,878 | S 接收至少 2,532，独立加哨兵复核 2,533，合计至少 5,065 | 需显式验 S 是 W 原始输出的唯一接收者，L 仍按已核选择顺序和原分块处理另一条等价实体，额外传输费用已计。 |

这些基础数字不构成完整 B–H 或 120 秒证书。对于要求同一 L 终端错误形状的分支，原 `raw_stderr_hex` 与 `explicit_IO_prefix` 是否已全部取得 W 的正量返回，必须依真实供给及 L 的读取记录确定。在旧已观察的 49,028 字节 L 终端样本中，W 原文两处均存在。用空写柄模拟「从未向 L 提供正量」不能保留该证据。若选择定向文件后仍有真实转发、回读结果要由外层归档，须以经过物理对象绑定的读取、写入、关闭和实际证据作为唯一费用事实。不能由传输未开始推定 W 未生产，也不能由 W 退出推定写端结清。 [旧 W 真实载荷和 L 的两处副本](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_W_SOURCE_EOF_FIRST_CAPTURE_AND_BUDGET.md) · [前轮等原文分块反例](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_SIX_OUTPUT_STREAMS_COMPATIBILITY.md)

## 4. 裁决与下一项

`W_EOF_FIRST_COMPATIBILITY_REQUIRES_ACTUAL_WRITER_RELEASE_AND_UP_DRAIN_EVIDENCE`。已定位使用旧 stderr 空写柄直到 L 退出的具体不可完成条件，并在无 stderr 待决读的原函数分支独立复核 `up` 条件。下一项核定 H/L 两级当前写端与在途读的实际持有者，并把真实停止、已获授权的外层处置以及 995 失败证据各自纳入全量 R1–R8，保留冻结协议的拒绝结果。当前无工程改动、正式原件、Job 或回归运行。角色审签 V1 仍无真实答复。 [原同步取消实测](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G2_SYNCHRONOUS_PIPE_CANCEL_BOUNDARY.json) · [当前角色审签](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FORMAL_ROLE_BINDING_REQUEST_V1.md)
