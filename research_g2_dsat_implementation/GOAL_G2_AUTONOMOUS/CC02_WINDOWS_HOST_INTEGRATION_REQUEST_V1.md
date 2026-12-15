# CC02 两案 Windows 宿主最小接入申请 V1

**审定状态：单文件范围与静态判据冻结，实际宿主资格待审（UNDECIDED）。** 本申请对应现有监督者 S 的 Windows 接入。此次只核读已存源码、合同和回证。G2 自动目标保持暂停。原“两文件实施申请”已获批并完成静态验收，范围止于 P、S；现有材料中没有覆盖以下实际宿主的等价申请。 [两文件原申请](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_TWO_FILE_IMPLEMENTATION_REQUEST_V1.md) · [静态验收](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_TWO_FILE_IMPLEMENTATION_V1_STATIC_ACCEPTANCE.json)

## 1. 已核来源与实际权源

| 对象 | 实测字节 | SHA-256 |
|---|---:|---|
| [P](D:/毕业设计/auth-lifecycle/tests/test_cc02_pre_writer_recovery_driver.py) | 80,243 | 708734e9457e37f32d35eefd4fb569a73d2319021c8c74c06ea676af8f64a786 |
| [S](D:/毕业设计/auth-lifecycle/scripts/run_cc02_pre_writer_recovery.py) | 25,461 | 9a30f3703fa9ff30bcb7f3092e6da7c37b346e931b099bd029bec32c7df14625 |
| [R62 基线](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py) | 72,802 | bdfcd8a6ff0a66536aa6640aa588ed638e3174939c2c91ed5667ce65da2d3d73 |
| [V3 实际执行源码](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RETAINED_PROFILE_SCOPED_WRITER_V3_EXECUTION_SOURCE.py.txt) | 46,307 | 13928c9ba31106cf012d2acad316a83c4152be8bdff489a45446e965e901a951 |

P、S、R62 和静态验收钉住的四份 V3 文件，逐一比对长度与 SHA-256 均相符。静态验收文件本身 SHA-256 为 **7d80403e7a8421584c2072e3d7c7df8c2d6890f007a0aaf08092ee5576710a54**。V3 真实结论限于单件内嵌 7 字节合成样本。该验证实测了受限保管写端的启动和退出、两个目录同步、同卷无覆盖发布、同物回读、同进程句柄末态时间和两路 EOF。V3 一次额度已用完，样本按旧授权回收。 [静态验收](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_TWO_FILE_IMPLEMENTATION_V1_STATIC_ACCEPTANCE.json) · [V3 实际裁决](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SCOPED_WRITER_V3_ACTUAL_DECISION.md)

现有角色确认将普通账户 **小豆子\a1887**（SID **S-1-5-21-3999791725-3004789629-844009965-1001**）列为 S 候选宿主，并限定 CASE_A、CASE_B 为拟用 Policy。保护区 P 副本尚未发布，正式 Grant、独立执行与 R1–R8 仍待批准。旧回证显示普通令牌在 Archive/authority 可新建文件、删除子项、改 DACL，运行包及祖先也存在普通同账户写入或替换路径。派生受限令牌可约束 Worker，对同一账户的普通进程仍须另定信任边界。实际 S 的资格包需固定账户、实际进程令牌与代码来源，并指明有权读原件、发布、提交、签发、批准启动和恢复的主体及各自访问范围。采用现有账户时，须明确纳入信任的可写主体及独立核验来源。若同权限普通进程在信任范围外，须先另行证明排他写入、留存和版本连续性，再审该范围。 [角色决定](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FORMAL_ROLE_BINDING_V1_DECISIONS.json) · [当前批准账](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/HUMAN_APPROVAL_BUNDLE_CURRENT_V4.json) · [Commit 权限](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_COMMIT_WRITER_TOKEN_BOUNDARY.md) · [运行包连续性](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RUNTIME_SOURCE_ACL_CONTINUITY.md)

