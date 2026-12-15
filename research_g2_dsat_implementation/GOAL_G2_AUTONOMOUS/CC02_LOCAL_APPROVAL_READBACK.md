# CC02 批准原件的本地读取与正式权源边界

本轮验证了现有 V3 宿主读取函数从本地完整取回历史用户消息的能力，并重新核对了正式 `authority` 目录的实际物理身份和权限。已保留的 V3 历史原文可以绕开分页回取。正式两案仍缺可核的批准发布端、独立决定记录及实际资源量。 [独立桌面原件证据](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_APPROVAL_ORIGIN_RECHECK.md)

## 1. 已实测本地原文、读取界和拒绝行为

将上一轮从桌面读取并回核的 V3 用户消息逐字节保存到研究证据目录。原文 **988 字节**，SHA-256 `7730c4ecdc6ec2238517cb929e7457a09383e773386d56f252513fd3e8e9f41b`。原文本仅含该次的两个批准问项及答复，没有其他会话页。保存后独立读取并核验哈希。此文件用于历史审计，未写入正式 `authority` 根。 [V3 原用户消息](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_V3_HISTORICAL_USER_MESSAGE.raw.txt)

从已锁定的 V3 执行源只提取 `checked_bytes`、`pinned_bytes` 及其三个基础辅助函数。对同一历史原文，用实际未缓冲文件流并记录调用量。整个 V3 宿主和目标模块均未启动。 [被复用的读取函数](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RETAINED_PROFILE_SCOPED_WRITER_V3_EXECUTION_SOURCE.py.txt:48)

| 入口及条件 | 实际观察 |
|---|---|
| `pinned_bytes` 允许 988 字节，来源和摘要一致 | 一次 `lstat`、一次打开、一次请求 **989** 字节，实际返回 **988** 字节，一次关闭。字节及 SHA 均与桌面证据一致。 |
| `pinned_bytes` 宽度上限 987，登记对象为 988 字节 | 在查对象或打开前拒绝。 |
| `checked_bytes` 宽度上限 987，实际 988 字节 | 一次 `lstat` 后拒绝，正文读取和打开均为零。 |
| 宽度合格、登记 SHA 不同 | 同样一次有界读取并关闭，随后拒绝来源不一致。 |

测得的是受控内容读取请求上界，Windows 隐式 I/O 和整个启动时间仍独立计量。上述函数从 `lstat` 判定后另按路径打开，核对返回长度和内容哈希；它并未从已打开文件句柄核定卷号与 File ID，也未认证原件的发布者。具有相同全文的不同对象仍需要独立物理身份条件。正式接线可引用原来的同对象只读交接证据。 [同内容异对象对照](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_CC02_READ_HANDLE_HANDOFF.json)

## 2. 实际 authority 目录

对 `CC02_EARLY_ARCHIVE_V1\authority` 只读取得 Windows 属性柄，句柄实际返回卷号 `ea66413a66410931` 和 File ID `ed4d1b00000002000000000000000000`，二者与空目录验收一致。另以 `Get-Acl` 回读保护 DACL，所有者为已知普通账户。三项独立 ACE 为 SYSTEM FullControl、该账户 FullControl、OWNER RIGHTS ReadPermissions，均无继承。仅枚举名称，当前目录中条目数为 **0**。此轮没有修改保护目录或生成正式权源记录。 [原空目录验收和已核令牌证据](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_EARLY_ARCHIVE_NAMESPACE_PREPARATION_RESULT.json)

目录和文件读取条件可分别验证。ACL 约束哪些进程能发表记录，内容仍须由经核定的具体角色作出真实决定并绑定到对应范围。V3 已证的目录职责仅覆盖其指定合成物。R64 还要求保留研究者用途决定、实际目录和系统权限确认，以及 Commit 后的独立执行决定。即使两类主体最终由同一人承担，相关事实仍须分别落证。一个根上的普通账户全权不提供这些批准事件。 [R64 独立权源与具体责任](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r64/R64_CC02_BOOTSTRAP_GRANT_DRAFT.md:19)

## 3. 正式容量裁决

上一轮的 3,880 字节预留包含原交接帧、两项 EOF 观察字节和固定撤销等已证项目。其余每案 M 预算为 216 字节。在该口径下，把 V3 历史原消息原样带入即为 **4,868 字节**，尚未计消息定位。历史本地读取与正式每案存储资格因此应分别计量。 [原费用前提](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_EARLY_SCOPE_RECONSTRUCTION.md:29)

对已有 canonical JSON 方法，只计实际授权范围摘要和明确决定的最小候选表示，例如固定值 `decision:"APPROVE"` 与 `scope_sha256`，单份为 **105 字节**。若两个这样的真实原件都能分别由已核主体发布，且其他实际权源无需在本案另存，则预留 **4,090 字节**，余 **6**。若三类义务分别需要上述独立原件，合计 **4,195 字节**。把用途及目录两项肯定内容放入一份普通 JSON，以 `researcher:true`、`owner:true` 和单独的 `scope_sha256` 表示是 115 字节，再加 105 字节的执行批准，共 **4,100 字节**。这些是公开字段的尺寸对照，未假设将布尔值或受保护文件名直接当作真实决定。

因此，每个实际批准源都要先落实哪些原件会成为该 Attempt 自身的 M 内容。若复用在独立受信源中已经存留的身份职责或原始审签记录，仍须得到 CC01 对该费用归属的明确依据，并证明可有限取回及核验，不能仅凭移动路径免计。若新记录承担原件角色，来源证明不能只保存在尚未验证的提取结果中。 

下一项把 R64 三类责任分别映射到真实可取回的原件、受信发布角色和原件所承担的 M 费用。达到总计 216 字节的条件后才形成正式审签范围。若三份原件确须在本案同时保留，现预算要求重新分配表示或开销，继续以原 CC01 上限判定。正式 Grant、原件保管恢复、Job 与回归资格仍待验收。本轮未读取正式 Policy/Approval 正文、修改工程源码或启动目标。
