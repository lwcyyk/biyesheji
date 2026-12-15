# CC02 计时起点、Grant 失效与 Commit 恢复

冻结 R63 的时钟字段只有起止值。按实际 Windows 样本核对后，不能把不同来源的启动时间当作同一个授权时钟标识。另按 R63 的原始摘要绑定证明，即使只延长 Grant 的到期时间，原 Commit 也不会自动承认新 Grant。这个结果同时约束同一外层等待确认及退出后的恢复。 [前置监督与恢复边界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SUPERVISOR_APPROVAL_BOUNDARY.md)

## 1. 当前 Windows 的时间来源

现机只读观察到的三个结果如下。没有重启、修改时钟、运行目标或读取正式输入原文。

| 来源 | 本次得到的 UTC 值 | 能证范围 |
|---|---|---|
| 系统日志 Microsoft-Windows-Kernel-General 事件 12，记录 201738 的 `StartTime` | 2026-11-18 01:28:06.500000 | 观察到该日志项及其中时间字段。 |
| 本地 `Win32_OperatingSystem.LastBootUpTime` | 2026-11-18 01:28:08.103600 | 观察到 WMI 返回的最后启动时间。 |
| `GetSystemTimePreciseAsFileTime` 与前后 `GetTickCount64` 做五次同序采样，UTC 减该刻已报告运行时间 | 01:28:06.150351 至 01:28:06.150388 | 当次相关样本。量化、调整及读取时差不能由这项换算消除。 |

