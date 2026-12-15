# CC02 两案 Windows 宿主资格核对 V1

宿主实施当前为 **UNKNOWN，尚未达到表决条件**。研究者的 `CC02_WINDOWS_HOST_INTEGRATION_SCOPE=APPROVE` 已绑定 V1 申请的 SHA-256 `374584c60ffc02adeabad12667fa155d808afe33113b6c1dd9adbef1f1ea8a73`，效力仅及单文件边界和静态验收判据。唯一拟新增工程文件仍为 `D:\毕业设计\auth-lifecycle\scripts\cc02_windows_host.py`，文件尚未创建，长度和 SHA-256 为 null。沿用已确认的接口与判据，不另发表决稿。 [范围决定原消息和证据](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_WINDOWS_HOST_INTEGRATION_SCOPE_V1_DECISION.json) · [已确认边界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_WINDOWS_HOST_INTEGRATION_REQUEST_V1.md)

## 1. 实际身份、来源和可行使的权力

| 证据对象 | 裁决 | 结论及适用范围 |
|---|---|---|
| 当前 Windows 核对进程身份 | **PASS** | 2026-11-21 11:05:04 上海时间，从自身 PowerShell PID 56264 读取当前 WindowsIdentity。用户 SID 与所有者 SID 均为 `S-1-5-21-3999791725-3004789629-844009965-1001`，账户为 `小豆子\a1887`，非 SYSTEM、管理员角色检查为 false，ImpersonationLevel 为 None。映像为 Codex Primary Runtime WindowsApps 包的 `dependencies\native\powershell\pwsh.exe`。事实只覆盖此次只读核对进程。已确认的目录职责指向同一 SID。 [原角色决定](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FORMAL_ROLE_BINDING_V1_DECISIONS.json) |
| P、S、R62 和 V3 代码证据 | **PASS** | 按静态验收文件比对，P 80,243 字节、S 25,461 字节、R62 72,802 字节和四份 V3 历史文件各自的长度、完整 SHA-256 均匹配。V3 可信观察限于其旧外层及准备 D 盘 Python 内的合成写端。正式 P 的保护副本及拟议宿主源码当前均不存在。 [静态验收与完整摘要](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_TWO_FILE_IMPLEMENTATION_V1_STATIC_ACCEPTANCE.json) · [V3 实际来源和结果](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SCOPED_WRITER_V3_ACTUAL_DECISION.md) |
| 现有目录能够排除普通同账户写者 | **FAIL** | 本轮回读 `authority` 和 `published` 的所有者、DACL、根对象类型和目录项。两者均为保护 DACL、无重解析标志、当前零项。DACL 显式给 SYSTEM 和上述普通 SID 完全控制。published 额外有历史 AppContainer SID 的 RX ACE。本轮未测试实际写打开。既有实际普通令牌的 AccessCheck 还显示可新增、删子项、DELETE、WRITE_DAC，且单独派生的受限令牌无法取得普通基线本无的写权。 [Commit 权限现场回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_COMMIT_TOKEN_BOUNDARY_READBACK.json) · [归档删除权原始回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_ARCHIVE_DELETE_AUTHORITY_READBACK.json) |
| 实际 S 进程的令牌、来源和受信同账户进程 | **UNKNOWN** | 角色批准仅确认普通账户为候选。无已获准的实际 S 进程观测，无证据把该 SID 下所有具有效写入、句柄复制或父路径替换能力的进程纳入信任，亦无已验证的隔离能排除它们。普通账户与 SYSTEM 的有效写权须分别在实际环境合同处理。不能从两个空目录、当前 SID 或运行包单次盘点推出连续保护。 [运行包和祖先权限](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RUNTIME_SOURCE_ACL_CONTINUITY.md) |
| 正式发布、提交、恢复与批准权源 | **UNKNOWN** | OS 层可用权限已如上区分。合同上，原件保管者和同卷发布者须有明确委任，提交者须独占地创建合格 Manifest、Commit 和 Handoff，恢复核验方须从独立受信入口验证并只读恢复。当前实际主体和入口未获核定。研究用途和目录职责的真实答复只作其原角色证据。已本地留存的会话消息、旧批准和路径摘要均无正式 Grant 或 L 的权源效力。 [批准原件](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_APPROVAL_ORIGINALS_CAPACITY_AND_AUTHORITY.md) · [桌面原件边界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_DESKTOP_ACTUAL_ORIGIN_AND_LOCATOR_BOUNDARY.md) |

## 2. 持久槽与重启后判定

