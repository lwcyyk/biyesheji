# G2 工程方法与可复核证据

本稿供《面向用户与 AI 智能体的全生命周期密码与凭据管理系统》论文的工程验证章节使用。研究问题是在丢失回执、启动结果不明及受限资源下，独立验收者能够根据哪些证据判断凭据相关操作是否得到授权、是否开始、读到了什么，以及何时确立终态。研究对象包含 CC02 两个预 Writer 案及其前置资格、CC01 容量与资源合同、G4 实际加载来源、Native Job 与定向回归。实验结论按实测、静态核验、条件证明及未证登记。截至本稿生成，BindOnly 执行包已取得一次批准，现场运行结果待收取。 [当前目标与审批](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/GOAL_STATE.json) · [五里程碑与原验收范围](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ACTIVE_MILESTONE_EVIDENCE_INDEX_V1.md)

## 架构与信任边界

凭据生命周期系统在执行端区分人类研究者或授权方、由其委托的执行主体，以及能够独立核验对象与执行结果的观察者。授权主体决定能否读取、保管和发起动作。Windows 安全主体、确切程序版本、卷号、File ID 和真实进程句柄支撑动作归属。AI 智能体发出的任务请求只在受信授权映射到具体角色、对象和动作后进入执行范围。G2 的验证针对这条授权和证据链，现有实测覆盖若干 Windows 组件和合成路径。 [两案授权草案](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_TWO_CASE_BOOTSTRAP_GRANT_SCOPE_DRAFT_V1.md) · [宿主接口及证据责任](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_WINDOWS_HOST_INTEGRATION_REQUEST_V1.md)

| 角色 | 持有能力和可观察事实 | 当前证据 |
|---|---|---|
| 授权方及目录管理者 | 签发与撤销案别授权，确定物理根和保护策略。正式执行批准在真实 Commit 后单独取得。 | 两案研究用途与目录职责已登记。实际 Bootstrap Grant、发布权源及各案时间域待证。 [两项角色决定](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FORMAL_ROLE_BINDING_V1_DECISIONS.json) |
| 保管写端与 S | 保管端发布同卷、不可变原件并确认同步。S 按案核验 Grant、物理 ID 和持久记录。能读取同物原件和能重启 P 是两项独立判断。 | 受限 AppContainer 的合成保管已有实测。正式槽排他写者、真实宿主权源和失效处理待证。 [资格审查](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_WINDOWS_HOST_QUALIFICATION_REVIEW_V1.md) |
| P 与后续 Writer | P 只在受权范围内取得 Policy 读能力和有限控制端。两案在资源行数谓词处结束，预期 Approval 未读且 Writer 未进入。 | 派生 P、S 和 R62 基线已作静态差异及来源核验。正式保护副本、宿主接线和两案动态回证待证。 [源码与差异](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_TWO_FILE_IMPLEMENTATION_V1_STATIC_ACCEPTANCE.json) |
| 独立观察者与恢复读取者 | 从原进程句柄观察真实终点，分别确认标准流 EOF，保留实际原始前缀。按当案恢复授权从所绑定的保护槽读取原件。 | 合成组件和失败对照有原始记录。正式运行中的继承、读回、总时限和最坏分支仍需实测。 [外层终态与读取预算](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_INDEPENDENT_TERMINAL_AND_R2_ALLOCATION.md) |

### 威胁模型