每案从受信有界入口取得共同合同 D、该案研究用途和目录职责的批准原件及正式 Grant，核对其真实发布者、版本、语义、范围与撤销状态。D 同时钉住 S、宿主、P、解释器和运行包来源、保护根、角色映射、记录版本、时钟域和资源版本。CASE_A、CASE_B 分别绑定 S 固定案表中的路径、卷及 File ID、内容摘要及 7 字节长度，原件只授权 Policy，使用不同 Attempt。预 Writer 采用 `run_id:null`。业务输入 Approval 无读取权，独立启动批准 L 是另一个受信输入。L 在真实 Commit 获耐久确认后，才由独立于发起动作的批准权源经受控入口接收。实际规范范围绑定案号、Attempt、D/G/C 摘要、Commit 确认时点、一次执行及零自动复跑。C 自身绑定 Manifest。验证时从实际 C 重建范围并核对原始批准字节、角色、收件时点、有效期和撤销。收件须严格晚于 Commit 确认，两个时点使用可比较的同一可信时钟域。时间域或顺序不明确时停止。 [S 案表](D:/毕业设计/auth-lifecycle/scripts/run_cc02_pre_writer_recovery.py:18) · [S 启动批准检查](D:/毕业设计/auth-lifecycle/scripts/run_cc02_pre_writer_recovery.py:389) · [两案授权草案](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_TWO_CASE_BOOTSTRAP_GRANT_SCOPE_DRAFT_V1.md) · [原件权源与范围](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_APPROVAL_ORIGINALS_CAPACITY_AND_AUTHORITY.md)

## 2. ApprovedHost 逐项接入审查

“直接复用”指沿用已核函数的限定原语和结果解释。历史探测入口、样本、旧权限和额度仍限于原用途。R63 提供顺序、记录和恢复合同，V3 提供指定 Windows 条件下的观测证据。 [S 接口](D:/毕业设计/auth-lifecycle/scripts/run_cc02_pre_writer_recovery.py:177) · [R63 合同](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r63/R63_CC02_QUALIFICATION_AND_RECOVERY_PROOF.json:282)

