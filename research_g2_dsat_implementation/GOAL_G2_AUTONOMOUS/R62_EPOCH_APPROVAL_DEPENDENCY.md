# R62 起点物化、原文摘要及独立审批的顺序

完整 R62 的 Policy 原文包含实际外层起点，Approval 又须匹配该 Policy 的完整 SHA-256。因此，能否先获得执行批准，取决于批准的是固定的最终原文，还是明确授权受信主体按冻结规则物化最终原文。现有 R56 有后一类受限做法，但旧范围及进程创建顺序都不能直接移用于 R62。 [上一轮起点真实性检验](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_R8_EPOCH_BINDING_AUDIT.md)

## 1. 原源码的两个约束

1. `Approval.policy_sha256` 与实际读取的 Policy 原始字节 SHA-256 比较，Approval 的实际字节还须匹配发起参数的独立摘要。若真实起点来自外侧当场采样，先有该值，才能固定最终 Policy 并核对它的独立批准。用两个仅在合成起点上不同的普通记录复算，原文摘要确实不同。未构造或读取实际输入。 [完整原文绑定](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:208)
2. 原 `entered_main` 先 `admit`，继而构造 Meter，并在调用控制器前执行默认工作窗检查。隔离执行冻结的纯比较，合成 elapsed 为 0 和 19 时通过，20、25 和 30 时拒绝。该分支只核定比较结果，不代表正式执行、终结或资源验收。 [进入控制器前的实际检查](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1276) · [工作、采集、清理窗口](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:350)

如果先采样真实起点，再生成材料、等待独立的最终字节批准、启动 P 并运行到工作窗检查，则上述时间都占用从该起点开始的 **20 秒**。批准等待如果已达到 20 秒，实际控制器没有这段工作时间可用。更长的外层 90/115/120 秒并不恢复已走完的内部工作窗。该推导以真实起点和同一单调域为前提。对于 CC02 两案的预期早拒绝，代码尚未造出 Meter，不能借用这一内部比较作为其外部计时证据。 [冻结 R8 配置](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:303) · [两案早拒绝的外侧计时责任](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SUPERVISOR_APPROVAL_BOUNDARY.md)

## 2. 区分事先允许的范围与真实的最终批准

设 E 为真实工作起点的采样，P 为最终 Policy 原文固定，A 为可信权源对该原文的独立决定。若真实 E 是 P 中的确切数值，并且 A 必须绑定最终 P，则信息依赖为 **E → P → A**。若还要求 A 已生效才允许发生 E，此依赖成环。这里的 E 必须来自已发生的真实事件。预先填的预计值或两个事件恰好读取到同一粗粒度刻度，都不能证明事前批准已绑定到后来发生的测量。

| 可以审查的顺序 | 要求和边界 |
|---|---|
| 测量起点后签最终原文 | 保持原 R62 绑定。另须正式允许计时从签最终原文之前开始，将材料生成、独立决定以及全部前置时间计入窗口。只有当全部步骤赶在该值的真实截止之前，才有成功执行的时间。无条件人工时限仍不可证明。 |
| 事先批准可变字段及派生权，再生成并核准实际字节 | 真实原授权须明示允许的字段、其来源、可变范围、审批独立性、次数和资源。测量后由已获准的权源按同一 Attempt 物化最终 P，再核定为它生成的独立 Approval。两份最终文件及其完整摘要必须在允许创建 P 前就绪。授权早于运行，不把真实应用的审批、原文字节和费用变成模板中的占位符。 |
| 事先签计划起点或先创建再交付最终审批 | 只有原合同明确允许这种不同的时间或创建语义，才可单独验收。当前审计依赖实际测量和创建 P 前的独立批准。不可仅凭计时字段类型相同或进程处于挂起，登记为满足原门。 |

第二行可以保持 R62 消费端的两个确切摘要比较。额外工作发生在真实独立外侧的受控生成与签发，须明确保留批准了哪些变化、由谁测量、何时最终冻结及何时获准创建。已审核模板与实际读取的 Policy 各自保有原字节，不能覆盖已提交、由旧 Grant 绑定的归档。后续的真实 P PID、创建时间、Job 和读回证据在进程实际出生后关联，事先审批只能绑定其计划作用域、实际可用来源和受控创建条件。 [R63 独立执行批准及后继出生证据](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r63/R63_CC02_QUALIFICATION_AND_RECOVERY_PROOF.json:300) · [R64 独立时序及禁止覆盖](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r64/R64_CC02_BOOTSTRAP_GRANT_DRAFT.md:40)

## 3. R56 现有基线具体做了什么

固定 R56 源码先核定独立批准的 Master、ROOT 票据与原用途，接受的延后绑定字段严格为 `host_guard` 和 `approval_record`。它先测出 `inner_start_monotonic`、再挂起创建其 launcher，从出生状态取得身份后顺序写入 `HOST_GUARD.json`、`LOCAL_APPROVAL.json`、`LOCAL_POLICY.json`，然后才恢复旧 launcher。旧批准的 `policy_body_sha256` 作用于排除了 `approval_record` 字段的 canonical body。R62 则从独立 Approval 文件检查完整原始 Policy 哈希；不能把 R56 的字段集合、摘要取域或作用域直接当作对应凭证。 [R56 精确派生授权](D:/毕业设计/auth-lifecycle/scripts/run_r53_local_main_host.py:283) · [R56 采样及挂起创建](D:/毕业设计/auth-lifecycle/scripts/run_r53_local_main_host.py:716) · [旧派生和恢复顺序](D:/毕业设计/auth-lifecycle/scripts/run_r53_local_main_host.py:917)

因此，R56 可作真实“固定部分先授权、允许的部署字段后物化”的通用基线。在目前的 R63/R62 约束下，**不能照搬旧 R56 的先创建、后物化本案最终文件**。两个已批准的旧字段也不包括 `external_start_monotonic`。若要使用这种基线，R62 的实际源及独立批准须先明确允许、测量和绑定此字段，在任何 P 实际出生前生成并核对最终两份原文及真正执行许可。原 R56 文件未修改，也未授权 R62 运行。

## 4. 当前裁决

已排除把“先签最终字节，又从签署以后才开始采样真实起点”同时当作固定原稿要求，也排除直接复制 R56 的创建与派生顺序作为 R62 验收。下一项是核定实际计划是否能采用授权过的模板物化，如不能则保留逐案确切原文审批并据真时钟检验 20 秒前置余量。源身份、授权、计费、停止及完整退出继续独立验证。本轮只核查两份现有源码、隔离的冻结比较及合成摘要。没有源码改动、签发 Grant、读取真实原件或启动目标。
