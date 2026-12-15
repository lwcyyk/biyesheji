
# CC02 两案 Bootstrap Grant 拟授权范围 V1

状态为 **待审草案**。2026-11-21 收到 `RESEARCHER_USE=APPROVE` 与 `DIRECTORY_OWNER_ROLE=APPROVE`。两项角色决定均绑定原审签单 SHA-256 `1b25ed96603a3aec5938fdc619e970b8242c3c218c274f184116f3939b254f96`。两案使用独立 Grant、Attempt、Manifest、Commit、Handoff 和验收回证。本文件记录后续可审的授权边界。两个 Grant 均未签发、未生效。 [原审签](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FORMAL_ROLE_BINDING_REQUEST_V1.md) · [两项实际决定及只读复核](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FORMAL_ROLE_BINDING_V1_DECISIONS.json) · [R64 阶段与权限合同](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r64/R64_CC02_BOOTSTRAP_GRANT_DRAFT.md)

## 两案的独立对象绑定

两份拟用 Policy 位于 `D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\CC02_EARLY_PRE_WRITER_V1\seed`。本轮只核到两件都在卷 `ea66413a66410931`，均为 7 字节、单硬链接，文件及祖先路径没有重解析点。表中正文 SHA-256 来自已封存的准备证据，实际同句柄正文核验须在取得独立读取授权后进行。 [来源及原封存记录](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_EARLY_ATTEMPT_REVIEW.md) · [本轮物理属性](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FORMAL_ROLE_BINDING_V1_DECISIONS.json)

| 案 | 唯一拟用 Policy | File ID | 既有内容 SHA-256 |
|---|---|---|---|
| CASE_A | `seed\CASE_A.json` | `33451b00000002000000000000000000` | `e313adcae40818c4a48a6f5a32c7ab937365ffb0962282a5bf1a629f8d456b63` |
| CASE_B | `seed\CASE_B.json` | `34451b00000002000000000000000000` | `9d80fd5b8b1e66e0eb1a8f15644749bbdcb6304691b9d3de20aa4010cdac2bc1` |

当前 NTFS 候选保护根为 `D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\CC02_EARLY_ARCHIVE_V1`。根、staging、published、authority 的 File ID 依次为 `cb4d1b00000007000000000000000000`、`df4d1b00000004000000000000000000`、`ec4d1b00000002000000000000000000`、`ed4d1b00000002000000000000000000`。所有者及 S 候选宿主账户为 `小豆子\a1887`，SID `S-1-5-21-3999791725-3004789629-844009965-1001`。四个 DACL 均受保护，当前 `published`、`authority` 为空。该账户已有宽权限，因此两项角色确认及 ACL 读回不能证明同账户其他进程无写权，也不能证明源版本跨阶段连续。正式资格仍须核实际 S 进程、保管写端及 P 的令牌、源与对象访问，暂存发布权、已提交槽独占、恢复者和独立留存处置权分别绑定。 [目录和当前权限](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FORMAL_ROLE_BINDING_V1_DECISIONS.json) · [发布与留存权边界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_STAGING_AND_RETENTION_DELETE_BOUNDARY.md) · [提交者隔离条件](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_COMMIT_WRITER_TOKEN_BOUNDARY.md)

## 拟授权的动作与验收