| S 所需方法 | 直接复用及适配 | 当前缺证 |
|---|---|---|
| `authorize_attempt` | 复用 S 的 `CASES`、`canonical` 和 Grant 形状，按 R63 认证 D、审签原件和本案 Grant，核实际 S 令牌、来源、资源范围及受保护根。只有真实权源分配的案号与 Attempt 可进入。 | 正式签发者、发布/取回入口、宿主实际来源和额度。[S 启动前核对](D:/毕业设计/auth-lifecycle/scripts/run_cc02_pre_writer_recovery.py:286) · [R63 Grant](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r63/R63_CC02_QUALIFICATION_AND_RECOVERY_PROOF.json:482) |
| `hold_attempt` | 参考 `reserve_instance`、`validate_lease` 的在场单活检查，适配本案受信槽和首次读取前的排他进入。R22 的 TestScope 和活期租约只提供参考。 | 保护槽有谁可创建和重开、进程重启后如何读取实际先前状态、租约和持久消费如何共同核验。[R22 单活](D:/毕业设计/auth-lifecycle/src/auth_lifecycle/online_state/dsat_windows_runtime.py:413) |
| `admit` | 复用 S 已列动作及窗口裁定。在实际动作前核当案的来源、权限版本、撤销、时限和额度，先对实际请求预约。把预约与实际调用绑定，失败和短返回保留已付计数。 | 同一可信时钟域、撤销接口、生效点、逐动作 R1–R8 上界及异常收尾规则。[S 准入](D:/毕业设计/auth-lifecycle/scripts/run_cc02_pre_writer_recovery.py:324) |
| `capture_policy` | 直接复用 `open_object`、`identity` 的 Win32 查询及 `ArchiveProbe.read_exact` 的有界同柄读取。检查固定根和祖先、普通文件及链接状态，用实际柄查 64 位卷号和 128 位 File ID，请求最多 8 字节，核恰好 7 字节、完整 SHA 与关闭结果。 | 本案有效读权、实际路径与对象从查验到读取的连续性、错案和竞争时的真实拒绝。[Windows 对象查询](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_EARLY_ARCHIVE_NAMESPACE_SOURCE_DRAFT.py.txt:155) · [V3 原始读取](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RETAINED_PROFILE_SCOPED_WRITER_V3_EXECUTION_SOURCE.py.txt:359) |
| `stage_policy` | 复用 `create_fixture`、`launch` 的排他暂存、创建时权限和限制继承，以及 `collect` 的同柄退出证据。正式写端只接收经本案捕获的原字节及所需写柄，写入并同步，父端关掉写副本，写端真实退出且写能力终结后才发布。 | V3 的正文在夹具内嵌。需确认一次有界的实际原文传输、子写端与暂存者权限，以及所有写能力关闭的实际证明。[V3 暂存](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RETAINED_PROFILE_SCOPED_WRITER_V3_EXECUTION_SOURCE.py.txt:366) · [V3 退出](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RETAINED_PROFILE_SCOPED_WRITER_V3_EXECUTION_SOURCE.py.txt:573) |
| `publish_policy`、`read_publication` | 复用 `publish` 的同卷无覆盖移动、查源名消失、两目录同物同步，以及 `recheck_fixture` 的新只读柄复核与 `inspect_access` 的受限令牌检查。正式目标用本案保护槽，复核与暂存同一卷/ID、完整字节和留存访问权。已有目标、跨卷或对象改变均停止。 | 发布者真实的改名权及其边界，父目录删除权、保护后所有写入/删除主体、同步与重启恢复的实际保证。[V3 发布与回读](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RETAINED_PROFILE_SCOPED_WRITER_V3_EXECUTION_SOURCE.py.txt:625) · [暂存与留存权限](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_STAGING_AND_RETENTION_DELETE_BOUNDARY.md) |
| `persist_once` | R63 给出 Grant、Manifest、Commit、Handoff 和回执的绑定。R53 `Evidence.write_once` 的独占创建、写同步和 R22 `consume_start_approval` 的持久消费仅作参考。接入方对每个本案记录独占写入、同步、独立同物原字节读回和确认时点。V3 的日志追加只承担原观测留存。 | 真实排他写权、目录耐久、抗回滚、故障前缀与重启资格。排他创建只排除覆盖，无法单独认证首次创建者。[R63 Commit 与 Handoff](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r63/R63_CC02_QUALIFICATION_AND_RECOVERY_PROOF.json:551) · [R53 独占写](D:/毕业设计/auth-lifecycle/scripts/run_r53_local_main_host.py:453) · [R22 持久消费](D:/毕业设计/auth-lifecycle/src/auth_lifecycle/online_state/dsat_authority_live.py:387) |
| `approve_launch` | 复用 S 的确切规范范围及 R63 的后置批准顺序。适配可验证发布者和实际收件的有界入口，绑定已回读确认的 C 与时钟域。 | 启动批准者与发起者的实际分离、批准原件及允许的取得方式、收件和撤销证据、实际字节费用。[S 启动范围](D:/毕业设计/auth-lifecycle/scripts/run_cc02_pre_writer_recovery.py:389) · [审批来源边界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_APPROVAL_ORIGINALS_CAPACITY_AND_AUTHORITY.md) |
| `child_channels` | 复用 `pipe` 的定向管道及禁父端继承模式。P 只继承独立文件位置的 Policy 只读柄、control 读柄（可兼 stdin）、独立 report 写柄和 stdout、stderr 写柄。由宿主关闭多余副本并记录原因和结果。 | P 的真实五柄继承、句柄方向、只读权和对象连续性。Approval 无路径入参及句柄，需用实际限制条件排除另行读取。[V3 管道](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RETAINED_PROFILE_SCOPED_WRITER_V3_EXECUTION_SOURCE.py.txt:393) · [交接读取实证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_CC02_READ_HANDLE_HANDOFF.json) |
| `create_suspended` | 从 V3 `launch` 移植明确 AppContainer 能力、句柄白名单、创建时进程 DACL、冻结启动环境和挂起创建的原语。适配实际解释器与已保护的 P 副本，保持先验证、后恢复。旧函数包含立即恢复，按两步接口拆开复用。 | 正式运行包、DACL 和源副本连续性，实际进程与句柄权限、无 Job 分配、失败部分创建返回及真正终结的证据。[V3 创建](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RETAINED_PROFILE_SCOPED_WRITER_V3_EXECUTION_SOURCE.py.txt:406) |
| `recover_original` | 沿用 R63 的受信槽定位、原记录重验和同柄读回。恢复核验方独立从受信入口重建本案 D/G/Manifest/C；验收 P 读取或启动还要核本案 Handoff、LaunchAck 和读回链。重新只读打开发布对象，核对卷与 File ID、长度、完整摘要、返回字节及关柄。 | 恢复方的真实读权、撤销或重启后可取得的原件和记录，及正本费用。本次运行中的独立回读和停机后的冷恢复分别取证。[R63 恢复等价](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r63/R63_CC02_QUALIFICATION_AND_RECOVERY_PROOF.json:320) · [来源表与当案绑定](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RECOVERY_SOURCE_TABLE_SCOPE_BINDING.md) |

