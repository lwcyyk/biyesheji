# CC02 同一外层的阶段边界与待批恢复

旧合成记录已证明同一外层可以按顺序接管保管写端、发布原件，然后接管独立读取端。正式两案多了一条必须核验的边界，即 Policy Commit 完成后，才能对该实际 Commit 核定独立执行批准。前一轮资源账不能把这段等待或重启成本假定为零。 [旧合成记录](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_CC02_TWO_FIXTURES_COMPOSED_HANDOFF.json) · [原逐案预算](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_PER_ATTEMPT_RESOURCE_LEDGER.md)

## 1. 已证的单外层能力

重新核对历史合成记录的两案和对应源。每案都在同一外层脚本中先取得保管写端退出 37 及 stdout EOF，然后封存、同卷移动、同步两个目录并核对 File ID 与逐字节内容，随后才创建不同 AppContainer SID 的读取端。两次写端与读端分别为 PID 35324→35388、34252→12952，两对创建时刻和实际阶段均满足该顺序。读取端对同一个发布对象给出解析前确认，也实际退出 37 并观察 EOF。原记录共四次诊断子进程、零目标执行、零正式 Grant，临时对象和 profile 均已回收。 [两条实际轨迹和归档脚本](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_CC02_TWO_FIXTURES_COMPOSED_HANDOFF.json)

该证据支持单一外层的句柄与阶段控制。样本发布后立即进入合成读取，没有现实的决策等待、正式执行批准、消费记录或 R62 目标 P。运行同一个程序或使用同一个具备目录权限的主体，不会让保管 Grant 自动取得执行权限。R64 允许同一已有受信主体分别承担这两项职责，前提是分别核定来源、角色和权力边界。 [R64 独立权源](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r64/R64_CC02_BOOTSTRAP_GRANT_DRAFT.md:19)

## 2. 最早可安全恢复的边界

按 R63/R64 保持以下先后。任何实际批准都要核对原件、精确范围和有效期，状态名只用于说明现有证据。 [R63 Handoff 顺序](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r63/R63_CC02_QUALIFICATION_AND_RECOVERY_PROOF.json:289) · [R64 时序与失效](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r64/R64_CC02_BOOTSTRAP_GRANT_DRAFT.md:40)

| 已确认的 durable 前缀 | 可判定的事实 | 续行、停止与所有权 |
|---|---|---|
| 已核保管权限；写端尚未确认结束 | 只具备被批准的保管作用域 | 保留已核写入与异常。写能力和进程终结未知时不发布，也不发起 P。 |
| 写端及所有写端点已闭合；发布身份与落盘状态符合合同；Policy Commit 存在；还无 Handoff | 可形成对应实际 Commit 的待审执行范围。可信权源控制下，本案尚未消费执行名额。 | 可等待独立执行决定。如果外层退出，恢复者须从受保护原件重建已批准保管状态、实际 Commit、旧资源支出及当前授权。此时不得以计划 PID 或先前批准占位符代替决定。 |
| 已确认另行批准；Handoff 已耐久消费；P 出生回证缺或不明 | 该名额已消费，P 的实际出生仍为 UNKNOWN | 保留真实前缀并按拥有的对象清理；禁止沿同一名额重复启动。不存在回证时不能登记为零出生。 |
| P 有实际出生和原件读取回证；缺少完整拒绝、退出或 EOF | 已验证的前缀可以独立保留 | 保持准确 UNKNOWN 或 INCOMPLETE。不能把截至此时的完整部分或一个退出码作为整个验收通过。 |
| P 拒绝、退出、各证据端点关闭及恢复读回全部相合 | 才能证成该案预期的可恢复早拒绝 | 继续保全原件与消费事实，按原留存权源处理。 |

旧独立消费实验已实际得到两条轨迹。两条的全部持久消费标记逐字节相同，SHA-256 均为 `618c83db77636cc0b475b83e1a81dcfc185ca605babf22887bcf3cf3bb7f9b79`，却分别实际出现 **0 和 1 次**效果进程创建。即使历史程序处在同一宿主，崩溃后单看消费标记仍不能区分两条轨迹。恢复规则只允许在可信记录证明未消费、未进入允许创建的分支时继续；消费已确认或不明时保持防重。 [旧实际崩溃对照](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_CC02_CONSUMPTION_AND_LAUNCH_GAP.json)

