# R62 根 Job 终止的因果归属与退出码

**冻结 P 的本地通过谓词无法区分 W_s 是被 R 终止，还是在 R 终止调用前自己以相同退出码退出。** 原控制器先逐个检查进程仍未退出，随后调用根 Job 终止，再检查三个退出码均为 `1`、R 空与清理成功。子进程自身未处理异常同样可使固定 CPython 返回 `1`。本轮用原判据和两个合成轨迹确认记录可以完全相同，因而正式资格需要独立补归属证据。原 `PROBE_RECEIPT` 已把本地与正式验收分开，`complete_success` 仍为 `false`。 [原 Barrier 与本地谓词](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1206) · [原 PROBE_RECEIPT](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1252)

## 原合同和可复核对照

P 收到 `HOST_BARRIER_LATCHED` 后，用真实保留柄分别核身份、R 归属和 `WaitForSingleObject(...,0)==258`。三条等待分别发生，它们只证明各调用时的未终结。随后执行 `cleanup`；`request_stop` 以 `TerminateJobObject(R,1)` 请求，允许在原 cleanup 硬窗内开始。它单独保留是否请求与 API 是否返回。确认进程 signaled 后，`observe_exit` 只读 `GetExitCodeProcess`，没有取最终实际退出时间或退出原因。Job 末快照证明具名空集，预期退出码与所有者清理仍是各自事实。 [原 `request_stop`](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:685) · [原 `observe_exit`](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:976) · [Microsoft TerminateJobObject 的当前成员和退出码](D:/毕业设计/research_g2_dsat_implementation/2026-11-17_r57/sources/official/W03.txt:20)

W_s 发出 READY 后在工作窗内持续调用 `bus.receive()`。若某次实际观察达到 20 秒，原 `Meter.admit` 报 `PHASE_CUTOFF_UNCONFIRMED`。`main` 保留异常后可抛出一组未处理异常。固定 CPython 3.12.14 上只运行不含项目来源的等形普通异常组，退出码实测为 `1`。无实际 Windows Job、凭据读取或目标入口。 [W_s 等待](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:903) · [Bus 工作门](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:777) · [Meter 三时窗](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:350) · [原异常退出](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1308)

设 P 在相对 20 秒前完成三个未退出观察，在 22 秒才真正进入 R 终止，两条纸面轨迹的 P watchdog 都没有先执行截止停止，也没有出现其他 P 已观察错误。第一条轨迹中 W_s 在此间一直等待，随后与 H_s、L_s 一起由 R 终止。第二条中，W_s 在 20.001 秒自己的工作门拒绝，先退出为 `1`；L_s 在 P 请求终止前尚未把 W_s 的异常证据转发给 P，H_s、L_s 仍活着。P 在第二条仍对这两个实际活成员成功调用 R 终止，并观察到三个既已终结的原进程柄、同样的三条退出码与 R 空状态。H／L 提前未转发的原文在这条轨迹保持未确认。Windows 运行中这组排程是否出现，仍须另证。 [P 终止时序](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1206) · [P watchdog 观察条件](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1067) · [内部 stderr 与迟发前缀边界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_W_EOF_FIRST_WRITER_LIFETIME_AND_CAPTURE_COST.md)

从冻结源 AST 提取 `Meter.admit`、`Native.request_stop`、`observe_exit`、`cleanup` 与 `local_ok`。用精确时钟替身核 `20.001` 工作门拒绝、`22` 清理门准入。用同一套纯内存进程柄与 Job 回值，分别令 `TerminateJobObject` 把尚活的三个或两个角色置为 `1`。两组实际运行原 Python 清理及本地谓词。两组 `exit_record` 和 `children` 逐字段相同，原 `local_ok` 均为真。唯一不同的是替身记录的实际受 R 终止成员，分别为 `H_s,L_s,W_s` 和 `H_s,L_s`。这是一条冻结证据判据的区分反例；这两组内存对照实际 Win32 调用为零。 [原清理函数和 Job 空检查](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:988) · [原本地通过条件](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1231)

## 对实际资格的影响和最小取证