持久写入责任归实际已核的 S 保管／提交主体，或由其调用且已独立核定的排他提交主体。权源按前缀与单调编号为每案分配独立 Attempt，保护 `authority/<Attempt>` 和对应发布槽。顺序为写端终结 → 发布与同物回读 → Manifest → C 耐久确认 → 接收 L → 耐久认领 Handoff → 创建 P。Handoff 认领是该 Attempt 的唯一持久消费。仅成功创建文件、活期锁、槽名缺失或本地标记均不足以证明使用状态。恢复时先读真实权源的受保护前缀，禁止复用旧 Attempt。消费或进程出生效应已确认或不明时保留占用和现场，停止重复发起；对可独立证明的已提交 Policy 仍承担保管与恢复责任。明确缺项记 INCOMPLETE，效应难以判定记 UNKNOWN。 [R63 前缀顺序](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r63/R63_CC02_QUALIFICATION_AND_RECOVERY_PROOF.json:289) · [丢失启动回执](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_LOST_LAUNCH_ACK_RECOVERY_PREFIX.md)

## 3. RunningChild 逐项接入及两案验收

| S 所需方法 | 直接复用及适配 | 当前缺证 |
|---|---|---|
| `verify_before_resume` | 在创建返回的原进程及线程句柄上核 PID、出生时间、进程 DACL、实际令牌、映像、继承和 Job 状态。复用 `process_fingerprint`、`token_identity` 以及 V3 `same_acl`、`inspect_access` 的限定检查。 | 同柄实际 PID、进程映像与解释器物理身份、从预检至实际加载的 P 源连续性。静态路径摘要需配合真实保护及加载证据。还须核非受信进程无法取得改写、重复句柄或恢复能力。[原生身份查询](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_EARLY_ARCHIVE_NAMESPACE_SOURCE_DRAFT.py.txt:215) · [进程指纹](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_EARLY_ARCHIVE_NAMESPACE_SOURCE_DRAFT.py.txt:261) · [V3 实际访问检查](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RETAINED_PROFILE_SCOPED_WRITER_V3_EXECUTION_SOURCE.py.txt:489) |
| `resume_once` | 复用 V3 原线程柄的 `ResumeThread`，确认先前挂起计数为 1。S 确认 launch_ack、bootstrap 耐久落盘后才可调用，随后关宿主持有的线程柄。 | 与正式 P 的同柄时序及故障结果绑定，返回异常或不明时保留消费、原始错误及活体观察。[V3 恢复调用](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RETAINED_PROFILE_SCOPED_WRITER_V3_EXECUTION_SOURCE.py.txt:475) · [S 的发布时序](D:/毕业设计/auth-lifecycle/scripts/run_cc02_pre_writer_recovery.py:438) |
| `send_control_once` | 复用已核管道方向和关闭约定，用 S 的限定 bootstrap、ALLOW_PARSE 两帧，分别核完整写入。许可发送后关闭唯一 control 写端，子端必须观察真实 EOF。 | 正式两帧传输、写方关闭、短写和迟到完成边界。短写或未知效应停止推进。[交接关闭记录](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_CC02_HANDOFF_CHANNEL_CLOSURE.json) · [P 许可及 EOF](D:/毕业设计/auth-lifecycle/tests/test_cc02_pre_writer_recovery_driver.py:293) |
| `receive_read_ack` | 复用 `drain` 的按请求量预扣、截断前缀及 EOF 区分，适配独立 report 通道和 508 字节请求上限。只在完整 READ_ACK 等于本案原字节构造的目标帧、真实 report EOF 且读回证据持久化后才发 ALLOW_PARSE。 | 正式 report 的独立 EOF、尾随字节判别、超时、分段返回和诊断保全。额度达到时不得用空闲或无数据代替 EOF。[V3 读取守卫](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RETAINED_PROFILE_SCOPED_WRITER_V3_EXECUTION_SOURCE.py.txt:552) · [S 的读回门](D:/毕业设计/auth-lifecycle/scripts/run_cc02_pre_writer_recovery.py:459) |
| `collect_result` | 复用 `collect`、`finish` 的原句柄等待、退出码、末态创建及退出时间、流及所有权证据。P 单独观察进程终点、stdout EOF、stderr EOF，结合已独立证实的 report EOF；适配退出 1 及真实异常组。 | V3 先等双 EOF 并要求合成退出 37。正式接入须证明独立终点和有界收尾，实测确切 traceback、两个 EOF、回收及读回链。[V3 终态](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RETAINED_PROFILE_SCOPED_WRITER_V3_EXECUTION_SOURCE.py.txt:573) · [V3 收尾](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RETAINED_PROFILE_SCOPED_WRITER_V3_EXECUTION_SOURCE.py.txt:674) |

