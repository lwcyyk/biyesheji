# R62 内部截止与真实外层起点的绑定

本轮继续完整 Native 的 R8 审计。CC02 两案的正式保管和实施批准仍待定。冻结 R62 在完整准入中只核 `external_start_monotonic` 为 `int` 或 `float`，将原值交给 Meter 和内部 watchdog。该字段与实际外层起点的物理绑定必须由独立权源提供。现有相等的资源配置、合法类型及内容摘要不能替代起点事实。 [R62 完整准入](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:305) · [两案尚未授权的实施范围](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_TWO_FILE_STATIC_REVIEW.json)

## 1. 冻结源及受限复核

锁定文件 SHA-256 为 `bdfcd8a6ff0a66536aa6640aa588ed638e3174939c2c91ed5667ce65da2d3d73`。对原 AST 只执行三处隔离片段，分别为字段类型验证、`Meter.admit` 的阶段截止以及内部 watchdog 的时间谓词。时钟是合成标量，没有执行整个准入、目标启动或 watchdog 动作，没有使用任何真实 Policy 或 Approval 对象。完整批准、次数和实际证书保持原状。 [字段类型门](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:309) · [Meter 使用该字段](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:350) · [watchdog 实际时间条件](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1067)

| 合成边界 | 字段类型检查 | 工作、采集、清理的时间比较 | watchdog 的时间谓词 |
|---|---|---|---|
| 真实合成起点与声明值相符，三段截止均已过 | 通过 | 三项拒绝 | 成立 |
| 声明值为有限整数，早于当前采样但晚于实际起点 | 通过 | 该次三项保持可入 | 未成立 |
| 正非有限浮点 | 通过 | 该次三项保持可入 | 未成立 |
| NaN | 通过 | 该次三项拒绝 | 未成立 |
| 负非有限浮点 | 通过 | 该次三项拒绝 | 成立 |
| 布尔字段 | 拒绝 | 未进入合法路径，内部比较结果不作为证据 | 同前 |

这些结论只说明三处独立谓词的行为。有限正偏差样本已经足以证明，增加“有限”或“不晚于当前采样”的检查仍无法证明起点真实。内部 watchdog 还有轮询上限、失败收尾和其他条件。独立外部监督也可能按其自己的时钟停止。故该证据不推出一个实际目标能够无期限运行，也不推定故障样本会通过正式审批。 [其他中止条件](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1067)

## 2. 为什么真实起点决定时限

令同一计时域的实际外层起点为 \(t_0\)，声明值为 \(\hat t_0\)，固定阶段宽度为 \(B\)。源码以 \(t<\hat t_0+B\) 为继续条件，因此声明起点比实际起点偏晚 \(\Delta=\hat t_0-t_0>0\) 时，内部截止同样推迟 \(\Delta\)。watchdog 的时间触发也直接依赖同一声明值。这个结论与字段是否能被正常序列化无关。即使样本中的声明值早于检查点，真正已过去的时间仍会被少计。

在已证明使用同一时钟域、频率和表达精度的数学模型中，一个有限且经证不晚于实际起点的值，可以保证内部准入不会把计划截止推迟。若合同要求显示的起点就是真实事件，还须实际记录该事件，不能凭更早的保守值伪造起点时间。记录和批准引用同一内容摘要只证明引用了相同字节，签发者仍须证明这些字节来自该次外层的实际测量。早拒绝两案的路径停在构造 Meter 之前，继续用已审计的外层阶段时钟；此本地谓词结论填补完整 Native 的独立缺项。 [两案的时点结论](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SUPERVISOR_APPROVAL_BOUNDARY.md)

## 3. 正式 R8 的可审查条件

- **权源先于目标进程。** 独立批准及证书须绑定实际外层、真实开始事件、时钟域和 Attempt。有限精确的数值、实际 OS 创建及进程源、当前允许的工作时段都须一致。当前 CPython 的单调域和原外部过程应可独立复核，不能从目标传来的数值自行确认。
- **持续与接管分开。** 已实测同一活观察者可以通过实际进程对象的连续持有支撑时钟域。若历史观察者退出，纯 PID、FILETIME 或其他标量不能作为同一实际对象继续发起的证据。各功能从真实预先计费点核定，不延长旧 Grant，不重置已经发生的费用。 [已证明的活句柄组件](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_LIVE_CLOCK_OBSERVER.md)
- **截止与实际终结分开。** 记录实际越界后的最后许可、停止请求、真实退出、所有权关闭、各流 EOF 或 UNKNOWN。即使字段正确，异步终止、调度间隔和底层 I/O 的实际耗时仍须核证。20/25/30 及 90/115/120 的固定配置继续保留其原来受批语义；三处纯比较不能完成 120 秒全流程验收。 [此前有限等待的实测](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G2_FINITE_WAIT_DEADLINE_BOUNDARY.json)

现有 R56 外层提供可复用的核对模式。其外窗先核受保护 ROOT 票据、批准的源和时钟映射，并检查当前采样在外窗内。它为内层在 `CreateProcessW` 前主动取同域计时，随后核定所需窗口。R56 的票据只覆盖 `R56_TRUSTED_H_ONLY`，它的内层字段为 `inner_start_monotonic`。在当前 `scripts` 与 `tests` 的 Python 源码中查找，`external_start_monotonic` 只出现在 R62 消费端。还未找到能直接为 R62 提供该字段并经实际授权的签发代码。因此复用该时点与绑定方法仍需明确 R62 的真实外层、用途和新圈定范围。 [R56 的受保护票据](D:/毕业设计/auth-lifecycle/scripts/run_r53_local_main_host.py:283) · [R56 内层实际采样点](D:/毕业设计/auth-lifecycle/scripts/run_r53_local_main_host.py:716)

最小后续是核对拟允许的独立外层能否从实际进程出生前给该字段提供真实、同域及不可替换的事件绑定。若能够绑定，按上面的真实终结条件验收；若只能提供已经审批的字节及类型，R8 不具备单独证明。资源证书、源码变更、正式 Grant 及目标运行均未启用。
