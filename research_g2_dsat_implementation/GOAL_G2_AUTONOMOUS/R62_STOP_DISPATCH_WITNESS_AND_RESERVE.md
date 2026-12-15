# R62 停止请求的下发、原生回值与失败见证

本轮定位了两个 Native 验收边界。`TERMINATION_REQUESTED=True` 可以早于实际原生调用，而且只剩 Native 额度时仍可能因时钟门拒绝下发。若终止 API 已返回，见证短写又可让两种不同原生回值留下相同的冻结驱动失败前缀。内存投影核对了原函数，Windows Job 和目标驱动均未执行。 [冻结停止入口](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:685) · [已有严格终结边界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_R8_TERMINAL_WITNESS.md)

## 1. 源码及隔离验证

基线冻结 R62 SHA-256 `bdfcd8a6ff0a66536aa6640aa588ed638e3174939c2c91ed5667ce65da2d3d73`。只提取其 `Native.request_stop`、`Native.call`、`Native.good`、`Evidence.event`、`Meter`、`io` 和相应内存编码及异常函数。在同一访问域中用固定时钟、内存流和普通可控返回值代替操作系统。目标模块未导入，投影的后端只产生内存结果。表中的调用次数是替身实际进入次数。 [返回登记先于证据落盘的顺序](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:560) · [见证完整性门](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:447)

| 具名内存分支 | 底层替身调用与返回 | 停止记录 `REQUESTED / API_RETURNED` | 见证存量与状态 |
|---|---|---|---|
| 下发前时钟额度已满 | 0 次，未下发 | true / false | 0 字节，已能确认从未调用替身。 |
| 底层返回 FALSE，记录完整写入 | 1 次，0 | true / false | 306 字节、已确认，本地结构化见证能区分底层结果。 |
| 底层返回 TRUE，记录完整写入 | 1 次，1 | true / true | 306 字节、已确认。 |
| 底层返回 FALSE，见证短写 | 1 次，0 | true / false | 相同 1 字节，`unknown=306`。 |
| 底层返回 TRUE，见证短写 | 1 次，1 | true / false | 相同 1 字节，`unknown=306`。 |

每组都对同一引用二次调用原 `request_stop`，返回同一记录，未出现额外底层替身动作或计数变化。后两行停止记录规范序列化的 SHA-256 同为 `2e879cc138d0d4d4b9a6a88da114a10932be92d25e89f0cfaf527f3b55724fb7`，见证可得字节同为 `021fb596db81e6d02bf3d2586ee3981fe519f275c0ac9ca76bbcf2ebb4097d96`，但内存 `Native.log` 的实际返回位不同。两行都实际经同一原函数拒绝随后尝试写入的 `P_STOP_AND_EXIT`，原因 `WITNESS_CAPACITY_OR_PREFIX_UNKNOWN`。这里只比较源码门及其已选返回值，不主张实际 Windows Job 在两个条件下已经发生同一故障。 [原停止登记的单次语义](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:685)

## 2. 中断后的证据与失败成本

冻结 `Native.call` 会在调用见证前记录底层返回并从 `pending` 移除该项。故短写样本内部 `pending` 都为空。`controller` 在最终阶段先写 `P_STOP_AND_EXIT`，后写 `OWNERSHIP_LEDGER.json` 与最终收据。如果 `unknown` 仍为正，最终阶段在第一个事件处停止。`main` 的角色诊断提供 raw 流、reader emergency、`native_pending` 和 `explicit_IO_prefix`，字段中没有已从 pending 移出的 `Native.log` 或 `stop_requests`。`Evidence.event` 走 Python 文件 I/O，失败的记录正文也未进入 Native 管道 I/O 账。因此上述两个底层回值之间的区别无法从这两个局部停止记录、相同写入前缀及该诊断接口恢复。额外的、受权的外层观察可能提供不同证据，需要单独核对。 [原返回和 pending 清理](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:582) · [结构化产物顺序](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1235) · [末级回退的实际字段](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1323)

