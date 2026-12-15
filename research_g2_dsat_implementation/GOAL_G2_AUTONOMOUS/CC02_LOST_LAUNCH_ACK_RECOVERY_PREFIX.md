# CC02 丢失启动回执后的保管恢复与消费状态

**确认原件仍可从受保护槽读出，可以独立于确认 P 曾经读取。** R63 的完整尝试恢复仍要有启动和实际读取回证。在已确认 Handoff、启动回执丢失的分支，可保留受准的原文字节和已消费事实，P 的实际出生、读取与拒绝保持 `UNKNOWN`。本轮将这两个层次代入已封存两案的逐文件费用。具名保管读表为 **1,332 字节**，若还需核已消费 Handoff 则为 **1,714 字节**。 [R63 的完整尝试恢复条件](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r63/R63_CC02_QUALIFICATION_AND_RECOVERY_PROOF.json:320) · [实际丢回执先例](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_CC02_CONSUMPTION_AND_LAUNCH_GAP.json)

## 两案的证据次序

- **保管恢复。** 读取者经独立权源验证当次恢复权限、受保护根、当前时钟与有效性，再核实际 Grant、Manifest、Commit。对相应的同卷、同 File ID 不可变对象读取原字节，检查真实长度、精确 SHA 和关闭。本案预期返回 7 字节，角色为 `POLICY`。可按原 Grant 的批准范围保留这 7 个实际读取字节及附件身份。对 A、B 必须逐案验证实际对象和来源，即使同为 7 字节也不能把另一案的 File ID 或摘要当成该案原件。 [两案独立源身份](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_EARLY_ATTEMPT_REVIEW.md)
- **单次许可状态。** 若要同时报告「名额已消费」，还须验证真实 Handoff 同一 Attempt、独立执行批准和实际 Commit 的绑定。已持久 Handoff 的意义是该案不可重启；它的存在不确定 P 出生次数。旧普通实测中同样的已提交 claim 投影，实际 effect 可能是 0 或 1 次。恢复或调查都须维持同一个已消耗槽。若 Handoff 读取、主体、路径或持久性不可证，保留 `UNKNOWN` 并按原防重复义务停止。 [旧实测 0／1 及实际原文相同](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_CC02_CONSUMPTION_AND_LAUNCH_GAP.json) · [R63 真实 Handoff 与启动关系](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r63/R63_CC02_QUALIFICATION_AND_RECOVERY_PROOF.json:303)
- **完整尝试恢复。** 拿到 Launch Ack 后仍须证明该 P 的实际读回和后续拒绝、EOF、退出；物理存在的 7 字节不能确认这组过程。没有 `launch_ack` 的案，从受准原槽找回的原文可作为保管结果。R63 的 `recover` 作为完整尝试的结果继续 `INCOMPLETE/UNKNOWN`。Approval 在原早拒绝合同下保持独立 `UNREAD`；调查 Policy 不获得其读取许可。 [原 `recover` 及 Policy／Approval 分别判断](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r63/R63_CC02_QUALIFICATION_AND_RECOVERY_PROOF.json:309)

这三项应按实际证据分别登记。外层的终态报告缺失不会撤销先存而已确认的保管事实，也不允许从缺失推定零出生。擦写原消费槽或从未识别的进程实例推回读取都没有授权依据。 [原外层持续在场与失效模型](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SUPERVISOR_APPROVAL_BOUNDARY.md)

## M 的具名前缀费用

沿用当前早拒绝纸面布局中仅 Policy 的 Grant 666、Manifest 397、Commit 258、空 `run_id` 的 Handoff 381、保留的末端失败槽 271 及撤销 17 字节，合计 **1,990**。原承诺的 289 字节 Launch Ack 宽度从 R63 表直接取得。完整三个交接帧为 841、507、251，加两个可核哨兵是 1,601。这些依赖都沿用旧“受信 `ALLOW_PARSE` 可重建读取回执”的条件。这里没有把法定协议、原正文或可恢复性降为只有这些整数。 [早拒绝既有逐项费用](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_EARLY_ATTEMPT_REVIEW.md:28) · [R63 Launch Ack 宽度](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r63/R63_CC02_QUALIFICATION_AND_RECOVERY_PROOF.json:595) · [完整分支 3,880 口径](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_EARLY_SCOPE_RECONSTRUCTION.md)

