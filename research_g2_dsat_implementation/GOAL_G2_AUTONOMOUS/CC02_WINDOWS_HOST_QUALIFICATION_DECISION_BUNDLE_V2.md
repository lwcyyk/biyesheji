# CC02 Windows 宿主资格联合审签包 V2

**当前裁决为 UNKNOWN，正式宿主尚未具备实施表决条件。** 本包只处理独立 Windows 主体、持久槽和落地预算。已批准的 CC02 单文件边界继续有效。以下两个可独立决定的工作是准备一套隔离合成环境，以及编写一份单独的静态验证稿。正式宿主源码、正式原件、Grant、保护副本及运行均保持各自审签。 [已有资格核对](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_WINDOWS_HOST_QUALIFICATION_REVIEW_V1.md) · [现有范围决定](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_WINDOWS_HOST_INTEGRATION_SCOPE_V1_DECISION.json)

V1 的两项决定均为 `REQUEST_REVISION`。本版修正路径并提供两项独立回复格式，V2 两项均待审。V1 原始 SHA-256 为 `20ad94e9cd4b85a9a621ba60cfd592ba0f1b0d3a539e93e333d992533c4962bb`。 [V1 原始文件](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_WINDOWS_HOST_QUALIFICATION_DECISION_BUNDLE_V1.md)

## 一、只读核查的实际结果