完整产物仍可写出的另一条具名失败分支，需要保留重复表示。若一次停止错误 `stop.error` 已交回，`cleanup` 将其追加到 `exit.errors`，随后为缺确认再追加 `TERMINATION_ACK_UNKNOWN_NO_RETRY` 的诊断。前一直接诊断 E 在 `P_STOP_AND_EXIT`、`EXIT_AND_CLEANUP.json` 与 `OWNERSHIP_LEDGER.termination_requests` 各保留一次。后一确认诊断 U 在前两者各保留一次。在无并发修改、三产物完整且按同一 canonical 表示的前提下，这些对象值的正文最低占 `3·(len(canonical(E))−1)+2·(len(canonical(U))−1)`，去掉嵌入对象各自末尾的 LF。此分项再加封装、Native 返回相关记录和其他故障。短写导致产物不再完成时，只能按实际失败前缀和已经占用的写入计费，不能用三份完整电子证据的假设估算已成功留存量。 [错误加入清理账](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1000) · [三份产物中的实际重复路径](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1235)

## 3. R1、R2、R6、R7 与 R8 的联合预留

冻结普通调用要求 `native_used + 96 < native_limit` 才能下发，普通调用占 1 后仍留至少 96 个 Native 序号。该条件只检查 Native 计数。一次 P 停止调用如要到达原 `API_RETURNED=True`，最低需要下列同时成立：

- **5 次 `clock`。** Native 下发准入一次、记录返回一次，以及见证的 `write`、`flush`、`fsync` 各一次。上述五次时钟计数在完整内存样本已实际观察到。
- **1 个 `native` 和 3 个 `io`。** 三项显式文件动作还分别受 `INPUT` 总计数限制。下发前时间窗和这些文件操作的清理窗需各自通过。
- **本条的实际编码字节数。** `payload` 先计整条请求。即使仅写入首字节，样本仍支付 306 字节，且待决前缀保持 306，随后最终见证拒绝。306 是本内存上下文的实例宽度，正式记录用实际上下文、位宽和并发位置另计。
- **没有未确认的 Witness 前缀及实际可用的截止时间。** 当实物尚未终结，不能由一个本地授信计数直接推出 Win32 已经返回、已观察退出或已持久化。

因此那 96 个原生序号不能充当可用停止保证。若证书另行覆盖最多 96 个**均返回、每个均写确认见证**的 P 清理原生调用，仅对应这些调用就应按最坏次数预留 480 次 `clock` 与 288 次 `io`，再加各条实际字节和其他阶段。该条件账不覆盖 `join`、额外轮询、快照后的文件产物、外层监督、故障输出、资源消费抖动和实际 Windows 时间。批准新的额度需要有效的完整证书。 [准入与 native reserve](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:560) · [时钟和文件动作的独立扣额](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:107) · [原条件 R6/R7 预算](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_SINGLE_COPY_R6_R7_BUDGET.json)

## 4. 正常收尾的计数向量与两个实际时间门

采用已核 14 帧常规分支，以 P 已确认 Barrier 并准备进入 `cleanup` 为切点。三名子进程首次零等待都见退出，P 全部原生调用、见证和输出均确认完成，watchdog 无额外动作，读线程余项暂单列。已核的清理计数为一次 Stop、六次等待／退出码、七次关闭、两次 Job 查询，共 **16 次 Native**。每个都写完整见证，故对应 `clock=80`、`io=48`。此外每名子的轮询准入各一次，两个 reader 的 join 各取一次时钟，watchdog 的 join 再取一次时钟，合 **6**。最终 STOP 见证使用 3 项 I/O、关闭整个 Witness 用 1 项，后六个文件各用四项，共 **28 项**，各还占一个时钟读。故该具名正常收尾至本地返回至少留 **114 次 `clock`、76 次 `io`、16 个 `native`、3 次 `polls`**。正文费用等于这 16 条 native 见证、STOP 见证和六个末端文件的真实写入请求量。 [旧 Native 分组](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_SINGLE_COPY_R6_R7_BUDGET.json) · [等待和清理](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1010) · [最终七份流收尾](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1235)