| 已核可达的记录阶段 | 同案已列 M 预留 | 余 4,096 的份额 |
|---|---:|---:|
| Handoff 已消费。可证后继记录及首帧均未尝试 | 1,990 | 2,106 |
| Launch Ack 已尝试，或其写入确认未知。可证首帧未发 | 2,279 | 1,817 |
| 至首帧完整预算 | 3,120 | 976 |
| 至 `READ_ACK` 帧及其 EOF 哨兵 | 3,628 | 468 |
| 至 `ALLOW_PARSE` 帧及全部两处哨兵 | 3,880 | 216 |

第一行需要**确实可证**未尝试写 Launch Ack，第二行在回执可能已写、但主序列没有未来原帧的情况下仍保留整项 289。没有 Launch Ack 的目录观察只说明没有确认，不能自动套第一行。若实际实现已发首帧后才试图形成持久回执，还要为所有已发前缀支付费用。另一种具名可审时序是先确认 Launch Ack 再发首帧，此时回执写入拒绝能在首帧之前形成可靠切点。这里是充分的时序选择，需按正式范围单独采纳。异常 stderr、外层活进程和停止仍具有自己的预算，不能因为没有事务帧就按零处理。以上失败分支余量只有在切点真实闭合后才成立，启动前仍须覆盖全部允许完成和失败的路径。旧正式证据原样保留。 [原外层先后与真实回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_EARLY_SUPERVISOR_AND_TWO_FILE_APPLICATION.md) · [原 M 授权及失败范围](D:/毕业设计/research_g2_dsat_implementation/2026-11-17_r60/R60_MINIMAL_PATCH_OR_CONTRACT_REQUEST.json:62)

## 丢回执后独立读表与最新整锁开销

按照既有每件只读一次、正文 cap 加一个哨兵的计划，保管恢复读请求为 `667+398+259+8=1,332` 字节。若也要验证 Handoff 已消费状态，再给同物 Handoff `381+1=382`，合计 **1,714**。若同次实际有受信的 271 字节失败回执且需要读，另加 **272**，为 **1,986**。对于缺失 Launch Ack，核固定物理槽存在性和异常属于元数据费用；不把缺失正文、授权和源证明当作已提供，也不从假定回执内容重建 P 身份。所有权限、租约、时钟、长度、FileID、源和 API 调用仍按原调度另计。 [原保管层只读取权与哨兵](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_CLOCK_AND_COMMIT_RECOVERY.md) · [原失败记录宽度](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r63/R63_CC02_QUALIFICATION_AND_RECOVERY_PROOF.json:639)

按同一旧逐案量 `33,134,657`、余额 `419,775`，若新追加读表 1,714 且没有同读可以复用，条件余量为 **418,061**。本轮进入时的活动 `SOURCE_LOCK.json` 为 **808,641** 字节，SHA-256 `30f66b1795d4f4855b4d63bd9e197883f3aa4e1ed2cc86823d6dbf878d79b220`。若等到恢复后再完整额外读取这一版锁并加一哨兵，则单这一读超具名余额 **388,867**；再加上述消费判断读表，共超 **390,581**。这是针对本轮入口版本和旧同案路径的精确费用，不把它当成未来任一批准版本、可签覆盖子清单或完整系统的下界。恢复者仍须用已授权真实来源取得必需的已校验证据；不能只因为整锁复读昂贵就丢掉权源要求。 [旧逐案 R2 等额保留](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_PER_ATTEMPT_RESOURCE_LEDGER.md) · [原重启的全锁预算例](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SUPERVISOR_APPROVAL_BOUNDARY.md)

`CC02_LOST_LAUNCH_ACK_CUSTODY_PREFIX_PRICED_PROCEDURAL_RECOVERY_OPEN`。下一项是用获准主体确立这份窄读表的真实访问证据，保留实际 Grant、Handoff 及源读取，之后按测到的首个失败切点记录 P 及终态。角色审签、两文件实施及两个正式案均继续独立。仅用历史原文表、元数据和普通内存算术，本轮没有读正式原件、创建 Attempt、签发权限、启动任务或修改工程。 [两文件及实际权源状态](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_EARLY_SUPERVISOR_AND_TWO_FILE_APPLICATION.md) · [现有角色审签](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FORMAL_ROLE_BINDING_REQUEST_V1.md)