两案逐一验收，从各自独立的只读柄观察同一个已发布卷/ID，验证实际读取原字节、READ_ACK 和许可时序。原始 traceback 必须指向上述 SHA 对应的 **P 第 316 行**资源行数谓词，映射到 **R62 第 191 行**，错误为 `RESOURCE_LIMIT_NOT_APPROVED`。P 第 317–318 行是意外通过谓词时的阻断，触及即偏离预期。仅退出 1 或同名错误不足以判定通过。独立核实 `Approval=UNREAD`、`approval_observed_bytes=null`、Writer/Job/业务路径未进入，并核实独立恢复读到同案的完整原字节。外层负责从鉴权失败开始的整个证据前缀，涵盖 S 在 try 块之前调用 `authorize_attempt` 的失败，以及两个上下文的异常退出。只处置确认归本次且授权的进程及资源。 [P 谓词与阻断](D:/毕业设计/auth-lifecycle/tests/test_cc02_pre_writer_recovery_driver.py:302) · [原验收反例](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_EXACT_PRE_WRITER_REFUSAL_ACCEPTANCE.md) · [S 外层调用](D:/毕业设计/auth-lifecycle/scripts/run_cc02_pre_writer_recovery.py:491)

## 4. 最小源码范围与静态验收

唯一拟议新增工程文件为 `D:\毕业设计\auth-lifecycle\scripts\cc02_windows_host.py`。文件尚未创建，`bytes=null`、`sha256=null`。范围限定为 `WindowsApprovedHost` 的上述 12 个接口方法、`WindowsRunningChild` 的上述 5 个接口方法、只由已资格化宿主调用的 `run_authorized_case`，以及该文件内供这些方法使用的 Win32 绑定、拥有对象的上下文和有界记账辅助。由该入口向 S 现有 `run_case(case_name, host=...)` 传入合格宿主。P、S、R62、V3、既有入口保持原字节。源实现复用表中的已有原语及合同，此项范围限定于两个早拒绝案，无默认宿主或命令行批准来源。若权源、存储或必须保留的原记录要求改动 P/S、增加工程文件或改变记录协议，需先重审相应范围。 [S 唯一接入点](D:/毕业设计/auth-lifecycle/scripts/run_cc02_pre_writer_recovery.py:491)