一般化同一分支，设 U 为最终成功前发生的额外零等待未终结迭代且后继 10 ms 等待已经返回，A 为切点后新发且完整见证的普通 Native `ReadFile`，B 为切点前已登记原生序号、切点后才首次进入记录返回时钟并写完整见证的在途 ReadFile，J 为切点后额外 watchdog 轮询且未参与额外 Stop。具名计数向量为：

| 剩余计数 | 具名表达式 |
|---|---:|
| Native 序号 | `16+2U+A` |
| 显式 I/O 次数及程序的 `INPUT` 对应扣额 | `76+6U+3(A+B)` |
| 时钟读 | `114+11U+5A+4B+J` |
| 轮询 | `3+U+J` |

U 每次增加一次循环时钟、两个完整 Native 见证和一次 `polls`。B 的下发时钟及 Native 序号已在前缀扣过。若切点落在其它回调或已有写入的中间，按真实阶段减少重复计费，保留未完成证明。普通读仍须逐条通过 `native+96` 和工作时限，表内向量不能代替各时点的前置门。多个线程的共享 `Meter.take` 已持有 `RLock`，这里的缺口为遗漏独立维度的剩余量。 [线程计数锁](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:350) · [reader 收尾与 watchdog](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:796) · [真实 Stop 循环](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1067)

另以相同隔离方法执行冻结的 `cleanup` 和 `controller` 自 `local_ok` 起的 AST 后缀。给定已登记的三个过程柄、三个管道柄、一个根 Job 柄以及七个内存流，分别验证 `U=0` 和 `U=2`，均取 `A=B=J=0`。两者都经原函数关闭七个内存流并返回 0。第一组实得 `clock/io/native/polls=114/76/16/3`，第二组为 `136/88/20/5`。Python `INPUT.calls` 与对应 `io` 计数一致。各内存上下文的 `payload` 实得 10,741 和 12,716 字节，等于各内存流累计写入字节；它们不充当实际源的产物长度上界。两次均未调用 Win32、导入项目驱动或执行真实文件写入。 [本地后缀位置](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1231)

R62 `Native.bytes_read` 调用 `Native.call` 时未设置 cleanup，`Native.call` 也未向 `Meter.admit` 传 collection。因此新发 pipe `ReadFile` 受 **20 秒**工作窗。尽管 `validate_limits` 有 **25 秒**读取配置，`io` 给 collection 的是 Python 文件读取和 stat 等所列操作，不能自动延长 Native 管道的新读截止。早发的 pipe read 可以在此后返回。若其结果为正量，读取者必须再次调用才能取得最终 EOF，该再次下发在 20 秒到点后即失败。即使外层此后观察到进程和管道都终结，内置 reader 的完整性仍须按其真实前缀验收。 [原 20／25／30 参数](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:304) · [pipe 读取与调用](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:658) · [实际读取循环](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:735)

## 5. 外层验收条件及下一项

独立观察者须分别处理五项事实。登记停止意图、原生下发、原生返回、证据落盘、实际对象终结，各使用本身的证据；已终结的实际进程和稳定的已核根空集按既有合同验收。遇到未确认的见证前缀时，保留实际已见字节和所耗额度。对没有独立证据的原生返回保持 `UNKNOWN`。正常回值和实际对象已经终结仍是不同合同，原次数门也不因失败前缀而重开。 [既有 Job 核验顺序与观察范围](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_JOB_ACCOUNTING_AND_PROCESS_EVIDENCE.md)

下一项是把具名正常收尾的向量加入后继 Native 候选证书，并核独立外层采集在原 20 秒 pipe 下发截止后尚需覆盖哪些真实字节和 EOF。该项须付独立接收、终止和落盘成本。当前得到的是冻结源码的条件证明和内存投影。正式 Native、回归及 CC02 两案恢复均 `NOT_RUN`。本轮 CC02 角色审签 V1 尚无实际答复，原工程文件和审批原件保持原字节。 [角色审签 V1](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FORMAL_ROLE_BINDING_REQUEST_V1.md)
