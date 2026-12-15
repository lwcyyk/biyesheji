# CC02 四阶段失败日志分支与引导来源复核

固定四阶段顺序及 Probe V5 的事实与验收保持。本文补齐一个不扩大 R6 尾部预留的封存分支上界，核对实际已装 PowerShell 包，并排除把专用回执写能力直接交付默认普通监督进程的做法。本轮未启动四阶段。 [上一轮预算与源观察](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_BOOTSTRAP_AND_WRITE_BUDGET_REVIEW_V1.md)

## 大回报与未确认追加的互斥

Runner 的 `Invoke-Phase` 先保存 `pending`。它只在原进程终态、双路 EOF、退出 0 等成立且 `frame.StderrLength==0` 时调用阶段日志追加。该调用返回后才清除 `pending`。任一阶段无法确认都会停止，之前能进入后续阶段的日志前缀已经完成写入并同步。故本阶段的失败若进入了追加调用，末态回报中的 stderr 长度为零。按冻结 `Frame.Render` 工作区，即使 stdout 达满，含完整外层字段的回报仍至多 **824 + 10,924 + 32 + 4 = 11,784 字节**。较大的回报蕴含非空 stderr，此阶段的正常日志追加尚未发出。在原结构中两类在尾部都可达，只有较小的一类需要继续容纳上一笔追加效果不明。 [阶段顺序与写入](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_RUNNER_V9.ps1:1129) · [帧工作区与编码](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_RUNNER_V9.ps1:830)

对较小的分支继续采用独立双写。保持失败前缀、原 journal 的不明状态和两路 EOF，避免在已有不明追加后依赖新的 JSONL 行可解析。较大的分支可由唯一受信 Runner 在已核成功前缀的 `after.json` 中写一条完整末态记录，合并原最终状态与失败前缀，同一柄写后同步。小型元数据通过已经互认的控制管道传送，包含固定的物理对象绑定、字节偏移、长度、SHA-256 和结束状态。使用 `pending` 同一 `Wire` 可保留 stdout、stderr 的原始字节，经 Base64 可完整恢复。按含符号十进制及安全 ASCII 标签核算，Phase 头和联合最终头的 320、300 字节分配足够。即使两路均达到编码宽度，组合形状至多 98,981 字节，仍可沿用 99,168 的硬门。保留已有 `cc02-final-1` 字段和可核原位前缀。 [最初对 after.json 的保全义务](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_PREPARE_AND_LAUNCH_READINESS_V1.md:53) · [原最终字段与补回分支](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_RUNNER_V9.ps1:1445)

独立 Supervisor 在工作段打开独立读位置的同物只读柄，与创建者核对卷和 File ID，前置锁定真实目录和分享。Runner 是唯一正文写者。末态先确认原进程柄终止、两路真实 EOF、无未结写端，再从已核偏移一次读取 `length+1`。短读、长度余字节、摘要或任何同步／所有权不明进入 UNKNOWN，保留现场。用一次位置读取替代旧正文管道接收。正常正文与stderr/stdout字段保持可单独验证，同时固定回执记录该原位范围和独立终态。未确认退出时不分配大接收区，独立回执可报告未决状态，日志已知前缀保留在原对象。关闭不能冒充 EOF 或终止。 [同打开对象共享游标的已有反例](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_WITNESS_OBSERVER_CURSOR_AND_APPEND_BOUNDARY.md) · [原终态与 EOF 顺序](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_SUPERVISOR_V3.ps1:294)

| 失败路径 | R6 核心上界 | 余量／131,072 |
|---|---:|---:|
| 小回报维持原双写，至多 11,784 字节 | 21,916 + 8,192 + 2×11,784 + 96 + 816 = **54,588** | 76,484 |
| 大回报一次写合并后的原末态，独立回执只付定位字段 | 21,916 + 99,168 + 80 + 48 + 896 = **122,108** | 8,964 |

21,916 为四份 5,479 字节 Probe 输出。大分支的 80 字节控制帧容纳认证状态与摘要，48 字节给 ACK。卷和 File ID 在工作段绑定，896 字节独立回执容纳原 816 和至多 80 字节定位字段。比较使用同一双 EOF、失败记录原文、独立终态和授权模型，未扣已发失败请求。这是核心条件上界，引导的独立写量仍须逐项合入。无可用的只读锚或受保护回执时不能用这两个数签运行票。 [既有 R6 写量](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_BOOTSTRAP_AND_WRITE_BUDGET_REVIEW_V1.md)

