# CC02 两案正式角色绑定审签 V1

**待真实决定。** 请选择本申请的两项职责确认。该确认适用于 CASE_A、CASE_B 的合成预 Writer 恢复。两个批准项分别生效于用途及角色记录层。正式 Bootstrap Grant、工程实施、原件读取、资源额度和运行继续按原合同取得各自决定。 [目标的独立审批要求](<C:/Users/a1887/.codex/attachments/3d3e6ecc-df84-4e7b-aa61-76dec92701c9/pasted-text-1.txt:546>) · [R64 的职责依据](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r64/R64_CC02_BOOTSTRAP_GRANT_DRAFT.md:19)

## 决定项

| 决定项 | 授权对象、用途与现状 | 批准后可引用的事实 | 应答主体、风险和撤回 |
|---|---|---|---|
| `RESEARCHER_USE` | 由研究者确认两份具名合成对象是后续两案的唯一拟选 Policy，并同意由本项目 Codex 操作者从当前会话的实际用户消息如实保留本审签回复，供独立复核。当前该确认是 `UNDECIDED`。 | 可把这两份对象与研究者的角色级用途确认加入后继正式 Grant 草案。每案真实读取、原件提交及启动仍以该案实际批准为准。 | 由研究者回答。误选时重新提交拟选对象或明确撤回；先前证据按历史原文保留。 |
| `DIRECTORY_OWNER_ROLE` | 由实际权限管理方确认当前普通 Windows 所有者账户 `小豆子\a1887`、SID `S-1-5-21-3999791725-3004789629-844009965-1001`，作为该保护根的目录职责方及未来 S 的宿主账户候选。该决定只登记职责，不配置权限。目前目录所有权已实查，实际管理方在此版本的职责确认为 `UNDECIDED`。 | 可在后继申请中引用上述主体对具名根的负责关系。未来 S 须按其确切程序、令牌、读写界面及独立交接验收，其角色不能从账户所有权推得。 | 由对该 Windows 目录具有真实授权职责者回答。研究者若同时承担此职责，应分别明确回复。若由他人管理，保留此项待决。撤回后停止以此职责确认发起新的流程。 |

每项可选 `APPROVE`、`REJECT` 或 `REQUEST_REVISION`。请在实际回复中引用本文件的 SHA-256，并分别写出 `RESEARCHER_USE=<决定>` 和 `DIRECTORY_OWNER_ROLE=<决定>`。确认第二项时，请明确自己以该 Windows 目录实际权限管理方的身份作答；如需修订，可以只说明角色或对象的非秘密信息。两项答复当前均为空。真实回复按其原文和实际来源核对，不从已存在的 V3 个别批准或文件权限推断。 [V3 历史回复及范围](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_APPROVAL_ORIGIN_RECHECK.md) · [当前审批包](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/HUMAN_APPROVAL_BUNDLE.json)

## 作用对象

保护根为 `D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\CC02_EARLY_ARCHIVE_V1`，卷序列号 `ea66413a66410931`。本轮以文件属性只读复核四个目录的卷号、File ID 与非重解析状态。四处均使用保护 DACL，所有者为上述主体。Windows `SYSTEM` 与该账户各具 FullControl，`OWNER RIGHTS` 仅 ReadPermissions。仅根和 `published` 对已核留存 AppContainer 的 SID 增加目录限定读取属性与执行／遍历相关范围。`authority`、`published` 各 0 项。旧 `staging` 对象按既有合同保留。 [原保护根、访问与文件身份](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_GRANT_SOURCE_READINESS.md)

| 保护对象 | File ID | 未来审批待覆盖的责任 |
|---|---|---|
| 保护根 | `cb4d1b00000007000000000000000000` | 独立核版本、角色、真实权限及底层 File ID。 |
| `staging` | `df4d1b00000004000000000000000000` | 使用新的确认自有对象收存获准原件，核实际持久化和全部写端终结。 |
| `published` | `ec4d1b00000002000000000000000000` | 唯一发布、同身份读回和持续只读交接。 |
| `authority` | `ed4d1b00000002000000000000000000` | 保留真实经核定授权、Commit 和一次消费证据。 |

两个种子位于 `D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\CC02_EARLY_PRE_WRITER_V1\seed`。本轮仅核物理身份、大小、硬链接数与父路径重解析标志。两者均为同卷、7 字节、一个硬链接、无重解析。摘要取自此前封存记录。 [种子既有固定摘要和保护路径](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_EARLY_ATTEMPT_REVIEW.md)