1. **保管前。** 每案取得独立有效的 Bootstrap Grant 后，核准根、祖先、实际执行主体及恰好一份本案 Policy。使用受准只读柄保留原字节，核卷、File ID、长度和 SHA-256。定长路径最多请求 8 字节且返回须恰为 7 字节。禁止跨案替用、内容截断或仅用摘要替代原文。Approval 保持 `UNREAD`，本案不给 P Approval 路径、正文或句柄。
2. **保管与发布。** 在本案唯一槽内独占写入原件，完整同步、关闭实际可写能力后，按 R63 同卷无覆盖发布，核暂存源与目标的物理同一性、完整正文、同步和实际中间状态。记录受信发布者与真实动作。普通保管、发起、P 及 Worker 遵守 R64 无删除权；若它覆盖暂存改名，须先核准独立发布者。已提交原件仅按独立留存处置票据处理。验证真实持久前缀后再生成 Manifest 和 Commit。Commit 前后的失败均保全已核事实，未知状态不得补跑。
3. **独立执行。** 正式 L 决定须在该案 Commit 真实确认之后取得，绑定确切来源、实际 Commit、有效时间和批准额度。一次 Handoff 耐久消费后才准发起本案 P。保管写端与 P 串行，前一真实进程及写能力须先结清。P 仅获得实际原件独占只读能力及有限控制端点。S 核记录 P 创建返回的同一进程句柄、实际令牌、映像、实读回证、各 EOF、异常及终态。
4. **预 Writer 与独立恢复。** 真正读回本案原字节，经受信 `READ_ACK`、相应 EOF 及耐久确认的 `ALLOW_PARSE` 后按原 `admit` 解析。只接受冻结版第 191 行资源行数分支对应的 `RESOURCE_LIMIT_NOT_APPROVED`，派生行号须用实际 AST 重建。Approval 始终 `UNREAD`，Writer、Job 和后续业务路径均未进入。独立恢复从已确认的本案保护槽实际取得原字节，并与本案 P 所读的同一原件逐字节核对。仅保管成立、原件缺项或过程未知时按事实登记 `INCOMPLETE` 或 `UNKNOWN`。 [R63 原阶段和失败](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r63/R63_CC02_QUALIFICATION_AND_RECOVERY_PROOF.json:289) · [实际拒绝谓词及分层恢复](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_EXACT_PRE_WRITER_REFUSAL_ACCEPTANCE.md)

## 来源、费用与待填字段

| 字段 | 当前可核值或待定值 |
|---|---|
| R62 派生基线 | `D:\毕业设计\auth-lifecycle\tests\test_job_membership_native_qualification.py`，SHA-256 `bdfcd8a6ff0a66536aa6640aa588ed638e3174939c2c91ed5667ce65da2d3d73` |
| CC01 Profile | `R60-A-S128000-C4096-M4096-v1`，SHA-256 `8a9b24926932669336e5a12f6c2e6886784842904646aaf4f7a72bc4ef5f4895` |
| 派生 P、监督者 S、批准后发布的 P 源副本 | 实际文件三个均尚无。其 SHA-256、大小、执行期物理来源与内容连续性均为 `null` 或待定；R62 基线摘要只作基线 |
| 每案运行授权 | 实际签发者、封存发布者、独立留存管理者、恢复权源、确切 `D`字节和 SHA、每案 Attempt ID、时效、撤销槽、实际生效签名、启动批准及最终唯一 argv 均待定 |
| Run ID／Approval | 仅沿用预期早拒绝的 `run_id:null`。本案无 Approval 输入对象及读取权；完整 Native 的 Run ID 和 Approval 门规则按原合同 |
| 资源 | 全局 2 MiB、原 A 包络及 S／C／M 保留；R1–R8 的正式批准值逐项为 `null`。沿用具名 `3,880 + A + U ≤ 4,096` 的条件核算，正式原件、定位、承诺、发布及关闭状态各按实际收费 |
| 已确认角色消息 | 1,150 字节 UTF-8 原消息供角色复核。如果未来合同要求每案 M 保留这一整份原文，单此项就比 216 字节具名余额多 934 字节。实际计费归属须在批准前确定，角色消息不替代每案真实 Grant 或启动权限 |

V3 的 7 字节合成验证只作为保护、关闭、同物发布和回读的历史工程证据，保留原字节和已消费的次数。此次两案须保留正式已发布原件及证据，不能沿用 V3 成功即清理样本的权限。 [既有 V3 验收](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SCOPED_WRITER_V3_ACTUAL_DECISION.md) · [逐案资源底账](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_PER_ATTEMPT_RESOURCE_LEDGER.md) · [M 归集](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_EARLY_SCOPE_RECONSTRUCTION.md)

正式 Grant 文档批准、实际权限配置、工程源码授权、持久化资格、实际 Attempt 绑定、读取权限、运行批准和实际执行当前均为 false。先按独立两文件申请审定源码范围，待取得相应决定并形成实物源后核实际 SHA；再以实际来源、权限和费用办理有效 Grant。 [R64 生效层次](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r64/R64_CC02_BOOTSTRAP_GRANT_DRAFT.md:50) · [两文件实施申请](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_TWO_FILE_IMPLEMENTATION_REQUEST_V1.md)
