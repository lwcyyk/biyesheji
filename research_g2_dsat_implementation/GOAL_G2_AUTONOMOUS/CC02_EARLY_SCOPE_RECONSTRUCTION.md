# CC02 早拒绝两案的授权范围重建

复核了 CASE_A 与 CASE_B 的审批依赖和已有记录。R63 已允许早拒绝尝试在 Handoff 中记录 `run_id:null`。这样每案可省 62 字节。若采用紧凑批准对象并加一条真实决定证据摘要，M 的条件上界为 **4,092 字节**。该数字包含链接，正式审批原件和共用合同的可获取性仍须证明并按实际范围计费。两个案例继续以不同的 Attempt、原件 File ID 和内容摘要区分。 [前一轮对象绑定与费用](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_EARLY_ATTEMPT_REVIEW.md)

## 1. 现有 Run ID 规则

R63 允许关联的 64 个小写十六进制字符或 JSON `null`。冻结 R62 在 `entered_main` 先调用 `admit`，其后才检查 `run_id`。两案的 Policy 缺少资源行，按既有已封存描述在 `admit` 的资源行数检查处拒绝，发生在 Approval、`run_id`、Writer 和 Job 之前。前提是实际执行满足两案限定的读取与解析合同。遇到意外越过限定拒绝点时，派生早拒绝入口须在 Approval 前停止。由同一公式可知已有 Handoff 记录从 443 减为 381 字节；身份依旧由各案真实 Attempt、授权、Commit、启动回证和读取回证绑定。完整 Native 分支继续要求原有 Run ID。 [R63 字段域](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r63/R63_CC02_QUALIFICATION_AND_RECOVERY_PROOF.json:287) · [资源检查](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:182) · [独立 Run ID 门](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1276)

## 2. 实际批准范围的重建

`D` 为经批准版本的共同范围，`G`、`N`、`C` 分别为本案已核 Grant、原件 Manifest 和 Commit。共同范围由选定版本提供，包含发布、权限、资源、证据和失败语义。每案在产生执行批准之前，从 `D,G,N,C` 生成待批范围。Policy 本身仍保持原字节。用户决定只绑定此时已经确定的范围。未来创建的 PID、创建时刻和真实读取回执只参与事后核对。 [R64 独立权源及原件阶段](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r64/R64_CC02_BOOTSTRAP_GRANT_DRAFT.md)

| 字段及判定 | 可重建的来源 | 当前核定 |
|---|---|---|
| 原件、用途、仅 P、时点及一次发起 | `G` 的 Attempt 与权限，`N` 的两个对象身份与原字节摘要，`C` 的 Grant/Manifest 绑定，加 `D` 的允许阶段与次数 | 两个种子及保护根证据已封存，实际 Grant、Commit 与待批范围尚无 |
| 签发、保管、发起、恢复和清理职责 | `G` 的角色标识、受保护根身份及 `D` 的已核实 SID、程序、目录职责映射 | 目录控制与 V3 合成证据可引用。正式两案的发布身份及实际研究者决定仍待绑定 |
| 时间域、有效期和撤销 | `G` 的起止数值，`D` 声明的真实时钟域及按 Attempt 限定的撤销槽 | 两个整数本身无法辨认签发时的系统启动域。该事实当前缺失；早期同源观测不能替代正式绑定 |
| 启动来源、参数、句柄和前缀证据 | `G.source_sha256`、`D` 中准确的外层及运行时来源与参数规则。出生后根据实际进程和句柄核实 | R62 基线和准备运行时有证据，两个派生文件未创建，未冻结其最终源码摘要 |
| R1–R8 与原诊断的接收及退出 | `D` 保存可审核的每项正式量值、明确的终结行为和无自动重试 | 现账八项批准值全为 null，程序和版本摘要无法推出这些量值 |

给定真实 `D,G,N,C`，应按固定 canonical JSON 和上述来源生成同一份待批字节。现有驱动及 CC01 Profile 的摘要不能唯一选择 `D`。例如保持两者及全部 Grant 字段相同，分别指定不同正数作为精确 R2 许可，就会得到不同的待批范围。两种数值只作为纸面区分，当前批准值仍为空。若存在多个合法版本，需从可核的共同范围来源取得批准所绑定的确切版本。运行时不能从可变的“最新版本”推导旧决定。共同版本的定位、留存与读取成本继续计费。 [状态与资源记录](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/GOAL_STATE.json)

