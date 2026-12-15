# CC02 两案来源表复用与当案批准绑定

已有两案来源表可作为一个候选的固定历史控制输入。单次无缓冲回读实际请求 **19,578 字节**、返回 **19,577 字节**，摘要与入口活动锁一致，文件句柄前后元数据一致。若经合格发布者批准，恢复端可从该表读取当案已定位条目，无需为每案另存一份清单。本轮核算既有文件原样回读的费用，并给出借原批准范围认证该表的充分条件。当前文件只有研究来源的保全证据。 [已存表及历史条目](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_NARROW_RECOVERY_SOURCE_REFERENCES.json) · [单案定点与原账](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_NARROW_RECOVERY_SOURCE_AUDIT.md)

## 来源表如何进入已经需要的批准范围

用 `T` 表示上面的现存文件，完整 SHA-256 为 `28d36e9f2c34cf2f6865da38f9c36805fb77fe93b482e10abf28f535c64ec585`。只从 T 的 `range_references` 提取已核的两项历史记录。T 的研究状态和空的 `current_evidence` 不提供任何真实事件。D 仍是原方案中由有权主体冻结的共同合同。若实际审批采纳此路，D 应固定 T 的路径、长度、摘要、用途、读取者和允许的条目分支，同时保留原合同要求的角色、权限、运行时、资源和时效。恢复端须先从独立、受信的有界入口取得 D 的候选字节以及实际原始决定。历史 T 不指定这两个入口。 [原 D 及授权范围重建](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_EARLY_SCOPE_RECONSTRUCTION.md) · [审批原件的范围与时点](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_APPROVAL_ORIGINALS_CAPACITY_AND_AUTHORITY.md)

1. **承诺和选择。** 冻结 D 后，以其完整摘要形成原规定的 U、O 范围，分别绑定实际 Grant 限定的用途及物理目录。两份候选 Policy 路径在已核根下各自唯一。审批和读原件前，以事先获准的路径规则将 Grant 的确切 `policy_path` 关联到 T 的唯一案，并以该案预期卷号、File ID 和长度检查打开对象。实际输入读取仍以正式 Grant 授权为前提。正式读回后校验完整摘要。恢复时另核 Manifest 中的源身份、原长和内容摘要也与所选案相符，由 Commit 原有摘要绑定实际 Grant 和 Manifest。路径选择冲突、重复、错案、身份不符或缺授权均保留失败证据并停止有关操作。 [两案的实际路径与 File ID](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FORMAL_ROLE_BINDING_REQUEST_V1.md) · [R63 记录字段](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r63/R63_CC02_QUALIFICATION_AND_RECOVERY_PROOF.json:482)
2. **冷恢复时的完整性。** 对候选 D 重新计算完整摘要，重建原真实 U/O 范围，并按实际权源核验原始决定。假设规范表示保留每个被承诺字段，且 SHA-256 保持所需的抗碰撞性质，替换 D 会改变承诺范围，替换 T 会改变 D 钉住的完整表摘要。保持表文件而换用另一案的条目，会在选案和 Commit 核对处失败。可在验明 D 前读取事先批准的控制输入和决定证据槽，其存在本身无权打开 Policy 或 Approval 原件。D 的获取仍要有真实有界的定位与批准，范围摘要无法还原 D。 [原件的权源限制](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_DESKTOP_ACTUAL_ORIGIN_AND_LOCATOR_BOUNDARY.md)
3. **执行批准的先后。** 如需认定消费，再从 D、Grant、Manifest 和已确认的 Commit 重建实际独立 L 的范围，校验原始 L 并检查耐久 Handoff 的 `launch_approval_sha256`。L 必须实际在 Commit 确认后取得。D 在 U/O 之前冻结，保持无后继批准或 Handoff 字段。如果 D 钉住实际 S/P 文件摘要，S/P 源字节也不能回头嵌入 D 的最终摘要作为自己的构建前提。该条件下的读表遵循原有批准时序。当前恢复权限、撤销、时钟和真实签发槽仍各自验明。 [原独立批准和消费顺序](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r63/R63_CC02_QUALIFICATION_AND_RECOVERY_PROOF.json:295)