- **角色或对象替换。** 同名文件、相同内容和复用的 PID 都可能对应不同物理对象或进程实例。读写证据分别绑定卷号、File ID、精确长度、SHA-256 和持有句柄的区间。进程归属使用实际创建时刻、映像、主令牌和原句柄终态。同账户权限足以修改文件时，单个 DACL 读回仅能证明当前访问控制描述。证据仍需说明谁持有写能力、谁可以保管，以及何时已确认写端释放。 [实际持有者与反例](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_WINDOWS_HOST_QUALIFICATION_REVIEW_V1.md)
- **重复消费与重启歧义。** 进程可能在耐久占用后、完成启动回执前退出。具有可验证归属的 Handoff 可以封住该案后续启动，缺少独立出生回证时保留实际效果为 UNKNOWN。无覆盖创建排除覆盖已有对象，仍须证明首次写入者有权、记录持久及重启后可读。正式耐久证明的故障模型须覆盖实际主张，进程重建证据用于进程级结论。 [消费与恢复条件](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_LOST_LAUNCH_ACK_RECOVERY_PREFIX.md)
- **拒绝误归因与诊断截断。** 同名异常可由多个门产生。读取到 Policy 的记录、未读 Approval 的状态和非零退出可能同时出现，但仍有多个解释。验收需要同案、同物、同版的原拒绝位置和完整原始诊断。EOF、进程退出和持久封存分别取证，故障时按已收到的原始前缀报告。 [拒绝对照](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_EXACT_PRE_WRITER_REFUSAL_ACCEPTANCE.md) · [丢失回执边界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_LOST_LAUNCH_ACK_RECOVERY_PREFIX.md)
- **资源计费或运行来源漂移。** 候选源和受限运行配置可以在启动、映射或读取时变化。来源核验覆盖实际加载对象，资源使用按请求、同时存活和关闭条件计费。超过额度或结果未知时截止后续动作，独立保留已证明的事实。 [G4 实际来源判据](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_FOUR_ROLE_D_ACCEPTANCE_MATRIX.md) · [正式 R1–R8 分工](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_WINDOWS_HOST_INTEGRATION_REQUEST_V1.md:63)

## 正式尝试的状态机与验收

两案各有独立授权、记录和源对象。每个验收状态只由本案所需的对应证据触发。失败可使后续状态未知，之前已经独立确认的保管事实仍可保留。 [R63 完整合同](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r63/R63_CC02_QUALIFICATION_AND_RECOVERY_PROOF.json:289) · [两案顺序与权源](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_TWO_CASE_BOOTSTRAP_GRANT_SCOPE_DRAFT_V1.md:17)

| 状态推进 | 必需证据 | 缺项时可发布的结论 |
|---|---|---|
| 资格确认 → 获准保管 | 本案 Grant、受信主体、对象真实身份、时钟及有效范围。 | 撤销、过期或来源未知时停止，记录实际前缀。 |
| 保管 → Commit | 经独立确认的同卷无覆盖发布、已核原字节、已同步的 Manifest 和 Commit。 | 已确认的保管与可恢复字节可单列。提交效果不明时禁止发起 P。 |
| Commit → 启动许可消费 | Commit 之后的独立批准绑定此次记录，Handoff 耐久占用。 | 已确认消费只允许推出当前案不可再发起。进程效果独立核定。 |
| 消费 → 出生及实读 | Launch Ack、原句柄、P 的同对象读取、READ_ACK、其 EOF 和受信的 ALLOW_PARSE。 | 缺出生或读回证据时完整尝试保持 INCOMPLETE 或 UNKNOWN。 |
| 实读 → 预 Writer 拒绝 | 派生 P 第 316 行对应 R62 第 191 行的拒绝、Approval 未读且无观测字节、Writer 未收到、两流真实 EOF 和原句柄退出。 | 同名错误可在其它门发生。缺确切位置时保留原诊断，拒绝归因待证。 |
| 预 Writer 拒绝 → 独立验收 | 恢复读取者从当前案批准槽实读完整 7 字节，与 P 所读同一物理原件逐字节比较，核清关闭及资源。 | 只确认保管时标记保管恢复层，完整验收保持开放。 |

## 同等观察能力下的对照

**拒绝归因。** 取合法 JSON `{}` 后附 37 个 ASCII 空格，另取 `{"resources":[{},{},{},{},{},{},{},{}]}`。本轮对两份合成文本在内存中复验，均为 39 字节，解析后资源行数分别为 0 和 8，第二份首项缺 `resource_id`。由冻结分支可导出两个拒绝位置。对只看异常名称、Policy 捕获长度、Approval 未读和 Writer 未收到的观察接口，这组输入给出相同投影。确定性归因器在这两种情形至少误判一次。已归档的对照证据支持此观察接口的信息下界。成熟实现若同样拥有物理输入绑定、可审版本和完整诊断，也能区别两种情形。现有材料支持验收证据充分性的结论，独立方法优势待同能力对照。 [原反例和冻结分支](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_EXACT_PRE_WRITER_REFUSAL_ACCEPTANCE.md)