合法顺序是 Bootstrap 目的及权限决定 → Grant → Policy 保管和 Commit → 执行范围 → 独立执行决定 → 一次性 Handoff → 进程出生及读取证据。若待批范围散列引用随后才产生的决定原件，或引用包含该决定摘要的 Handoff 整体，前置审批产生循环。可在审议中引用已知的候选 Attempt 与其已提交对象，再由 Handoff 向前绑定执行决定。Bootstrap 权限决定和单次执行决定各有来源。保存其中一项摘要无法证明另一项独立决定已作出。 [R63 Handoff 的独立执行权源](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r63/R63_CC02_QUALIFICATION_AND_RECOVERY_PROOF.json:300)

## 3. 实际决定证据的两种计费

上一轮 4,072 字节包括 130 字节的紧凑批准对象和 17 字节的固定撤销内容。将 Handoff 的 `run_id` 改为 `null` 后为 4,010 字节，还余 86。向 130 字节对象加入 `event_sha256` 与 64 个十六进制字符后，该对象实为 212 字节，增加 82，得到 **4,092 字节**，余 **4 字节**。摘要绑定一份可独立核实的真实决定证据；没有授权根、消息来源或取回和核对证据的过程时，摘要不完成审批验证。两种授权用途可分别由已确认的 Grant 和 Handoff 引用各自真实记录；若仍需落地额外引用，每一份都要记账。 

另可直接沿用 R63 的 `Handoff.launch_approval_sha256` 绑定已验证的独立执行批准原件，省去额外 212 字节投影。该形式要求启动方确实取得原件，核对真实权源、独立决定、精确待批范围、次数和撤销。原件的可信留存根、身份查找和读取要可复核。扣除投影后为 **3,880 字节**，仍含三帧、两哨兵、保留的失败回执及固定撤销内容。完整 M 公式为 `3880 + A + U ≤ 4096`，其中 A 为需要计入 M 的实际决定原件字节，U 为所有未合计的每案授权、定位及包装字节。若 A 与 U 都需另行落地，合计最多 **216 字节**。此式沿用先前由可信持久许可重建读取回执的前提。放入共享文件的每案内容仍计费用；若使用既有外部正式原件且只需引用，须先证明其资格、取回和不重复计费的合同依据。 [R63 现有 Handoff 字段定义](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r63/R63_CC02_QUALIFICATION_AND_RECOVERY_PROOF.json:572) · [CC01 M 范围](D:/毕业设计/research_g2_dsat_implementation/2026-11-17_r60/R60_MINIMAL_PATCH_OR_CONTRACT_REQUEST.json:62)

用已实际发生的 V3 双答复作表示对照，仅保留两条真实消息定位和答复字段，按既定 ASCII canonical JSON 共 **386 字节**，改用紧凑 UTF-8 仍有 **311 字节**。两者都超过 216 字节，尚未纳入审批范围、角色和来源校验。该事实排除把这份现成的四字段证据表示逐字复制到 216 字节余量中。它并未证明未来所有合格原件的大小，也不把 V3 审批转给两案。 [V3 两项实际答复](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SCOPED_WRITER_V3_ACTUAL_DECISION.md) · [原答复定位记录](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/GOAL_STATE.json)

## 4. 当前裁决

优先采用 R63 已有的 Handoff 批准摘要，以原件为权源，避免新增文件中的重复投影。下一项先确立两项独立决定的实际权源记录及其定位和计费，再以 **216 字节上限**检查每案新增持久内容。如果必须沿用较宽的已实证表示且无法复用合格原件，原布局需重算，保留现有 CC01 上限。无论采用哪种表示，实际源码、已批准资源、时间域和端到端恢复证据仍是正式签发与运行的独立条件。此轮仅核读元数据和纸面算式，未读取种子、创建正式 Grant 或 Attempt、改源码或启动目标。