## 3. R8 的真实起点

若一份成功验收用的总时限从保管前开始，并含人工确认等待，所需时间至少是保管及 Commit、审批等待、P 发起与实际退出和收尾之和。R63 的真实独立决定可以在任意较晚时间到达，也可以缺失。故这种时限不能无条件保证成功完成。实际只可在预算内闭合，或在未收到有效决定时按正式超时和未执行规则处置；Windows 各 API 及收尾仍需要单独的可证边界。

若正式范围将 P 时钟起点定在 Commit 已确认且独立执行批准生效之后，仍须单独记录之前保管和等待的时点与额度。只有明确按这两个阶段分别审定，才能以 P 时段签发相应时限结论。整案耗时须包括两个阶段及等待。两案不得使用超期 Grant，遇到时钟域未知或撤销同样按原规则停止。 [既有阶段与时钟证明索引](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/EXECUTION_LOG.md:608)

冻结 R62 还有一个具体断点。这两案的预期拒绝发生在 `admit` 的资源行数检查。它早于 `validate_limits` 及 `entered_main` 的 `Meter` 构造，故该分支的归档、启动及早期超时证据完全依赖已核外层。不能从 P 的预期异常回推它运行了后续的计时器。 [预期拒绝点](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:182) · [Meter 构造点](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1276)

## 4. 等待后恢复的 R2

旧账具名逐案 R2 为 **33,134,657**，余 **419,775**。本轮起始活动锁为 **603,834 字节**，SHA-256 为 `93054c5eed68f70352ba054537d0a6f6e7d0298dc5df3c1477ea758f31285773`。若外层退场后再按旧方式完整重开一次，仅把这一版锁的 **603,835 字节**请求加到具名预留，总量即 **33,738,492**，超 **184,060 字节**。后续独立重新打开的来源和失败成本尚未加入。数值适用于这份实物锁和之前的具名模型，绝非对一切可恢复模式的下界。 [原逐案余量](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_PER_ATTEMPT_RESOURCE_LEDGER.md) · [原完整锁读取](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RETAINED_PROFILE_SCOPED_WRITER_V3_EXECUTION_SOURCE.py.txt:79)

恢复还必须继承已占额度。旧 V3 先读取分派前的十项控制输入，随后进入 `run` 才写入意图记录，所以没有意图记录也不能推出零读取。后续读计数在 `self.result` 内累加，到 `QUALIFIED_BEFORE_CLEANUP` 或 `FINAL_STATUS` 才把该状态写入日志。新进程内存计数为零，无权从旧已用量扣回任何字节。若外部授信在阶段开始首个受计费动作前真实批准并固定该阶段最大支出，恢复时对已发起阶段保留全额，随后要求“已保留的前一阶段额度＋实际新阶段已发出请求 ≤ 整案额度”。在每个请求都先验限的前提下，逐步累加可证整个已运行前缀不超限，无须把未证明的中间调用当作零。阶段开始事实及额度须能够在旧进程退出后继续核验。在分段范围另获审批以前，此为条件证明。 [旧宿主分派前读取](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RETAINED_PROFILE_SCOPED_WRITER_V3_EXECUTION_SOURCE.py.txt:79) · [旧有日志提交点](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RETAINED_PROFILE_SCOPED_WRITER_V3_EXECUTION_SOURCE.py.txt:727)

## 5. 下一项

把阶段仍用一个外层视为已获普通合成支持的工程路径。下一项明确并冻结**实际执行决定等待的时钟起点和保管 Commit 的可恢复交接**，再从已封存权源核定合法续接需要读取的精确字节数。如果时限允许进程跨等待留存，要证明此时持续可信、在场的具体对象与资源；如果外层离开，必须在 419,775 的具名余量内继续，或另用正式批准粒度和独立费用证明。完整重复旧整锁读的当前算式已经失败。两份正式归档原件、派生文件、八类资源与真实授权仍待核定。本轮未运行目标或读取实际原件。