R2 条件尾调用仍为 **82 + (27−1) + (19+1) = 128**。合并一条 journal 维持原写一次和同步一次，去掉 Runner 的整段管道写。独立位置读替换一次整段管道读，另付只读锚关闭。以下每项都是条件：终端摘要进入一次 80 字节消息内，接收一次取得完整消息，原两路 EOF、原进程等待和小回执同柄读回均有账，且没有第二次挂账读取或追加。已有源码的控制帧是 48 字节，原路径尚未提供这个终端收发。工作段的安全锚在原 19 次之外需实际分配，单算 Worker 一次 File ID 和两项收发，以及 Supervisor 一次接收、打开、File ID 和 ACK，已有七项，最终路径、目录保护和失败释放另外核证。晚段已无调用余量。 [旧条件尾调用](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_DIRECT_DURABLE_ENVELOPE_STUDY_V1.md) · [现行控制帧声明](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_RUNNER_V9.ps1:765)

## 源码门前的固定对照

对照输入族是具有有效原成功前缀、当前阶段 `pending`、已终止且 stderr 为 `0…65,536` 个公开字节的故障记录。度量是 R6 明示写请求与额外受保护物件数，并要求相同的可重建原字节。65,536 个 stderr 字节经 Base64 至少 87,384 字节。在必须跨管道完整传送后再持久化的策略里，该实例至少多付这一遍正文。对允许直接原位存证的最强常规文件处理法，追加一次再由独立读者绑定摘要，同样可只付一遍。复用现有 after 文件与单次落盘的最强成熟方法一致，现阶段没有证成严格分离。这里只核边界和费用，未编写候选机制。若已有不明日志尾，当前源码给出的 11,784 上界让小分支可以保留独立副本，无需把该损坏尾再当作权威定位源。

## 实际来源和写能力资格

- 本机 OS `10.0.26200.0`。实际 `OpenAI.CodexPrimaryRuntime.v26-1116-1210-0` 版本 `26.1116.1210.0` 的 `AppxManifest.xml` 为 1,017 字节，SHA-256 `0b1dfd8ba20400dc2de725039a809ac98815220d504b3a4970c11f10e16a6a4a`。声明 `Framework=true`、`Content Enforcement=on`，应用入口数为 0。签名和代码完整性目录文件存在。实际 `AppxBlockMap.xml` 为 5,720,384 字节，固定 `dependencies\native\powershell\pwsh.exe` 的唯一表项为 301,360 字节、五块。微软的应用包完整性规则支持包启动前的保护。现有入口却以绝对路径使用 `runas`，旧回证未记录该子进程的包图或证明直接调用承接框架完整性校验。包元数据给出了一个可追查来源，无法直接把现有正常读量减去 301,360。 [微软 MSIX 完整性](https://learn.microsoft.com/en-us/windows/msix/desktop/tamper-protection) · [微软包签名与完整性](https://learn.microsoft.com/en-us/windows/msix/package/signing-package-overview) · [原启动边界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_DESCRIPTOR_ADMISSION_V2_ENTRY_EXECUTION_PACKAGE_V1.md:25)
- 受保护 `after.json` 可继续由实际提升 Runner 创建，普通方只获得读能力。对另一个由普通 Supervisor 持有的专用可写回执，保护文件路径还不足以说明已打开的能力在实际进程内独占。同机既有 R62 模型读取真实普通诊断进程默认描述符，实见当前普通主体有 `PROCESS_DUP_HANDLE`、VM 写和 `WRITE_DAC`。原 CC02 Supervisor 走标准进程启动参数，尚无目标进程安全描述符和实际访问矩阵。非继承句柄和命名管道互认尚不足以排除同账户并行进程取得该写能力。下一份可执行范围需由受信启动方保护实际回执持有者的进程和初始线程，并核同账户旁支的复制、内存写和改权拒绝，或由现有可信保管方独占可写回执柄并明确 R1／R3 角色开销。该缺项仍为 UNKNOWN。 [现机过程 DACL 模型](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_R62_PROCESS_DEFAULT_HANDLE_TABLE_ACCESS.json) · [原 Supervisor/Worker 启动](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_DESCRIPTOR_ADMISSION_V2_ENTRY_HOST_V6.ps1:331)

R6 核心的分支余量、旧 R2 固定上限和故障影响已分别登记。正式单次票继续待安全回执持有者、实际装载连续性和全部引导资源合账。本轮仅用了来源读取、静态推演和公开文档。四阶段、凭据读取、登录、保护副本重发和准备区改动均为零。
