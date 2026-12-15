# R62 Witness 预留与收尾写入顺序

**R62 的失败预留会被正常清理使用；总字节数在文件上限内，仍可能因写入顺序而拒绝见证。** 两组冻结源码内存对照分别复现最终 STOP 少一字节，以及同一读取和停止记录换序引起的拒绝。这为 B–H 合账补上逐阶段、逐前缀的条件。实际 Job、目标执行和正式审批均未发生。 [原 Witness 入口](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:447) · [原收尾计费](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_STOP_DISPATCH_WITNESS_AND_RESERVE.md)

## 冻结写入门的实际口径

令 `W` 为 `NATIVE_CALL_WITNESS.jsonl` 的批准 cap，`R` 为 `failure_reserve_bytes`，`x` 为已确认正文。`validate_limits` 的局部形状要求 `0<R<W`，`Evidence.event` 在伴随同一 Writer 锁且前缀无未知时逐事件检查。`final=False` 要求 `x+len(event)≤W−R`，`final=True` 要求 `x+len(event)≤W`。`x` 是共享总确认量，计入所有已经写入的类型。`Native.call` 用 `final=cleanup` 提交实际回值，故正常的 STOP、退出观察、资源关闭和 Job 快照会进入后一种写法。P 的 `P_STOP_AND_EXIT` 在这些操作之后另写一次，也在后一种门上，因此没有保留独占的最终记录区。预留空隙不能替代真正的读回、写确认和实际资源权限。 [原 R7 cap 形状](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:296) · [Native 保存实际回值](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:582) · [控制器末记录顺序](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1235)

## 反例一，最后记录差一字节

提取冻结 `Meter`、`Evidence.event`、`Native.call/good/close/request_stop`、`observe_exit`、`cleanup` 和控制器最后的 `P_STOP_AND_EXIT` 写入语句。使用纯内存流和固定时钟，建立三份已知子句柄、三份管道句柄及一个根 Job；16 项清理原生调用全部用正常替身回值。普通前缀实际为 **601** 字节，16 条清理见证实际增加 **12,156** 字节，最终 STOP 在同一具名上下文的编码需要 **978** 字节。以原源码分别代入下表。 [原清理的三子、句柄及快照](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:988)

| `W` | `R` | STOP 前已持久确认 | 当时剩余 | 原 STOP 门 |
|---:|---:|---:|---:|---|
| 13,734 | 978 | 12,757 | 977 | `WITNESS_CAPACITY_OR_PREFIX_UNKNOWN` |
| 13,735 | 978 | 12,757 | 978 | 确认，最终正文 13,735 |

在第一条，整个普通前缀通过 `W−R`，16 个清理回值已经返回、按原记录确认。原 `TERMINATION_API_RETURNED`、`PROCESS_EXIT_OBSERVED`、`JOB_EMPTY_CONFIRMED` 与 `CLEANUP_CONFIRMED` 均为真。重放尾部前的 `unknown` 为零。清理结束时已跨过 `W−R=12,756` 一字节。故即使设 `R` 正好等于最终 STOP 的真实长度，最后写仍可在发起前拒绝。第二条以其余输入完全相同只增一个 cap 字节，原函数实际完成同步替身和记账。这是作出完整证据容量推断时的局部反例，没有生成获批准入书、没有读取真实原件。 [原 `cleanup` 完成标志](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1055) · [原证据 cap 的写前检查](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:447)

## 反例二，同样两条记录换序

使用原 `Evidence.event`、原 `canonical` 和保持计数位数不变的内存替身。普通已确认前缀 **507** 字节。选择一条按普通路径记录的 `ReadFile` 终结回值 `0/109`，编码 **655** 字节，以及一条 cleanup `TerminateJobObject` 正常回值记录，编码 **664** 字节。取 `W=1,826`、`R=664`，普通 cap 为 **1,162**。两次使用完全相同的记录内容，只改变到达 Writer 锁的顺序。 [原 `ReadFile` 结果和编解码顺序](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:658) · [原停止结果](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:685)

| 首先写入 | 第二条写之前的确认量 | 第二条实际判定 |
|---|---:|---|
| `ReadFile` 终结 | 1,162 | STOP 写确认，总量 **1,826** |
| STOP | 1,171 | `ReadFile` 在普通 cap 拒绝，文件保持 **1,171** |