| 拟选对象 | File ID | 原有 SHA-256 |
|---|---|---|
| `CASE_A.json` | `33451b00000002000000000000000000` | `e313adcae40818c4a48a6f5a32c7ab937365ffb0962282a5bf1a629f8d456b63` |
| `CASE_B.json` | `34451b00000002000000000000000000` | `9d80fd5b8b1e66e0eb1a8f15644749bbdcb6304691b9d3de20aa4010cdac2bc1` |

源基线为 `D:\毕业设计\auth-lifecycle\tests\test_job_membership_native_qualification.py`，SHA-256 `bdfcd8a6ff0a66536aa6640aa588ed638e3174939c2c91ed5667ce65da2d3d73`。CC01 为 `R60-A-S128000-C4096-M4096-v1`，SHA-256 `8a9b24926932669336e5a12f6c2e6886784842904646aaf4f7a72bc4ef5f4895`。两案都只能在 `admit` 的原八类资源行数检查处取得预期早拒绝。两案 Approval 均 `UNREAD`，提供给 P 的范围内不含 Approval 正文或句柄。未来两案各用独立 Attempt 与后继生效决定。 [冻结源的原拒绝点](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:182) · [当前两文件草案](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_EARLY_SUPERVISOR_AND_TWO_FILE_APPLICATION.md)

## 从本次确认到正式生效

1. **当前实际确认。** 在当前受信交互中获取两条分别表达的角色确认，记录实际回复及来源。普通会话日志只支撑原文与定位复核，审批者身份及目录职责仍须分别与实际会话主体和 Windows 权限证据核对。局部角色绑定没有实际保管权限或启动效力。 [桌面消息及日志边界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_DESKTOP_ACTUAL_ORIGIN_AND_LOCATOR_BOUNDARY.md)
2. **源文件接线前。** 后继文档层审签锁当前 R62 基线 SHA、具体早拒绝范围和实际角色，并依原任务 B 取得独立的两文件实施许可。可以审定还未生效的适用范围和准备职责。尚未产出的派生源摘要保留待计算，不以原基线 SHA 冒充派生文件 SHA。 [R64 独立生效层次](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r64/R64_CC02_BOOTSTRAP_GRANT_DRAFT.md:50) · [两文件静态边界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_TWO_FILE_STATIC_REVIEW.json)
3. **原件读取前。** 制作、独立复核并冻结经过实际许可的派生 P、S 和源副本，按实际原件、实际保护根和真实主体冻结两案的运行时 Grant，签定唯一 Attempt、时间域、期限、资源与证据边界。R64 要求源变化后重新核对资格，因此最终运行时 Grant 使用实际源。批准原件和新增来源材料如归属于本案，按 CC01 和 R1–R8 实际计费。 [R64 源与权源变化](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r64/R64_CC02_BOOTSTRAP_GRANT_DRAFT.md:40) · [原件与来源预算](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_APPROVAL_ORIGINALS_CAPACITY_AND_AUTHORITY.md)
4. **独立启动前。** S 作为经核定的宿主候选，仅在实际 Commit 持久化后，认证新的 L 启动决定。S 记录同域收件时点与完整原文，耐久消费一次，且通过创建返回的同一进程句柄验证实际 P 出生与终结。入口、真实接收方、端到端提交、实际资源和退出另行验收。 [R63 原接入时序](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r63/R63_CC02_QUALIFICATION_AND_RECOVERY_PROOF.json:289) · [S 的实际职责和未来源](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_EARLY_SUPERVISOR_AND_TWO_FILE_APPLICATION.md)

若将「写出派生源前要有角色和方案的审签」与「第一次审签必须使用写出后才得到的派生源 SHA」当作同一前置条件，就会得到 `审签 → 派生源 → SHA → 审签` 的循环。R64 明确区分文档批准和运行授权。按以上作用域，先审定设计范围与已知基线，最后用实际源另行批准有效的每案 Grant。两份决定的原件按各自用途保留，任何后续变量都不回写进先前批准，也不通过改历史 Commit 续权。 [原 R64 生效字段](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r64/R64_CC02_BOOTSTRAP_GRANT_DRAFT.md:50) · [Commit 和 Grant 的不可重绑](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_CLOCK_AND_COMMIT_RECOVERY.md)

此审签的两项真实答复一经取得即可分别登记。正式 Bootstrap Grant、工程、实际 Policy/Approval 读取、发布／消费、资源、原生 Job 和回归现在都保持其既定待决状态。当前没有更改目录 ACL、历史源或工程文件，没有创建 Attempt、批准记录或启动进程。