未来静态验收应逐项检查以下内容。

1. 仅新增上述文件，报告长度、SHA-256 和源码引用。核 AST、差异及冻结输入哈希。核全部接口参数、返回值和错误前缀与 S 一致。预算、批准或原生回证缺失时，在对应有副作用操作前返回。
2. 逐案追踪从真实授权到原件捕获、确认提交、接收 L、持久唯一消费、挂起验证、一次恢复和两路交接的完整支配关系。检查时钟和额度门覆盖后续操作，异常分支只保留已证事实，所有权不明时保持该状态。
3. 静态核对发布只允许同卷无覆盖，确认使用卷号与完整 File ID、同一进程句柄和各自 EOF。验证无 Approval 输入能力，出口只接受冻结的拒绝位置与独立原始证据。静态核对只证明这些检查存在，实际权限和运行效应另取证。
4. R63 的通用 Handoff 示例使用完整 Run ID，当前早拒绝范围已采用 `run_id:null`。需在 D 中明确 S 已存的 `read_ack_wire` 与 R63 恢复验收所用 `read_ack_v1` 的对应关系。若仍要求独立记录，先确定写入责任与实际 A/M、R2、R6、R7 账。独立批准、失败原文或耐久记录的容量以真实格式核定。 [R63 通用记录](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r63/R63_CC02_QUALIFICATION_AND_RECOVERY_PROOF.json:572) · [早拒绝范围](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_TWO_CASE_BOOTSTRAP_GRANT_SCOPE_DRAFT_V1.md)

## 5. R1–R8 计费分工与准入缺项

S 负责协议消息、Grant 及各持久记录的已知元数据收费。宿主对 Win32、原件、验证、加载、协议 I/O 和资源所有权按**实际动作前预扣、失败保留**记账。独立外层监督者计入自身开销并验证总量和收尾。每案只许经独立批准的一次 P 尝试。每案单外层，保管写端实际终结及回收后才允许 P 阶段。旧候选预算只能做对账，正式八项批准全部待定。 [R62 八类定义](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:18) · [逐案账](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_PER_ATTEMPT_RESOURCE_LEDGER.md)