前两项相差 **1.603600 秒**。第三项五次取样的两次 tick 返回均为 95,553,812 毫秒，UTC 仍在变化。表中范围只是这五次换算值的跨度，不提供通用误差界，也不证明任一字段具备不可重用的启动标识。Windows 文档将 `GetTickCount64` 定义为从系统启动起的毫秒计数，分辨率受系统计时器约束。故保存起止两个整数或用 UTC 减运行时间，均不能单独赋予跨宿主恢复可信身份。连续持有并可验证的原授信观察者能作为同域证据的一部分。宿主离场或时钟域不明时，仍须核定独立的实际时钟域和授权有效性。 [Windows GetTickCount64](https://learn.microsoft.com/en-us/windows/win32/api/sysinfoapi/nf-sysinfoapi-gettickcount64) · [Windows 操作系统 WMI 字段](https://learn.microsoft.com/en-us/windows/win32/cimwin32prov/win32-operatingsystem) · [已锁的 Python 时钟测试](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/EXECUTION_LOG.md:610)

## 2. 两阶段的计时候选

| 时点 | 观测位置 | 判定 |
|---|---|---|
| `t_cust_begin` | 受信外层，在首次实际计入本案的保管前置工作之前 | 记录真实授权、时钟域与保管阶段额度。每个授权操作须以有效时间窗及未撤销状态为前提。 |
| `t_commit` | 写端实际退出且已关闭写能力，原件发布校验后，Manifest 和 Commit 耐久确认 | 到此可提交独立执行审议。此前时间及读写额度已经发生，不因等待而清零。 |
| `t_approve` | 可核独立权源给出与该实际 Commit 一致的批准 | 真实等待时间须保留。批准自己的时效、Grant 时效与消费状态均须验证。 |
| `t_p_begin` | 实际 P 阶段开始受计费的准备、消费或发起之前 | 同一时钟域观测下，记录该阶段起点与已占额度。前置检查须归属于明确的阶段或整体预算。 |
| `t_p_end` | 已实际取得 P 退出、需要的 EOF 和最后的受信归档回证 | 此时才计算完整 P 阶段的结果及耗时。R62 预期早拒绝先于内置 Meter，不能用进程异常代替外层计时证据。 |

若正式批准采用分段时限，P 的预算窗按受批的 `t_p_begin` 及限时解释，整案同时报告保管、人工等待及 P 时段。在原 Grant 和该阶段执行批准都需要保持有效的操作点，两者的时间窗取交集。对于必须在到期前完成的授权动作，须有经证的调用上界；仅在调用前查询一次时钟不足以证明完成仍在窗内。超期或撤销时保全已提交记录。必要清理由独立有效的留存和收尾权源支撑，不重新取得业务执行权。若总时限仍含无上界的独立人工等待，则不存在无条件的成功完成保证。 [R64 到期及撤销](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r64/R64_CC02_BOOTSTRAP_GRANT_DRAFT.md:40) · [预期早拒绝的外部计时责任](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SUPERVISOR_APPROVAL_BOUNDARY.md)

## 3. 延长有效期为何不能续用旧 Commit

设原 Grant canonical 字节为 G，原 Commit 的 `grant_sha256` 等于 `SHA256(G)`。只改 `until_ns` 得到 G'，在实际核验中必须重新计算完整摘要。如果继续引用原 Commit，校验要求 `SHA256(G')=SHA256(G)`。保持现有 SHA-256 绑定假设时，除非字节保持一致，不能把这种等式用于续权。若把 Commit 的 Grant 摘要也改成 G'，Commit 自身摘要改变，原来的归档与操作追溯链未对这一变化授权。现有范围禁止覆盖旧 Commit。等待期间的既有归档证据仍按原许可留存；新 Grant 如获准，必须依明确的新作用域及独立批准建立，不能自动延长旧时效或重用旧消费名额。 [R63 Grant、Commit 和 Handoff 关联](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r63/R63_CC02_QUALIFICATION_AND_RECOVERY_PROOF.json:289)

将 R63 旧容量示例按在审的 Policy-only 子域实例化，用两组合法宽度的合成纳秒数字，仅改变 `until_ns`。两组 Grant 序列化仍各为 **666 字节**，摘要分别以 `10d25e62…`、`6537cdd7…` 开头。把新摘要填入旧结构的 Commit 候选，则两份 Commit 摘要也由 `e13ea9db…` 变为 `e46bb383…`。这只是对已知 canonical 元数据形状复算，没有生成正式授权或修改真实文件。 [R63 元数据原形状](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r63/R63_CC02_QUALIFICATION_AND_RECOVERY_PROOF.json:461) · [旧早拒绝尺寸模型](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_EARLY_ATTEMPT_REVIEW.md:28)

## 4. 恢复需要读取哪些字节

在当前待审 Policy-only 序列化及只读保管范围内，恢复者需要依次拿到真实 Grant、Manifest、Commit 和同一已发布原件。在这四件的读取均已批准、文件身份和各自规格可先校验时，明确的请求项分别为 **667、398、259、8 字节**，合计 **1,332**。每项包含一个长度探测字节。实际读取成功后须用对应原文重算摘要、比对同一卷和 File ID、确认正确顺序及已占用的 R2 费用。若跟旧具名预算没有重叠而确实再次支付这四项，419,775 的余量剩 **418,443**。这项小计尚未覆盖执行批准原件、时钟域证明、独立权源、整个恢复宿主的源及失败尾部。对未知或异常，不能把未证的资源支出重置为零。 [前案 R2 边界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SUPERVISOR_APPROVAL_BOUNDARY.md:35)

单独将 `clock_epoch` 写进同一 Grant 的 canonical JSON，若其值用 32 个 ASCII 字符表示会增加 **49 字节**，36 字符会增加 **53 字节**。原条件式 `M = 3880 + A + U` 中可供实际批准和其他未计元数据的 216 字节余量分别缩为 **167** 和 **163**。字段中的任意字符串不产生权源。若令早期独立批准绑定共享时钟域，要证明真实来源、保护和该费用的归属；即使不重复写入 Grant，后续读取及校验仍须计费。 [原 M 剩余量](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_EARLY_SCOPE_RECONSTRUCTION.md:29)

下一项应确定在不延长旧 Grant 的前提下，实际时钟域可由哪个持续在场的受信观察者或已审定的不可重用记录证明。随后方可按上述阶段时钟与精确恢复内容形成可审批范围。实际时钟域资格、R1–R8 授权及完整正式源尚未确定。