因此 `507+655+664=1,826` 能证明物理正文总量可以容纳。能否完成写入还受 `x` 与事件类别影响。第二条投影孤立核验的是写门的到达顺序；在正式系统中，读请求可先于 STOP 下发、晚于 STOP 记录返回，前提须由真实读者、截止、句柄和原返回时序证实。旧 `Native.call` 先登记原始回值，随后才写 Witness；若晚读的 Witness 因 cap 拒绝，保留实际读取结果、实际消耗和相应异常或未知，不将其当成未发请求。 [原 Reader 线程与错误登记](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:735) · [在途的 P Reader 费用](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_STOP_DISPATCH_WITNESS_AND_RESERVE.md)

## 同一具名分支需要的阶段证书

在指定故障模型中，令 `B` 为全部具名普通记录的联合字节上界，`C_pre` 为最后一条普通记录前可能已写的 cleanup 字节上界，`C` 为完整清理见证字节上界，`T` 为最终停止记录字节上界。若该分支各写入、同步和计数都满足原门，充分的局部容量条件为

`B+C_pre≤W−R` 且 `B+C+T≤W`。

前式约束普通门实际使用的共同前缀。后式约束完整保留。若各上界不能同时达到，还可用按阶段互斥的联合最大值改进。证书要覆盖实际承诺的排列顺序和所有产生者，不能只证明 `Σ字节≤W`。若允许读或写记录损坏、未确认，`prefix.unknown` 会阻止后续写，仍须走原独立故障取证，增加 cap 不会修复。 [原 Witness 未知前缀门](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:447) · [原 R62 失败保真责任](D:/毕业设计/research_g2_dsat_implementation/2026-11-17_r58/R58_NATIVE_PROBE_EVIDENCE_CONTRACT.json)

沿用先前具名 `Q=32,U=0`、三位 Native 序号和完整普通退出，不给上述内存例添正式意义。每条正式清理 Native 见证按旧定长 `794+271=1,065`。在正常 join 前，R 停止与三子最终等待／退出码共 7 次，后面的实际关闭和 Job 快照均在 join 后。于是 `C_pre≤7,455`、`C≤17,040`，原 STOP 留额 `T=1,494`。在原证书 `W=377,966` 的逐项表内，扣这两项得到旧普通分项的条件上界 `B=359,432`。如果把整个 `C+T=18,534` 同时定义为普通门隔开的 `R`，采用上述可在前后任意交错的分段证书，则要求 `W≥385,421`，比只计总和多 **7,455**。维持 `W=377,966` 时，此布局在第一个充分条件允许 `R≤11,079`。例如设 `R=8,192`，具名正常分支的两个局部条件均满足，普通门有 **2,887** 字节余量；这没有证明真实异常需要的预留至多 8,192。把全 `C+T` 隔离出来并维持原普通 cap，仍需缩紧同一轨迹的前缀上界、证明交错约束或采用另获准的有界分项留额。这些是既有分项上界的联合规划判定，不能据此声称运行真实消耗了所有预留。 [原 N=90+Q+2U、逐文件宽度和 STOP 留额](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_SINGLE_COPY_R6_R7_BUDGET.json) · [原读者 join 与关闭先后](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1022)

在具名旧单副本、旧 G4 附加证据仍分别预留的规划中，原 R6／R7 余量 **8,618／22,438**。若再拿独立 **7,455** 字节给这一交错保证，计划余量为 **1,163／14,983**；这笔差额属于预留，只有实际写入或持有的正文才成为观测消耗。冻结 R62 的四条全帧 R6 预留以及外层终端尚有各自的容量阻碍；本轮的计算不会修复这些阻碍，亦无法替换 B–H 全域和 R8 的证书。 [旧 G4 费用与边界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/EXECUTION_LOG.md:1245) · [冻结 P 的四帧预留](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1129)

`R62_WITNESS_RESERVE_NEEDS_PREFIX_AND_INTERLEAVING_CERTIFICATE`。下一项用实际获准分支的普通晚读、正常／异常清理和最终 STOP 的联合上界给出可证分配，同时核对各外部产物、故障与完整 2 MiB。原同次 Native、CC02 恢复和定向回归均未运行。没有变更工程或历史来源。 [B–H 现有证据账](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/FINAL_ACCEPTANCE.md:19)