| 类别 | 计费责任与口径 | 正式审批尚缺 |
|---|---|---|
| R1 控制和注入 | 宿主与独立外层记每阶段创建、校验、恢复、收件和故障收尾。保管写端和 P 串行，各至多一次创建和一次恢复，零自动复跑。 | 实际动作表、失败切点、外层资格、故障与撤销范围。 |
| R2 读取请求及调用数 | 宿主、受限进程和外层分别报已发请求、元数据及所列调用。三帧接收含 EOF 预算共至多 1,601 字节（P 的 bootstrap 841、许可 251、控制尾读 1，加 S 的 READ_ACK 及尾读 508），另计 P 的 Policy 请求 8 字节，该组共 1,609 字节。其余另计原件捕获、发布回读、独立恢复、来源、实际加载、诊断四流和退出。 | 确定真实来源、真实加载和控制/恢复的费用，含调用层定义和失败上界。旧具名每案 33,134,657 字节、在 32 MiB 下余 419,775 仅为历史模型，10,000 调用也只是候选。 |
| R3 活期资源 | 宿主及外层按拥有者计管道、进程/线程、令牌、记录文件、目录和安全描述符等；继承端单独计峰值，确认释放后才从活期计数移除。 | 实际继承表、错误时部分创建、排他槽及独立观察者的完整峰值。 |
| R4 目录 | 有权保管者逐案核真实路径及对象，计 authority 和 published 案槽，以及暂存、失败证据、预先准备或额外目录按批准归属计费。 | 各案排他目录的写入者、创建额度、清理责任及真正落点。 |
| R5 内存 | 外层核 S、当期活子进程和观察者的峰值，含管道缓冲、编码/异常组和暂时共存的副本。 | 真实工作集、提交量、瞬时放大和异常路径界。 |
| R6 累计写入 | 宿主及外层计原文、同步写入、全部控制帧、回执与原始诊断的管道和各持久副本。生产侧须单独计量，接收上界只覆盖接收请求。 | 写端传输与生产方日志上限、失败前缀、关柄和持久复制的实际计费。 |
| R7 证据留存 | 保管者合并逐案和共同证据、临时副本、失败前缀及历史保留。若共同使用预算，B 执行期间叠加 A 必须留存的内容。 | 真实批准原件、寻址与正本、失败和双案共存峰值。全局 2 MiB、原 A 包络及 S≤128,000、C≤4,096、M≤4,096 保留，B–H 独立适配仍待证。 |
| R8 时限 | 独立外层核真实时钟、Commit 后独立批准等待、运行、进程与管道独立终点、超时处理及最终所有权。 | 有界调用与可信外层截止、无法取消或迟到 I/O 的事实与保全，确认外层也按合同退出。V3 的观测时长只覆盖其旧合成范围。 |

S 的 `metadata_reserved_bytes` 须由实际合同计算。旧式 **3,880 + A + U ≤ 4,096** 中的 A 是具名批准、时点及定位开销，U 为其余当案元数据，不能替代最终费用证明。任何无法保全的必要记录、失去回收所有权或不明 I/O 均停止后继动作并登记相应前缀。 [原始决定计费](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_APPROVAL_ORIGINALS_CAPACITY_AND_AUTHORITY.md) · [R2 调用层](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SUPERVISOR_R2_NAMED_OVERHEAD.md) · [R8 与独立终点](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_INDEPENDENT_TERMINAL_AND_R2_ALLOCATION.md)

## 6. 待审决定

**决定项** `CC02_WINDOWS_HOST_INTEGRATION_SCOPE`。本版可以确认上述单文件边界。实际接入能否获准取决于一份有权主体出具的**实际宿主权源与持久槽资格记录**。同一记录应绑定 S 和发布、提交、恢复主体的实际保护条件，D/Grant 的认证入口与按案签发方式，Commit 后独立 L 的受控入口和时钟域，以及 P/解释器的保护和加载证据。随后据此归集缺失的记录语义、R1–R8 上界及实测责任。此处需要的是可核来源与资格，不需要在代码审签前实际签发某案 Grant、消耗 L 或运行两案。若选择独立身份或权限改造，先明确其外部范围。 [当前角色与待批项](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/HUMAN_APPROVAL_BUNDLE_CURRENT_V4.json) · [现有 Commit 隔离边界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_COMMIT_WRITER_TOKEN_BOUNDARY.md)

可直接回复以下三行。填入交付时给出的本文件完整 SHA-256。

~~~text
CC02_WINDOWS_HOST_INTEGRATION_SCOPE=APPROVE
SHA-256=<本申请完整 SHA-256>
APPROVAL_SCOPE=仅确认单文件边界和静态验收判据
~~~

若要求修订，首行改为 `CC02_WINDOWS_HOST_INTEGRATION_SCOPE=REQUEST_REVISION`，第三行写 `REVISION=...` 并附合格来源位置。若拒绝，首行改为 `CC02_WINDOWS_HOST_INTEGRATION_SCOPE=REJECT`，可附原因。未收到决定时仍为 UNDECIDED。即使确认本版边界，宿主实施、保护副本发布、ACL 变更、原件读取、正式 Grant 生效及运行仍需分别审签。候选导入、执行、测试和 V3 重跑在本轮均为 0。
