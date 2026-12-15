# CC02 共同合同、实际发布见证与 Commit 的容量边界

**共同合同 D 能认证获准发布者的职责。原 `raw_commit_v1` 只记录 Attempt、原件角色及 Grant 和 Manifest 摘要。** 用 R63 最大宽度样例重算，Policy 侧 Commit 为 **258 字节**。保持这些字段相同，只改变实际发布者，两条纸面记录的 Commit 会逐字节一致。这个核验说明，提交前的权限授予与实际发布事实须分别取证。 [原 Commit 字段](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r63/R63_CC02_QUALIFICATION_AND_RECOVERY_PROOF.json:551) · [原共同合同绑定](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RECOVERY_SOURCE_TABLE_SCOPE_BINDING.md)

## 同一记录对应不同发布历史的反例

取一个真实待案，固定授权范围 D、Grant G、原件与提交后的物理对象身份、长度和摘要。纸面历史甲中，D 指定的发布者完成了原暂存对象的无覆盖发布。纸面历史乙中，同一暂存对象由另一个能够完成该操作的主体发布。若提交者只按最终文件对象、身份、内容、Grant 和 Manifest 生成 C，二者的 C 字节、摘要和最终文件读回均相同。即使验收者取得原批准原件且完全验证 D，这些证据仍没有区分两个实际动作的字段。这个反例只针对所列记录投影，未在真实 Archive 或工程中制造第二条历史。 [R63 同物原件与 Manifest](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r63/R63_CC02_QUALIFICATION_AND_RECOVERY_PROOF.json:524) · [R64 独立权限与实际结果](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r64/R64_CC02_BOOTSTRAP_GRANT_DRAFT.md:19)

## 保持原 Commit 字节的充分条件

若正式合同接受由合格提交者立证，可保持原 `raw_commit_v1` 的字节布局。但以下条件必须共同成立。

1. **前置授权绑定。** D 在 U/O 前冻结，写明可独立验明的发布者及留存管理者、各自有效安全上下文、可操作的根及阶段。真实 U/O 决定承诺同一 D 及 G 的确切版本。普通保管权限与实际改名权按 R64 审签分别核定。 [原 U/O/L 定义](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_APPROVAL_ORIGINALS_CAPACITY_AND_AUTHORITY.md)
2. **实际操作见证。** 只有经核定的提交者能在真实受保护槽中排他发布有效 Commit。其确切来源及真实控制路径要证明，每个 C 写入前都实际核验所授权的发布者、当次对象、无覆盖动作及实际返回、源与目的地状态、写及删除能力关闭、原件完整回读和存储确认。若由另一个进程承担改名，提交者须有实际绑定到该进程和实际对象的可信证据，不能只看最后一个文件名。 [原按柄发布边界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_NO_REPLACE_PUBLICATION_AUTHORITY_AND_COST.md)
3. **冷恢复。** 恢复端独立核对 D/G、角色、Attempt 的唯一槽、实际提交者权源及 C 的防覆盖、防回滚条件，核原件及其实际身份。只有当提交者的受信程序、排他入口和必要前缀已经合格时，C 才能承载「此合格程序核验过实际发布」的判断。需要逐条独立回放的真实操作原件仍须按实际合同保存，不能从 C 的存在恢复其字节。 [原恢复等价和证据条件](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r63/R63_CC02_QUALIFICATION_AND_RECOVERY_PROOF.json:320)

该充分性没有要求改写原 C。证明是按真实写入点推导，任何一条可被正式接收的 C 都来自唯一合格提交者，而且其创建只能发生在实际核验完成之后。因此 C 的存在与真实资格共同支撑发布先于提交。若路径、主体或前序回证不明，保留已验证事实和原失败，完整恢复仍为 `INCOMPLETE` 或 `UNKNOWN`。现有 `authority` 描述符向普通所有者授予新增对象和改 DACL，相同有效令牌的进程可得到相同许可。当前证据不足以排除某个其他同权限进程创建该槽，不能把上述充分性登记为正式已证。 [实际 Archive 权限](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_STAGING_AND_RETENTION_DELETE_BOUNDARY.md)

## 实际事件和批准的顺序

令 E 为已经独立核验的当次发布事件。为保护 Commit 前缀，E 应绑定已存在的 D/G、Attempt、对象与真实发布结果，不能反向要求后来才生成的 C。U/O 是事前权源，也不能引用未来 E。若把 E 的承诺纳入 Commit 后的 L 候选范围，则 L 可以绑定现有 D、G、C 和真实 E，而不改变既有紧凑 L 答复中 43 字节的范围摘要宽度。这样仍需保留可取回、能验来源的 E 并按真实对象和费用入账。L 对 E 的后置承诺也覆盖不了「发布已做、Commit 或 L 尚未取得」的前缀。在该前缀只登记当时已独立确认的保管或动作事实，不用后置批准补签已有未知。 [R63 Commit 后才可消费 Handoff](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r63/R63_CC02_QUALIFICATION_AND_RECOVERY_PROOF.json:302) · [紧凑 L 原件前提](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_APPROVAL_ORIGINALS_CAPACITY_AND_AUTHORITY.md)

## 每案容量裁决

保留早拒绝候选 `3,880+212=4,092`，只余 **4 字节**。从原 `raw_commit_v1` 的排序紧凑 ASCII JSON 加 LF 直接复算，若另附一个完整的 `publish_ack_sha256` 引用，下表是只付引用的差额。还没计独立的事件原件、查找、权限和同步。

| 引用表示 | 追加字节 | 相对 4 字节余量 |
|---|---:|---:|
| JSON 中的十六进制 SHA-256 | 88 | 超 84 |
| JSON 中的无填充 Base64url | 67 | 超 63 |
| 对照的二进制全文摘要，暂不计任何外壳 | 32 | 超 28 |

因此，保留这套具名预留时，追加完整事件摘要不能直接落入同一 M。将角色写入已批准的 D 可以避免重复角色声明，事件原件和本案控制元数据仍按所涉 CC01/CC02 实际字节收费。若正式验收拒绝以合格提交者加已核前缀承载真实发布证明，就需重证既有布局或重新核定实际的同案事件证据费用。这里没有把 4 字节当成任何可能证据表示的信息论下界。 [原逐案 M 预算](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_EARLY_SCOPE_RECONSTRUCTION.md) · [CC01 费用范围](D:/毕业设计/research_g2_dsat_implementation/2026-11-17_r60/R60_MINIMAL_PATCH_OR_CONTRACT_REQUEST.json:62)

**下一项**按现有角色审签落定真实目录职责及独立发布者，核定排他 Commit 槽的实际权源。随后才能决定保留原 C 的见证路线是否符合正式原件保留和独立回放要求。本轮只做字段、次序和容量推导，无正式授权、源码、ACL 改动，未读取真实原件或运行目标。 [两案现有审签](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FORMAL_ROLE_BINDING_REQUEST_V1.md)