**消费归因。** 允许 A 和 B 自由排序时，历史 `(1,0)` 与 `(0,1)` 的累计值均为 1，本轮在内存中复核了这一映射。仅保留累计值的接口无法正确恢复两案各自是否已消费。受信的逐案事务认领或独立耐久记录是同能力基线。位图在可信存储条件下保留案别区别，首次认领的独占性仍需另外证明。相同 Handoff 下 0 或 1 次实际出生的旧普通样本说明，消费持久性与启动效果还需分别观测。 [两案状态反例](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_DURABLE_CONSUMPTION_COUNTER_AND_BITMAP.md) · [已观察到的旧合成效果歧义](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_CC02_CONSUMPTION_AND_LAUNCH_GAP.json)

若后续主张独立创新，实验先冻结相同授权、输入族、失败模型、资源和观察接口，再比较尝试归因错误率、请求字节数、留存峰值和截止时间。成熟的事务式逐案记录与同物诊断可作为候选基线。严格差距须在同等能力下成立，本稿将已见两组对照保留为接口反例。

## 资源结论与复现资料

| 证据 | 可引用结论 | 适用边界 |
|---|---|---|
| CC01 Producer-A 容量 | 在批准的资格子域 S≤128,000、C≤4,096、M≤4,096，`2S+C=260,096`，`5S+C+2M=652,288` 字节。 | A 侧为条件证明。B–H 共存、真实外部产物及失败留存须另合账。 [批准记录](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r61/R61_CC01_APPROVAL_DECISION.md) |
| 旧 Hex 表示反例 | 当 p=1,048,576、a=210、C≥571，`C+2(p+a)≥2,098,143`，超 2 MiB 991 字节。 | 条件排除，输入位于已批准资格子域外。 [R60 容量证明](D:/毕业设计/research_g2_dsat_implementation/2026-11-17_r60/R60_FINAL_DECISION.md:25) |
| 描述符与四阶段合成容量 | 描述符 R2 静态组合正常 612／896、收尾 127／128 次，尾部请求读上界 520,048／524,288 字节。合成 V5 的另一运行范围为正常 892／896、收尾 128／128 次，具名缓冲峰值上界 247,027 字节。 | 静态守卫和条件上界。两套范围分别选定独立主体、路径和动作，实际调用与外部观察仍须计入所用范围。 [描述符账](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/FINAL_ACCEPTANCE.md:1008) · [四阶段账](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/FINAL_ACCEPTANCE.md:968) |
| G4 四角色读取边界 | 具名旧路径在全量复读条件下至少请求 34,745,804 字节，比 32 MiB 高 1,191,372 字节。部分普通冷启动和受控文件有实际样本。 | 固定计费模型的条件下界。正式四角色的实际映射、隔离前缀、独立终点和完整 G4 仍待证。 [全量总账](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/FINAL_ACCEPTANCE.md:14) · [实际加载验收矩阵](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_FOUR_ROLE_D_ACCEPTANCE_MATRIX.md) |

独立复核者先校验审批票、源码版本及运行命令的精确原字节，再根据实际拥有的句柄和独立回证复核从创建到终止。BindOnly 的一次执行使用已批准执行包和冻结 ID `326dac2b162d4a4187697722ba52dd0c`。结合 `binding.json`、两份原始流与 `final.json` 验证同一绑定摘要、实际普通／提升主令牌、原句柄出生和退出时间、EOF、登录计数和源守卫。失败或文件不全时留存原有文件及已获确认的事实。该票的登录额度为零，后续驻留取证、保护稿发布、四阶段验证和正式两案另用各自批准。 [冻结执行包与 argv](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_DESCRIPTOR_ADMISSION_V2_ENTRY_EXECUTION_PACKAGE_V1.md) · [本机命令及收件检查](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ACTIVE_MILESTONE_EVIDENCE_INDEX_V1.md)

Native Job 的复核保留 P 和三个子角色的真实出生、R/O/I 归属、Barrier、停止、独立退出和所有权。定向回归保留当前版本的 14 个模板、20 个变体、原始产物及独立 Oracle。原始运行批准、版本、操作计数、终态及证据清单是论文结果表的来源。当前相关正式运行仍为待证。 [Native 出生边界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_W_BIRTH_AND_JOB_ATTACHMENT_BOUNDARY.md) · [定向回归 Oracle](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_14X20_ORACLE_AND_RETAINED_OUTPUT_AUDIT.md)