**无覆盖发布 PASS（V3 合成范围）。** 单个 7 字节固定样本的同卷移动在不覆盖目标的条件下执行，实测暂存及发布物的卷和 File ID 一致，并各自回读、同步目录。相同 API 的限定原语可复用。**排除普通同账户竞争写者 FAIL（现有权限）。** 创建时无覆盖的语义只约束命名冲突。即使其余动作都正确，当前普通账户仍可以删除保护槽或改 DACL。**正式两案的持久槽资格 UNKNOWN。** 还需核定真实排他建槽、原记录的同物完整读回、实际同步与指定故障边界后的防回滚。 [V3 发布函数](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RETAINED_PROFILE_SCOPED_WRITER_V3_EXECUTION_SOURCE.py.txt:639) · [正式 Commit 的独立条件](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_PUBLICATION_WITNESS_COMMIT_BINDING.md) · [重启槽权限](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_ONE_SHOT_SLOT_CUSTODY_AFTER_RESTART.md)

独立核验以 `D + Case + Grant + Attempt + Commit + L` 的真实绑定为依据。验证人应能取得实际发布、提交和恢复主体的范围、祖先及槽的对象标识和有效权限。验证实际槽的创建语义能选出唯一认领者，记录禁止覆盖且有独立同物回读；存储的确认边界须覆盖记录、槽所在目录和能重建该 Attempt 的权威状态。对声明覆盖的重启或恢复，依据独立受信且同样不会被回滚的状态核查真实已确认前缀，明确如何发现缺失、替换或旧版本回滚。现有文件路径、锁、旧摘要及同一可回滚目录内的第二份文件均无法独立完成这项判断。若实际环境只承诺进程崩溃而未覆盖磁盘快照、备份恢复或有权限管理员的回滚，证据合同须明确其界限。 [原一次性槽合同](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_PLAN_EXCLUSIVE_PUBLICATION_AND_ONE_SHOT_BOUNDARY.md) · [原 R63 前缀和恢复合同](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r63/R63_CC02_QUALIFICATION_AND_RECOVERY_PROOF.json:282)

- **已消费**须有当案 Handoff 的真实独占持久确认及其权威历史，即使没有 LaunchAck，也保留占用。P 实际出生、实际运行及其终点需各自证据。
- **未消费**须由可信状态明确证明同一新 Attempt 尚未发出认领且无已确认或未决的操作。空槽、路径打不开或重启后只找到早期副本不足以给出这个结论。
- **UNKNOWN**覆盖操作已发但确认缺失、可靠历史不可取回、对象不匹配、回滚不能排除等情形。保留原证据和可独立证明的已提交 Policy，不释放占用、不发起 P、不重用 Attempt。现阶段 CASE_A、CASE_B 都没有正式签发的 Attempt 或发出的认领动作。两案目录当前为空，只记录为观察值。 [丢失 LaunchAck 的恢复前缀](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_LOST_LAUNCH_ACK_RECOVERY_PREFIX.md) · [当案来源重建](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RECOVERY_SOURCE_TABLE_SCOPE_BINDING.md)

## 3. 与宿主直接有关的来源和 R1–R8

P/S 的静态范围以及 V3 的明示观测均已 **PASS**。正式接入的预算和执行证据仍 **UNKNOWN**，R1–R8 批准值均为 null。下表分别记录旧观察或静态事实、可核算的条件和仍需实测的范围。实际实现立项需有来源、收费边界及失败分支的可审预算合同。正式动态数值和通过裁决留待源码静态验收后的独立运行。 [原逐案资源矩阵](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_PER_ATTEMPT_RESOURCE_LEDGER.md)

