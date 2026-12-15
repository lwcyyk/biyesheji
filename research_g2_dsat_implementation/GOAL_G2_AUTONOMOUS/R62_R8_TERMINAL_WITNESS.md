# R62 截止前下发、晚返回与外部终点证据

本轮核对完整 R62 的 R8 终点。冻结源码允许一个已通过时间准入的调用在截止之后才正常返回。对最后的收据关闭也得到两条内存轨迹，收据字节和本地返回码相同，终点却位于截止两侧。该结果解释了为何独立的实际结束观测仍是正式验收条件。 [上一轮真实起点及截止比较](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_TICK_SECONDS_AND_CUTOFF_PROOF.md)

## 1. 工作窗与 Native 正常返回

隔离调用冻结的 `Meter`、`Native.call` 和 `Native.good`，用纯内存计时器与同步返回的替身代替全部系统调用。起点取 100，工作窗截止为 120。一项已批准额度内的抽象调用在 **119.875** 被准入，替身在 **120.125** 返回正常值。原包装器确实记录了两个时间，`good` 仍返回正常值。可从自己的日志获知返回晚于工作准入窗，不能只凭返回值判定按期完成。真实控制器还有 watchdog、后续复核和外层监督。这里不推定它们在同一实际运行中成功或失败。 [原先验门及返回记录](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:560) · [正常返回判定](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:591)

## 2. 最后一个证据动作的两种结果

对原 `controller` 最后两条语句、`Evidence.write`、`close_stream` 和 `io` 进行独立内存复核。两条成功轨迹都从相同的合成前缀、相同的 `local_ok=True` 开始。文件、原生调用及时间都是替身。逐字节的格式化和原判断来自冻结 R62。 [原收据与本地结果](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1253) · [原写、同步及关闭](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:427)

| 轨迹 | 合成 `fsync` 返回 | 合成 `close` 下发与返回 | 本地结果 | 观察到的协议字段 |
|---|---:|---|---|---|
| 按期返回 | 129.900 | 129.900 → 129.950 | 0 | `CONFIRMED` |
| 晚于局部 30 秒窗返回 | 129.900 | 129.900 → 130.125 | 0 | `CONFIRMED` |
| 同步到点才返回，关闭前的准入拒绝 | 130.000 | 底层 `close` 未发出 | `PHASE_CUTOFF_UNCONFIRMED` | `UNKNOWN` |

前两条的收据正文逐字节相同，SHA-256 是 `0aa2a514d725f3cb1d47ce1e45d250107fbce12e151d3bfb7ea03fe82a73c5e9`。它们在本地 0 返回之前均得到关闭回证，但只有第一条在设定时限前完成替身动作。若观察者只拿原收据正文与本地返回码，同一观察输入会对应两个不同的计时结论。原收据的内容已经把 `own_receipt_write_close`、`P_native_exit` 标为未知，`complete_success` 和 `strict120_proved` 也都为 false，与这个边界一致。 [原收据字段](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1254)

第三条验证了已记录的失败前缀。`close_attempted=True` 在进入包装器前即写入，但后继截止拒绝使实际关闭替身的调用次数为 0，流仍未关闭。程序末尾只针对尚未标记的流尝试关闭。实际独立观察必须区分“已登记尝试”“已发出调用”和“已观察返回”。此结果是对冻结代码与先前静态推论的独立复核，未引发真实文件句柄泄漏、关闭、终止或补跑。 [原关闭尝试标记](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:465) · [原 `main` 收尾](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1330) · [此前的关闭状态论证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/EXECUTION_LOG.md:302)

## 3. 外部三值验收

按正式批准范围列出**必须完成**的事件，例如 P 实际退出、每个需要的 EOF、真实归属关闭、受信留存完成。这里只对定义在一个真实已核时钟域内的终点做判定。不能用另一个观察域直接填绝对值。设严格截止为 D：

- **已证在限。** 所有必要事件均已有真实完成证据，均能给出严格早于 D 的可靠上界。例如真实进程柄已确认终止、外层随后同域采到上界，且该上界仍在 D 之前。
- **已证超时。** 至少有一个不可缺少的事件有证据表明在 D 或之后仍未发生。例如在已过 D 之后发出的可信零等待，针对已验证的同一进程对象，实际返回未终结。不能把较早发出的调用仅因记录返回晚就作为此类下界。
- **证据不足。** 只在 D 之后第一次看到进程终结，且没有能与同一域关联的实际退出时点或前一条可靠下界，这能说明外层观察较晚，却不能独立断言进程实际上在 D 后退出。对同一原收据与退出码也如此。审批级结果保持 `UNKNOWN` 或原协议对应的不完整状态。

在同一可信时间轴上，整体通过需要所有必要事件的最迟上界严格早于截止。若多个阶段有不同截止，分别做上述判定再汇总。文件发布已核、进程已终结及 pipe EOF 相互独立；实际跨越时限的写入、资源或清理继续按事实计费。不同域的 `GetProcessTimes` FILETIME 必须通过已证明的时间映射才能代替同域事件证明。 [同域与精度边界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_LIVE_CLOCK_OBSERVER.md) · [外层终结及等待边界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G2_FINITE_WAIT_DEADLINE_BOUNDARY.json)

## 4. 裁决

已得到可复核的原源码终点见证，排除用原收据 + 本地 0 作为严格 30 秒或完整 120 秒的证书。下一项应按正式批准范围核定外侧实际观察者，明确每个终点事件的可核上下界及真实 I/O、资源和收尾权源。没有改源码、签发 Grant 或运行目标；完整外层、R1–R8 和正式恢复仍为待证。