| 对象 | 裁决 | 实际证据与适用范围 |
|---|---|---|
| 当前核对身份 | **PASS** | Windows Build 26200，当前普通进程的用户为 `小豆子\a1887`，SID `S-1-5-21-3999791725-3004789629-844009965-1001`，管理员角色检查为 false。读本机账户表，历史候选 G2CC02Probe 和本包候选 G2CC02SlotV1 均不存在。CodexSandboxOffline（同机 SID 尾号 1006）与 CodexSandboxOnline（尾号 1007）均启用，缺本项目委任、准用令牌和存储证据，维持原用途。SYSTEM 及系统管理员承担候选环境的 OS 信任责任，当前无委任将 SYSTEM 用作项目运行身份。 |
| 旧归档能排除同账户写者 | **FAIL** | D 盘为固定 NTFS。重新读取 `CC02_EARLY_ARCHIVE_V1` 及其 authority、published，所有者仍为 a1887，保护 DACL 显式给该 SID 和 SYSTEM 完全控制。历史 AppContainer SID 有 published 的 RX，authority 无该权限。归档祖先还存在普通授权。AppContainer 可复用受限隔离证据，不能证明当前普通账户无写入、删项或改权能力。历史拟议 `D:\毕业设计\research_g2_dsat_implementation\CC02_SYNTHETIC_VAULT` 仍未创建。 [普通令牌访问回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_COMMIT_TOKEN_BOUNDARY_READBACK.json) · [祖先与留存权限](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_STAGING_AND_RETENTION_DELETE_BOUNDARY.md) |
| C 盘候选父链 | **PASS（只读事实）** | C 盘为固定 NTFS。`C:\`、`C:\ProgramData` 目前无 ReparsePoint 属性，所有者分别为 TrustedInstaller 和 SYSTEM。ProgramData 的普通 Users 允许 ACE 掩码为 `0x001200a9`、`0x00000116`，后者带 ContainerInherit。C 根上 Authenticated Users 的直接适用 ACE 掩码为 `0x00000004`，另有 InheritOnly ACE。具名普通 ACE 的当前掩码不含 `FILE_DELETE_CHILD (0x40)`。这只支持选择新父链。准备后仍需用实际令牌核验整条父链、对象和有效权限。拟用根尚不存在。 |
| 正式宿主、存储和消费状态 | **UNKNOWN** | 通过 Get-LocalUser、Get-Volume、Get-Acl 和具名路径检查，未发现同时具有已委任独立身份、受保护槽和可复核重启证据的等价环境。CASE_A、CASE_B 正式 Attempt 未签发。当前观察值不推定其未来的 Handoff 未消费。 |
| P、S、R62、V3 与候选解释器的磁盘来源 | **PASS（锁定字节）** | 复核静态验收中的七个文件（P、S、R62、四份 V3）均与原锁一致。预备 D 盘 Python 文件为 107,312 字节，SHA-256 为 `50f885251e42eb8cd1fbf5d4fbcc01efdbe8b9f4d4379e16664d4d0f3d4a9869`。保护位置的 P 副本尚未发布。正式 S、P 的实际加载及从盘点到加载的源连续性为 **UNKNOWN**。 [七个锁定来源](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_TWO_FILE_IMPLEMENTATION_V1_STATIC_ACCEPTANCE.json) · [旧运行包权限回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RUNTIME_SOURCE_ACL_CONTINUITY.md) |

## 二、最小隔离合成资格验证申请

### 准备范围和职责

- **唯一新账户**为本机标准用户 `G2CC02SlotV1`。Windows 实际权限管理方创建并核对 SID、有效组及登录类型。账户保持无管理员权限、无项目正式授权，凭据由该管理方通过系统可信入口保管，与研究材料分离。新增账户发生同名冲突即停。已有账户和组保持原状态。
- **唯一路径**为 `C:\ProgramData\G2-CC02-SlotQualification-V1`。准备只允许新建该根和其五个直接子目录 `tool`、`staging`、`published`、`authority`、`verifier`，共六个目录。准备至多设定六份保护 DACL 并逐项回读，正文文件创建数为零。Windows 管理方核定盘、根、每级祖先、真实文件身份和有效访问，发现已存在、重解析或普通主体可替换父链时停止。现有父链、D 盘目录、既有 AppContainer、共享配置保持原状。
- SYSTEM 和 Administrators 保管新根及子目录。合成保管者 `G2CC02SlotV1` 只获得根穿越、tool 读取、staging 内新建与自有暂存收尾权，及 published/authority 的合成新对象发布或排他创建所需权利。核验者以实际普通 `a1887` 令牌只读 published、authority、verifier 及规定属性，对相关路径的创建、改写、删除／父删及改权请求须被拒绝。verifier 证据由指定管理员写，普通令牌与合成保管者都没有写权。新文件保护及所有者权利按实际 DACL 回读验证，包含创建者隐含改权、同账号未授权进程和既有写句柄。管理员／SYSTEM 为明确的受信 OS 边界。测试不能将它们的写权解释为普通主体所持。
- **待单独批准的验证稿**只有 `D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\CC02_SYNTHETIC_SLOT_QUALIFICATION_PROBE_V1.ps1` 一份。限定普通 Win32／NTFS 资格检查、合成用例及有界记账。可做内容、静态语法、范围、长度和摘要检查。实物 SHA-256 和保护试验副本身份均待定。验证时采用固定系统 Windows PowerShell 和实际独立账户的令牌。现见 PowerShell `C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe` 为 495,616 字节，SHA-256 为 `d8f182560210d43baaf767d482ad1dc1207372522e91413b9d5e515a875e552d`。系统 runas 已存在，决定执行前须核定管理员认可的无配置文件启动接口及其实际令牌。当前 Secondary Logon 为 Manual/Stopped。若实际接口需要启动该服务而无对应批准，停在启动前。准备票包含的 ACL 范围只到六个目录。候选脚本发布、启动及系统重启各在后续确切审签中处理。

### 单次验证的判据

1. **真实访问边界。** 同时核保管者和普通核验者的有效令牌、根与相关句柄。普通核验者对安全范围内合成对象的只读访问应通过，其写、改权、删除与父链替换能力应被拒绝。验证员复核真实拒绝与到达的对象身份。父链只读回描述符、有效访问及对象身份。实际写入和删除判据的操作仅指本包新建、身份已确认的合成对象。合成保管者只能在绑定的槽中执行获准写入。合格的新根须对当前普通账户及其同 SID 的普通进程拒绝写权，并用实际令牌验证。独立保管账户仅用于本次具名流程，账号口令不得由普通核验者持有。若有其他进程能取得该凭据或访问其进程柄，须纳入管理方信任边界或提供隔离证据。
2. **胜者唯一与无覆盖。** 使用独立生成的 7 字节合成串 `SYN-A!` 加 LF。在 staging 写入并同步，确认所有写端关闭，同卷无覆盖发布到 `published\SYN_A.raw`，独立回读同卷号、128 位 File ID、原字节和目录同步结果。两个同案授权竞争调用在相同已验根中竞争创建 `authority\SYN_A.claim`。只允许一个真实排他新建返回成功，另一方须得到实际已存在结果，原字节保持。记录关闭、同步、对象身份及发布前后关系。正规测试只运行一套，竞争属于该套内指定动作。
3. **重启与三种判定。** 指定管理方在 verifier 目录保存独立合成见证，绑定上述槽的身份、字节摘要、提交成功和已知源版本。关闭全部具名句柄，结束原保管进程，以同 SID 的新进程和独立只读核验观察 A 为已消费，重复创建的具名校验不得覆盖原槽。`SYN_B` 的新鲜性由独立初始化记录和未发出操作共同证实，单看文件缺失不足以判定。`SYN_U` 只模拟缺失确认的合成状态，以完整见证不足检验 **UNKNOWN** 分支，禁止创建正式 Handoff 或重新发起。要主张跨 Windows 启动仍有效，必须另有一轮经实际管理员批准的受控系统重启，保留启动前独立见证和启动后真实系统实例证据，并核对同物、同字节及已消费。进程重启的结果只记进程重启。正常系统重启也只证明该范围，磁盘/快照整体回退、管理员恶意或断电持久性继续独立。失去可信前缀保持 UNKNOWN。
4. **盘点、留存和清理。** 证据须区分已完成调用、明确拒绝、未知效应及真实退出。只在盘点一致后，按实际文件 ID 清理本轮拥有的暂存与合成物，按实际 SID 处置本次新账户。模糊归属、残留进程、槽影响不明或发生意外系统行为时保留现场。先定格完整有界证据，再清理已批准的路径。系统服务、旧账号、ACL、历史目录与真实原件始终在清理范围外。

### 合成验证候选资源上限

下表供下一次实际执行合同锁定。准备、验证脚本审查、单次验证及一次可选系统重启的记录分开计。验证证据为 NOT_RUN，实际资源上限仍需由管理员和审查者对冻结脚本逐条核定。

| 类别 | 合成候选上限与失败保护 |
|---|---|
| R1 | 一次准备，一套合成验证，零自动复跑。两个竞争创建调用，同案重启后的具名重复校验至多一次。计划中的验证进程启动至多四次（一次并发竞争、一次新进程恢复观测和两次普通令牌观察）。如采用受批的 runas 启动接口，最多另计两次系统启动器，明示发起总数至多六次。Windows 系统重启在现拟执行额度为零，另批时最多一次。 |
| R2 | 明示请求最多 4 MiB、文件／元数据／进程调用最多 1,024 次。预留其中 512 KiB 与 128 次给失败取证、关闭和清理。记录读取请求量及失败返回，短读不退额。PowerShell、runas、静态稿和实际可用输入的验源列入该账。OS 隐式读取单列，若要求与明示读合并，先补证。 |
| R3 | 具名同时存活诊断进程不超过 2，含启动器同时至多 3，具名原生句柄加文件流不超过 48，缓冲总量不超过 256 KiB，Job 为零。系统现有基础设施与进程内宿主开销另证，未知的句柄状态不得冲销。 |
| R4 | 准备路径最多六个目录，验证不新建子目录、不加载新用户 profile。实际启动入口可能额外生成目录时停止审签。 |
| R5 | 具名验证进程合计工作集与私有提交分别以 256 MiB 为候选监测限。冻结实际计量和生效边界后才允许宣称强制上界。 |
| R6 | 明示累计写入不超过 512 KiB，含受保护脚本副本、管道、合成原文、暂存与证据，留其中 128 KiB 给失败记录和停止。每次写入前按请求计，删除或短写不退额。允许的具名文件至多 10 个，固定清单由静态稿锁定。 |
| R7 | 实物及共存证据不超过 512 KiB，单份完整原始诊断不超过 64 KiB，独立见证及失败原始前缀共留 128 KiB。无法无损保全完整内容时明确记录缺项及 UNKNOWN。 |
| R8 | 两段验证各最多 60 秒，另保留 30 秒外层收尾，整个进程阶段合计 150 秒。准备和人为批准等待分账。另批系统重启时由管理员负责保存任务和可核前后时点，最长观察窗候选为 10 分钟。到点停止发起新操作，仍在运行或确认不明的 IO、退出和所有权登记 UNKNOWN，未获批准的部分不得补跑。 |

这些是可审的候选约束。执行前须把子进程、权限回读、证据写入和异常分支落实到可复核的具体来源与操作。Windows 的延迟、内存和同步调用实际终结仍需证据。

## 三、正式两案的入口和加载来源

| 核查项 | 已锁定的候选路线 | 正式准入缺口 |
|---|---|---|
| Grant 入口 | 沿用已核研究用途 U、目录职责 O 的限定证据。采用由被委任发布者控制、S 只读的有界入口，分别交付确切共同合同 D、逐案 Grant 正本及可认证的 U/O 来源。入口固定实际发布身份、保护目录、正本格式、物理身份、范围、撤销和有效期。S 在读取 Policy 前按 CASE_A/CASE_B 重建并验明对象及授权范围。当前桌面回放可以复核历史回复。 | **UNKNOWN**。需研究者及目录管理方共同提供实际签发者和可认证的正本入口、真实信任边界及相应资源量。桌面本地回放无独立权源。 [原件发布资格](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_APPROVAL_ORIGINALS_CAPACITY_AND_AUTHORITY.md) · [桌面回放边界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_DESKTOP_ACTUAL_ORIGIN_AND_LOCATOR_BOUNDARY.md) |
| 独立启动批准 L | 沿用单监督者的连续可信计时域。在真实 Commit 同物读回、同步确认后才打开独立批准入口。由独立批准方作出可认证的实际决定，绑定案、Attempt、D/G/C 摘要、真实确认时点、一次启动和零复跑。单调时标由同一合格观察者生成，实际起点、时域和有效窗口可审。观察者中断或时钟域变化时禁止发起 P，保留已见前缀。 | **UNKNOWN**。需独立批准方和入口运营者确认真实受控收件方、批准正本、角色分离、同域收件证据、时效、撤销及费用。仅核入口资格，正式每案 L 仍在真实 Commit 后取得。 [Commit 与时钟](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_CLOCK_AND_COMMIT_RECOVERY.md) |
| 实际加载 | 候选解释器仍为 `CC02_EARLY_PRE_WRITER_V1\runtime\python.exe`。P 的工程正本和 S 的实际 SHA 已钉住。正式路径采用受信发布者管理的同版受保护运行根，根将同时固定 P 副本、解释器与加载闭包。每案可复用一次真实盘点的前提是从验源到两个阶段实际加载结束始终保护同一对象与字节，核挂起子进程的令牌、映像、继承柄和实际加载 P 的版本。预期拒绝仍须独立归因到 P 第 316 行，Approval 保持未读。 | **UNKNOWN**。需宿主和独立加载核验方提供实际目录、DACL 与旧可写能力关闭证据，盘点到加载的同物证据和运行时依赖的有界清单。V3 合成写端仅作同柄观测先例。 [P/S 静态验收](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_TWO_FILE_IMPLEMENTATION_V1_STATIC_ACCEPTANCE.json) · [来源连续性](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RUNTIME_SOURCE_ACL_CONTINUITY.md) |

## 四、正式每案 R1–R8 候选账

逐案用一名外层承接串行两阶段。以下是 **候选总限和失败预留**，正式批准值均为 null。审定时将具名源和动作分到准确账本，同一资源按实际范围唯一计费。正常空间不能挪用失败保留。若没有真实来源清单及保全证明，以下数值只用于决定接入是否可继续。

| 类别 | 候选总限及失败分支 | 仍需的证据 |
|---|---|---|
| R1 | 每案保管写端、P 各至多一次创建及一次恢复，一份有界独立 L，零注入、零自动复跑。控制台账每案候选 64 项非轮询具名控制，至少 16 项留给拒绝、撤销、取消与结算。轮询按 R8 的有效时槽另登记。 | 实际发起、计时、终止和不可取消分支的计数及所有权。 |
| R2 | 每案明示 33,554,432 字节、10,000 次。以既有来源表 T 的具名失败分支 33,295,624 字节为同口径起点，余 258,808。候选分给新增来源、真实授权与验证 196,608 字节，另保留 62,200 字节给尚未包含的失败收尾和原文回证。采用 100 毫秒时槽时，两段 30 秒加一次失败 10 秒的旧具名观察为 3,512 次，加旧盘点与原回执上界 3,968 次，共 7,480 次。余 2,520 次拟分 2,008 次新增具名工作和 512 次失败保留。 | 实际 D 的合法绑定与 T 取回、P/S/新宿主和真实加载项的正本及 API 单元，全部新成本逐项证明。若需另读一次当前整份活动锁或重复全量盘点，须重做该账。100 毫秒只是候选采样，短读及已发失败全部计请求。 [逐案字节与失败回执](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RECOVERY_SOURCE_TABLE_SCOPE_BINDING.md) · [调用账](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SUPERVISOR_R2_NAMED_OVERHEAD.md) |
| R3 | 具名在场进程最多外层观察者、S 与一个子进程共三者，显式对象候选总数峰值 64，留其中 16 给失败路径仍需持有的证据柄及收尾。 | 真实批准入口、检测器和进程所有权，继承副本及迟到状态，外置过程如有独立费用须并账。 |
| R4 | 每案候选最多新建四个目录，包含 authority 与 published 两个案槽，另两项供必要暂存或证据。两案最多八个。预备共同根单列审批、身份和资源。 | 实际路径、所有者、同步和故障所有权。 |
| R5 | 三个具名进程的合计工作集与合计私有提交各以 256 MiB 为候选限，其中各留 32 MiB 给尾部和异常前缀。 | 进程出生即有效的计量控制、解释器和观察者开销以及原生失败峰值。单纯轮询不足以证明硬峰值。 |
| R6 | 每案候选累计写入最多 1 MiB，其中至少 128 KiB 给失败留存。共账时两案最多 2 MiB。生产端、管道、持久正本、临时和失败写入均计入，接收限额不能代替生产上限。 | 真实生产端及所有失败字节界、无法确知的写入量和已发计数。 |
| R7 | 沿用 2 MiB 的共存包络与既有 CC01 限值。B 运行期间还须保留 A 的应留部分，以 `max(P_A, L_A + P_B)` 计峰值。每案元数据候选 `3880 + A + U ≤ 4096`。212 字节的批准与时点布局仅余 4 字节。若旧预留不动而另增独立 284 字节 READ_ACK，则至少超 68 字节，真实 A/U 另计。 | 真正的入口正本、定位与见证必须逐字节入账。须证明可信耐久 ALLOW_PARSE 与原读回可重建 R63 读证，或改由独立预算核定完整记录。B–H 及两案保留峰值仍待证。 [M 合账](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_EARLY_SCOPE_RECONSTRUCTION.md) · [回执重建条件](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_EARLY_ATTEMPT_REVIEW.md:35) |
| R8 | 候选整案窗 120 秒。保管阶段 30 秒、Commit 后接收 L 最多 50 秒、P 阶段 30 秒、失败补收与收尾预留 10 秒。人工等待区禁止 P 创建，且将等待时钟的额外费用计入 R2 新工作预留。候选事件驱动接收加最多 501 次时钟查询，超额停止。两阶段及收尾窗按绝对时槽派发，越过期限停止发起，不补未用时槽。 | 真实批准同域、外层硬截止能力、子进程同柄终态和各自 EOF、不可取消 IO 和迟到完成的原始状态。到时仍未知保留占用与证据。50 秒是接收限，未承诺批准方在该时限内作出决定。 [独立退出与尾读](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_INDEPENDENT_TERMINAL_AND_R2_ALLOCATION.md) |

## 五、集中决定与后继责任

| 决定或证据 | 目前可审范围与负责人 | 取得后立即推进 |
|---|---|---|
| `CC02_SYNTHETIC_SLOT_PREPARE` | **可独立表决。** 由实际 Windows 管理方在上述 C 盘单一新根准备一个标准账户和六个空目录与限定 DACL，并提供非秘密 SID、有效权限和身份回证。此项由有实际管理权的提供方执行。当前工具使用普通令牌。 | 回读账号、实际 ACL 和父链。满足条件后与静态稿合并冻结实际合成运行请求。 |
| `CC02_SYNTHETIC_SLOT_PROBE_SOURCE` | **可独立表决。** 研究者可批准编写上述一份合成探查静态稿。只涉及新源和静态范围、差异、SHA-256 与费用审查，候选不导入、不执行。 | 输出精确测试源、验证清单、正负分支、来源锁和额度。这项不依赖先获得新账户秘密。 |
| 合成运行和冷启动回证 | **待审。** 实际管理员和测试核验方须提供准备及静态验收结果、真实无配置文件启动路线和精确资源。系统重启另需批准并由管理员在场。 | 只执行一套合成资格验证，按实际结果确认 PASS、FAIL 或 UNKNOWN。 |
| 正式发布／提交／恢复委任、Grant 与 L 入口、保护加载和 R1–R8 | **待证。** 管理方提供实际保管／提交主体及防回滚来源。研究者和独立批准方提供入口及正本格式。宿主、加载和预算核验方给出实际源及资源证明。 | 证据齐备后直接提交已冻结边界内的 `cc02_windows_host.py` 单文件实施申请及 SHA-256。两案正式批准仍逐阶段取得。 |

两项可以分别提交。使用交付时公布的 V2 完整 SHA-256，决定填 APPROVE、REJECT、REQUEST_REVISION 或 UNDECIDED。只回复验证稿编写时，准备项继续待审。

**验证稿静态编写**

~~~text
SHA-256=<V2 完整 SHA-256>
CC02_SYNTHETIC_SLOT_PROBE_SOURCE=<决定>
~~~

**合成环境准备**

~~~text
SHA-256=<V2 完整 SHA-256>
CC02_SYNTHETIC_SLOT_PREPARE=<决定>
WINDOWS_ADMIN=<批准准备时填写已确认的实际管理方和角色，不填凭据>
~~~

本轮只修订审签文档。账户、目录、ACL、验证稿、测试及系统重启均按各自审签。未收集凭据，未读取正式原件或运行候选，V3 未重跑。自动调度保持 `paused`，本轮按普通消息完成。目标与账本原字节保留。

## 六、V1 到 V2 的差异

V1 为 22,085 字节。六行中的九处路径文字受损，含三个 U+000D 和一个 U+000B。下表用尖括号显示实际控制字节。V2 恢复路径分隔符，删除路径中的控制字节。

| V1 行 | 原文字 | V2 文字 |
|---:|---|---|
| 10 | `D:毕业设计<U+000D>esearch_g2_dsat_implementationCC02_SYNTHETIC_VAULT` | `D:\毕业设计\research_g2_dsat_implementation\CC02_SYNTHETIC_VAULT` |
| 11 | `C:` | `C:\` |
| 11 | `C:ProgramData` | `C:\ProgramData` |
| 20 | `C:ProgramDataG2-CC02-SlotQualification-V1` | `C:\ProgramData\G2-CC02-SlotQualification-V1` |
| 22 | `D:毕业设计<U+000D>esearch_g2_dsat_implementationGOAL_G2_AUTONOMOUSCC02_SYNTHETIC_SLOT_QUALIFICATION_PROBE_V1.ps1` | `D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\CC02_SYNTHETIC_SLOT_QUALIFICATION_PROBE_V1.ps1` |
| 22 | `C:WindowsSystem32WindowsPowerShell<U+000B>1.0powershell.exe` | `C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe` |
| 27 | `publishedSYN_A.raw` | `published\SYN_A.raw` |
| 27 | `authoritySYN_A.claim` | `authority\SYN_A.claim` |
| 54 | `CC02_EARLY_PRE_WRITER_V1<U+000D>untimepython.exe` | `CC02_EARLY_PRE_WRITER_V1\runtime\python.exe` |

其他修改限于版号、V1 修订决定记录、两项独立回复、当前范围说明与本审计。账户、六目录、验收与清理判据及 R1–R8 候选上限沿用 V1。

## 七、路径解析核对与其他待审事项

| 用途 | 解析路径或来源 | 核对结果 |
|---|---|---|
| 拟准备的隔离根 | `C:\ProgramData\G2-CC02-SlotQualification-V1` 及 `tool`、`staging`、`published`、`authority`、`verifier` 五个直接子目录 | 共六个目录，均尚未创建。父链只读核对。 |
| 拟合成发布与认领 | `C:\ProgramData\G2-CC02-SlotQualification-V1\published\SYN_A.raw`、`C:\ProgramData\G2-CC02-SlotQualification-V1\authority\SYN_A.claim` | 分别落在 published 和 authority 下。目前无叶文件。 |
| 拟编写的唯一静态稿 | `D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\CC02_SYNTHETIC_SLOT_QUALIFICATION_PROBE_V1.ps1` | 位于现有研究目录之下，文件尚不存在。与锁定记录一致。 [目标账本](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/GOAL_STATE.json) |
| 固定系统来源 | `C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe`、`C:\Windows\System32\runas.exe` | 均位于 System32 下，磁盘原字节已核。只读来源不产生运行权限。 |
| 历史存储与解释器 | `D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\CC02_EARLY_ARCHIVE_V1`、`D:\毕业设计\research_g2_dsat_implementation\CC02_SYNTHETIC_VAULT`、`D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\CC02_EARLY_PRE_WRITER_V1\runtime\python.exe` | 旧归档为只读对照，旧拟议保管根仍未创建，预备 Python 在原运行包的 runtime 下且 SHA-256 匹配。 [历史保管范围](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/HUMAN_APPROVAL_BUNDLE.json:148) · [V3 映像记录](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RETAINED_PROFILE_SCOPED_WRITER_V3_APPROVAL_BUNDLE.json:58) |
| 工程 P、S 和后继宿主 | `D:\毕业设计\auth-lifecycle\tests\test_cc02_pre_writer_recovery_driver.py`、`D:\毕业设计\auth-lifecycle\scripts\run_cc02_pre_writer_recovery.py`、`D:\毕业设计\auth-lifecycle\scripts\cc02_windows_host.py` | 分别位于原 tests、scripts。P、S 锁定字节一致，候选宿主和预备根中的保护 P 副本尚不存在。 [P/S 证据](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_TWO_FILE_IMPLEMENTATION_V1_STATIC_ACCEPTANCE.json) · [原宿主申请](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_WINDOWS_HOST_INTEGRATION_REQUEST_V1.md:54) |

使用 Windows 路径语义逐组件核验绝对路径及根归属。读取现有对象及父链的重解析属性，确认解析结果与固定地址一致。尚未创建的作用对象已核对其现有父链，正式操作前仍须用实际令牌复核对象身份、权限和授权。V1 沿用的 16 处本地来源引用也已逐项核验。

**其他待审事项。** 未发现额外受损路径。实际 Windows 管理方待确认，Secondary Logon 仍为 Manual/Stopped，未来启动入口仍需单独核定。SYN_B 和 SYN_U 是用例标识。tool、staging、verifier 中的后续具名文件待静态稿冻结，其发布和运行仍各按审签处理。