这个绑定利用已有批准范围摘要和既有文件的完整字节。无需改变 `Grant.source_sha256`、`profile_sha256` 或 Handoff 的任何字段语义，也无需为两案增加标签字段。若 D 只能从未经核定的可变路径取得，或者 U/O 的真实原件与 D 的版本无法一致重建，零重复引用条件即不成立。旧 V3 审批仍只对历史合成样本有效。

## R2 按现存文件实测计费

每案仍使用此前定点方案的 **139,403 字节**历史回读，其中仅向准备回证请求当案的 1,260 字节。将原纸面 **2,832** 字节的单案清单读取改为现存 T 的完整 **19,578** 字节请求，增加 **16,746 字节**。基数为 **33,134,657**，候选逐案上限 **33,554,432**。该比较保守计入上述附加请求，无已支付读取抵扣。

| 需核验的正式记录 | 原具名请求 | 共用 T 的追加请求 | 逐案总量 | 余量 |
|---|---:|---:|---:|---:|
| 只核保管 | 1,332 | 160,313 | 33,294,970 | 259,462 |
| 保管及 Handoff 消费 | 1,714 | 160,695 | 33,295,352 | 259,080 |
| 再核当案具名失败回执 | 1,986 | 160,967 | 33,295,624 | 258,808 |

表中仍需另付候选 D 的真实有界读取、权限与原始决定核验、实时钟与撤销、实际恢复源码与加载、文件保护及收尾。若取 T 之前仍须另读本轮入口整份活动锁，保管与消费分支至少要再付 **814,569 字节**，超出该具名余量 **555,489 字节**。按本文冷恢复路径，须从独立认证的固定 D 取得 T 的承诺，避免额外回读这份活动整锁。 [前置整锁读取](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SOURCE_CONTROL_READ_BUDGET.md) · [前缀原记录账](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_LOST_LAUNCH_ACK_RECOVERY_PREFIX.md)

## M 余量及收费边界

`M = 3880 + A + U`。以下只比较具名表示的增量。已有共同 D 或 T 中，凡承载未来某案独有的新授权、定位或包装内容，仍按该案的 U 计。新增副本、控制读取与留存另进实际 A 包络、全局及 R1–R8 账。已存在的历史 T 通过独立、有权的 D 获取，且无需创建或保留新增当案引用内容时，**仅 T 的绑定**带来的单案 M 新增为零。该结论限于把事先存在的历史表作为共用控制来源的合同，未主张 D、真实决定及授权元数据整体免计。 [CC01 的逐案聚合要求](D:/毕业设计/research_g2_dsat_implementation/2026-11-17_r60/R60_MINIMAL_PATCH_OR_CONTRACT_REQUEST.json:62)

| 原具名批准、时点及定位预算 A | 复用既有批准范围的剩余 M | 另存裸 32 字节摘要后的剩余 M | 另存 Base64url JSON 摘要字段后的剩余 M |
|---|---:|---:|---:|
| 182 | 34 | 2 | 超 34 |
| 202 | 14 | 超 18 | 超 54 |
| 212 | 4 | 超 28 | 超 64 |

在原本非空的紧凑 JSON 对象中，新增名为 `source_table_sha256` 的字段，未填充 Base64url 值实际净增 **68** 字节，十六进制值净增 **89** 字节。裸摘要一栏只按 32 字节计算，实际槽身份和包装继续收费。由于 212 和 202 布局下连独立裸摘要本身也超额，直接叠加新字段可以排除；182 的裸摘要路径只余 2 字节，无法给未定的定位和封装提供容量证明。 [182／202 的原观察口径](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_DESKTOP_ACTUAL_ORIGIN_AND_LOCATOR_BOUNDARY.md) · [212 的原容量条件](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_APPROVAL_ORIGINALS_CAPACITY_AND_AUTHORITY.md)

当前证据支持 `CONDITIONAL_SOURCE_TABLE_REUSE_WITH_EXISTING_SCOPE_BINDING`。集中审批、角色确认和工程范围记录保持原状。下一项使用现有 V1 角色审签确认实际职责，再由合格发布者在 D 中独立确认 T 的允许位置及版本，并给出 D 与真实 U/O/L 的有界入口和最终逐案费用。本轮只回读已锁的研究来源并做内存序列化计量。两案种子和正式 Approval 正文未读，正式恢复、Native Job 和回归为 NOT_RUN。 [现有角色审签](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FORMAL_ROLE_BINDING_REQUEST_V1.md)