| 现有观察 | 可登记的事实 | 对因果归属仍缺少的事实 |
|---|---|---|
| 三个 `WAIT_TIMEOUT` 与同进程句柄 | 各采样时该进程尚未 signaled，身份已核 | 最后一次采样到真正 API 下发之间的终结 |
| 受信 P 发起并收到终止成功 | 当次根 Job 的调用及真实结果 | 哪三个进程在调用实际生效时仍活动，以及哪个退出由它造成 |
| 三个退出码均为 `1`、R 空、清理正常 | 所观察退出与结清 | 自行退出与被终止的区分，内侧 stderr 等原文的完整性 |

可先为独立验收添加逐角色**反证**。每个原句柄被确认 signaled 后、关闭前读出真实 `GetProcessTimes` 的 ExitTime，记录 `TerminateJobObject` 的实际下发窗口；把两种时钟量换算为带可信误差界的同域时间区间。若某角色退出的最晚可信时点严格早于调用下发的最早可信时点，可排除由该次调用引起的退出。区间相交或只证明在调用后退出时，因果仍须依额外证据确定。原身份调用只保留创建时间，不能替代这项新观察。现有普通时钟跨域观测不自动给出任意异常墙钟跳变的误差界。 [H_s/L_s/W_s 同柄身份](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:609) · [GetProcessTimes 的有效输出规则](D:/毕业设计/research_g2_dsat_implementation/2026-11-17_r57/sources/official/W29.txt:30) · [既有真实终结时间边界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_R8_TERMINAL_WITNESS.md)

另作一次固定解释器的普通自有进程对照。同样的未处理异常组退出 `1`，stderr 为 285 字节。父进程保持其创建返回的进程柄，在等待完成后调用 `GetProcessTimes` 成功读得 creation/exit FILETIME `134395579275303878`／`134395579275877742`。父进程同域的出生前和读取后 `GetSystemTimePreciseAsFileTime` 值为 `134395579275292749`／`134395579275908616`，顺序可核。本对照实测了对已退出的自有进程用原句柄取 ExitTime 的能力。它只涉及一个普通异常子及该次墙钟样本，未创建 Job，未运行 R62，未给正式 QPC 对 FILETIME 的精度或异常域提供上界。 [同柄输出的文档](D:/毕业设计/research_g2_dsat_implementation/2026-11-17_r57/sources/official/W29.txt:34)

若采用专用停止退出码，可排除被证明只产生常规码 `1` 的上面具名反例。要作为全域验收仍应固定允许的自然退出、其它故障源与外部终止权，证明所选专用值不会被这些已允许的其它来源产生，并观察实际 R 同次使用该值。仅改退出码而没有可核故障域或额外来源，会留下同类归属歧义。压缩最后等待与终止之间的间隔也不提供原子操作。缺少上述全域证据时，可保留实际成员与外部退出，同时将「三个均由 P 的本次终止造成」列为 `UNKNOWN`。 [Windows 终止退出码的适用范围](D:/毕业设计/research_g2_dsat_implementation/2026-11-17_r57/sources/official/W03.txt:34) · [基于真实句柄的关闭顺序](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_JOB_ACCOUNTING_AND_PROCESS_EVIDENCE.md)

具名 `P` 正常清理旧小计 `clock/io/native/polls=114/76/16/3`。给三个现存进程柄各多一次 `GetProcessTimes`，并沿旧 Native 包装和每次见证的条件代价 `5/3/1/0`，仅这一分量使小计成为 **129/85/19/3**。暂未加入 ExitTime 字段编码、时钟两域校准、外层独立观察、异常路径及新增持久化。ABI 接口表已经包含 `GetProcessTimes`，无需再增加一个 Windows 入口；正式行为、资源和源改动需要独立审定。 [旧清理分量费用](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_STOP_DISPATCH_WITNESS_AND_RESERVE.md:38) · [冻结原生接口表](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:529)

`R62_BARRIER_TO_STOP_CAUSAL_ATTRIBUTION_UNPROVEN_WITH_EXIT1_COUNTEREXAMPLE`。下一项是把这条前退反证纳入同一次真实原生资格验收，先确定能否在同句柄、同时间域取得退出顺序，或者给专用停止退出码取得覆盖实际故障源的严格证明。现有直接 ABI 申请只涉及三份新源码的范围，独立真实决定仍待答复。本轮没有扩大实现内容或运行资格。CC02 正式恢复、该 Job 嵌套资格和定向回归仍是 `NOT_RUN`。 [现有直接 ABI 源码审签](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_DIRECT_ABI_SOURCE_AUTHORIZATION_REQUEST_V1.md)