| 类别 | 已验证事实或条件账 | 仍需正式证据 |
|---|---|---|
| R1 控制和注入 | S 静态要求每案一次 P、零自动复跑，真实 Commit 在独立 L 和耐久 Handoff 之前。V3 旧样本只用一次写端启动与恢复。拟用两阶段串行，任何写端终态 UNKNOWN 均停止进入 P。 | 真正的收件、撤销、校验、创建、恢复、终止和失败前缀的调用边界及实际证据。 |
| R2 读取与调用 | 冻结 P/S 的三帧及尾读最多请求 1,601 字节，P 的首次 Policy 请求另计 8 字节。S 的捕获、发布回读、独立恢复是三个独立的最多 8 字节请求。R63 前缀可采用原具名账 33,134,657 字节的旧模型。若选用已存来源表 T 且保留具名失败回执，在该模型下为 33,295,624 字节，距候选 32 MiB 余 258,808 字节，尚未计新增的正式认证、动态加载等。 | 实际 D/U/O/G/L、槽/祖先检查、加载和关闭的读取及调用数。按实际接口层一次计费，动作前按请求预扣，失败和短返回不能返还。来源盘点仅在连续保护已核时才可复用给两阶段。 [R2 具名调用](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SUPERVISOR_R2_NAMED_OVERHEAD.md) · [T 路线具名差额](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RECOVERY_SOURCE_TABLE_SCOPE_BINDING.md) |
| R3 活期对象 | V3 明示宿主柄峰值 17，只证既往单样本。正式候选写端/P 出生切面具名宿主柄数 10/11，分别为条件小计。 | 真实继承端、外层监督、认证、恢复、部分创建及故障收尾峰值。 |
| R4 目录 | 当前只读观察 authority、published 各 0 项。旧方案每案具名两个 Attempt 目录，两案共四个，暂存或诊断目录按其实际落点另计。 | 真实根、祖先、权限主体及创建、同步、留存、故障处置记录。 |
| R5 内存 | 旧 V3 观察只限合成写端。已有缓冲条件可用于具名管道部分。 | S、受限孩子及独立观察者的同时工作集、提交量、证据转换和异常路径峰值。 |
| R6 累计写入 | 三个协议帧正文含头最多 1,599 字节在管道上传送。持久化同三帧时另收费。V3 旧样本的写端与诊断输出界不转给正式两案。 | 实际生产端字节界和所有正式记录、诊断、同步与已发写入的累计界。接收上限无法约束生产端。 |
| R7 留存 | 旧 M 合账为 3,880 + A + U ≤ 4,096，前提为受信的 READ_ACK、真实 EOF 及耐久 ALLOW_PARSE 足以重建原 Policy 读取回执。条件头寸为 216 字节。若保留旧预留并另存独立 284 字节回执，即已超 68 字节，尚未加 A 与 U。全局 2 MiB 保持旧值。 | 需采用真实记录合同证成唯一重建，或重新计账。真实授权原件、可信状态、临时副本及失败留存均计，双案共存按 `max(P_A, L_A + P_B)` 复核。B–H 正式容量仍待证。 [旧 M 公式](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_EARLY_SCOPE_RECONSTRUCTION.md) · [回执重建条件](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_EARLY_ATTEMPT_REVIEW.md:35) |
| R8 时限 | V3 实得同柄末态时间及两路 EOF，只证该样本。P/S 静态时序要求真实 Commit 确认先于 L 的有效收件。 | 可信时钟域、独立收件、外层截止、两阶段独立终点、无法取消或迟到 I/O、所有权确认和真实收尾时界。 [时钟与 Commit](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_CLOCK_AND_COMMIT_RECOVERY.md) |

条件账取每案同一外层完成两个串行阶段。独立调用方的读证、恢复和信任边界仍按实施方式入账。两案实测验收保留原要求：同物读取，经独立 report EOF 和耐久许可后解析，P 第 316 行映射 R62 第 191 行，业务 Approval 未读。纯静态证据、同名错误和退出码无法单独签收两案。 [拒绝证据标准](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_EXACT_PRE_WRITER_REFUSAL_ACCEPTANCE.md)

## 4. 阻塞实施的最小证据及提供人

| 阻塞证据 | 应由谁提供 | 收到后立即推进 |
|---|---|---|
| **正式宿主与持久槽资格**。实际 S 的身份、预定启动来源和有效令牌边界。哪类普通同账户进程可以行使写权及是否受信，哪位主体分别有权发布、提交和恢复。固定 authority、published 和父链及崩溃恢复时的受信状态来源。说明如何独立验证排他、防覆盖、防回滚和已消费状态，可引用已有等价证据。 | Windows 目录权限管理方与实际保管／提交主体。核验方独立复核访问上下文和权威恢复状态。 | 锁定运行身份及持久入口，明确可直接接入的函数与 `UNKNOWN` 停止条件。若既有链无法承诺这些属性，先冻结一个确切的补证范围。 |
| **授权入口、真实来源和完整收费边界**。给出 D、后继逐案 Grant 和 Commit 后独立 L 的受信入口、批准角色、同钟域、撤销规则，以及候选 P/解释器保护与真实加载的可核方案。用实际字段及 I/O 范围确认旧 M 条件、R1–R8 预计上界和证据来源。此时只需要入口资格及预算合同。 | 研究者及启动批准权源确认职责与入口，实际 Windows 宿主与计费核验方提供来源、加载及资源证明。 | 复用本轮已批的唯一文件范围，生成一份可表决的宿主实施申请，写明决定项、真实申请 SHA-256、函数边界及静态验收。实际 Grant 和每案的 L 按原阶段取得。 |

本轮没有新增可表决的 CC02 宿主实施或运行项。其他分支的既有独立申请统一沿用当前集中审批包；未授权的工程、加载和运行未开始。P、S、R62、V3 和 V1 申请保留原字节，候选导入、项目执行、测试、V3 重跑、ACL 变更、保护副本发布、原件读取和 Grant 生效各为 0。
