# CC02 四阶段启动来源与失败写入复核

四阶段尚无可执行票。本轮从原源码重算正常明示读量，现场只读查看已装 PowerShell 7、研究目录及合成保护区，并核对失败报告从生产到封存的写量。计算使用现有最重失败前缀，现场未启动任何四阶段角色。已发布 Probe V5 与候选描述符回证继续适用。 [原同柄封存研究](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_DIRECT_DURABLE_ENVELOPE_STUDY_V1.md) · [现有预算条款](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_WINDOWS_HOST_QUALIFICATION_DECISION_BUNDLE_V2.md:37)

## 正常读取与启动调用

| 明示读取项 | 请求字节上界 |
|---|---:|
| Probe V5，按四阶段顺序 | 613,368 + 641,355 + 666,095 + 681,515 = 2,602,333 |
| Runner，前置、各角色元数据、两路读取、发布及目录同步 | 591,364 + 6,640 + 65,536 + 131,072 + 24,766 = 819,378 |
| Supervisor，含一次缓存的原柄 PID 查询 | 2,872 |
| 固定 WinCred 项的原读取额度 | 4,096 |
| **核心合计** | **3,428,679／3,670,016，余 241,337** |

Probe 每阶段共用 591,808 字节的前置部分，含当前身份 512、进程时间 32、映像名 1,024、Windows PowerShell 5.1 本体及文件观察 496,696、8 个目录各 5,152、verifier 权限 1,024、Probe 正文及首末对象观察 51,304。管理记录每份保守按 14,392（含 8,192 内容）。四阶段分别包含 1、2、4、4 份记录，另计各阶段的目录权限和叶对象检查。Runner 的 stderr 请求保留三个通过阶段各一读及最后阶段至多五读，短读或请求完成不明不退额。Supervisor 从旧 2,884 减四个重复 PID 查询的 16，加启动原柄的一次 4 字节 PID 查询。 [Probe 共同前置](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_QUALIFICATION_PROBE_V5.ps1:629) · [Runner 请求口径](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_RUNNER_V9.ps1:897) · [Supervisor 原柄路径](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_SUPERVISOR_V3.ps1:158)

同次额外全读 PowerShell 7 映像 301,360 字节时，按该保守上界超正常段 **60,023 字节**。再分别计冻结 Runner V9 和 Supervisor V3 的原稿 87,273、21,847 字节，合计 **3,839,159 字节**，差 **169,143 字节**，尚未计新引导源码、这三个对象的元数据及批准文件。若把该数与原条件性收尾读量 331,057 合账，4 MiB 内余 24,088 字节。说明联合总量尚有空间，当前 512 KiB 收尾预留和正常段限额仍分别生效。 [冻结原稿长度及映像](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_DESCRIPTOR_ADMISSION_V2_ENTRY_EXECUTION_PACKAGE_V1.md:8)

现有条件核心 877 次给外部引导留 19 次。逐件全量核对三对象的候选账已占 22 次：每件打开、类型、最终路径、File ID、标准信息、关闭各一次，两个源码各一次正文读，301,360 字节映像至少两次有界读。另加一次真实启动和一次 `CREATE_NEW`，已有 24 次，尚未计批准、等待和父链。可复用 Runner 的 `SelectRecipient` 原柄，在验证出生时刻与映像后用同柄取普通主令牌。若实际源证明确为同一原柄并保留 `OpenProcessToken`、主令牌角色及真实活体核验，可省第二次打开、出生时刻、映像查询和关闭，共 4 次、1,056 请求字节。按此条件也仅余 23 次，仍差至少 1 次，且批准和父链尚未列入。这只否决所列三件逐项方案。 [独立的两次打开位置](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_RUNNER_V9.ps1:441) · [已核原柄](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_RUNNER_V9.ps1:754)

## 实际来源和保管边界

- 冻结版本路径下 `pwsh.exe` 实见 301,360 字节、SYSTEM 所有、保护 DACL，普通 Users 的 ACE 为 `0x1200a9`。普通查询 `fsutil file queryfileid` 返回 `0x0000000000000000000700000010b11f`，当前诊断 PowerShell 的映像路径与该路径相同。可读的包祖先未见重解析点，`WindowsApps` 根 DACL 和 `fsutil fsinfo volumeinfo C:` 在当前令牌下返回访问拒绝。该观察未绑定同一文件句柄上的旧 SHA、卷号和将来映射，暂不足以免除重新读映像。可复用的资格需要从验 SHA 至加载连续持有拒写拒删的同一原柄，核父链及实际映射，或取得等价的系统权威装载证明。 [冻结映像及原启动](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_PROBE_V5_PROTECTED_PUBLICATION_SCOPE_V1.md:8)
- Runner、Supervisor 与研究目录为普通宿主账户所有，向 Authenticated Users 继承 `0x1301bf`，其位含正文写、追加及删除。研究目录的普通路径不能单靠名称支持跨阶段证据保管。合成保护区的 `tool`、`verifier` 实见 Administrators 所有及保护 DACL；普通宿主对目录的直接 ACE 为 `0x1200a0`，下一层继承只读 `0x120089`。在现有对象上，普通 Supervisor 不能依该目录权限直接新建受保护回执。受信保管方需提供一次性、物理身份可查的专用回执柄，或独立审定其他可创建且可保管的位置。同账户其它进程的写能力不能依进程名消除。 [既有同账户权限对照](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RUNTIME_SOURCE_ACL_CONTINUITY.md)
- 工作窗最迟在首次批准派发前绑定。正常 Windows 提升入口的原返回柄要一直保有到实际终态；启动超时且调用效果未明时不得交回旧票重用。来源固定柄的例行释放可放在收到真实 worker 的 HELLO 后、发允许开始的 ACK 前。这样释放失败时尚未派发 Probe，正路径已释放的柄不进入晚段 128 次。若原启动调用未完成，须由明确的独立保管者接续持有事实和资源；当前尚未证成该失败分支。 [现有双方 ACK](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_RUNNER_V9.ps1:1170) · [现有真实终态判据](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_SUPERVISOR_V3.ps1:324)

## R6 失败路径与可复核对照

直接封存候选仍由 Runner 向管道写最多 99,168 字节，Supervisor 对同一正文和 816 字节头再次写入耐久文件。两笔上界 **199,152 字节**。原预算明确计入管道和持久证据，128 KiB 预留无法单独覆盖。加四次 Probe 有界原始回报 `4×5,479`、Runner 最终 journal `8,192`、两次控制写 `2×48`，核心收尾保守上界为 **229,356 字节**，相对旧预留差 **98,284 字节**。该数是条件上界，未发生实际超额写。原主要工作请求的保守上界为 87,643 字节，含五份最多 8,192 字节的初始／阶段记录、四条通过阶段日志各 `512+64+10924`、双向十帧各 48、合成物 59 及实际定长 DACL 144。工作与收尾合计 **316,999／524,288 字节**，余 **207,289** 给未冻结的引导写量。128 KiB 独立预留能否调整，须按实际证据布局单列审定。 [原正文写入及帧上界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_RUNNER_V9.ps1:821) · [Probe 序列化前守卫](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_QUALIFICATION_PROBE_V5.ps1:227)

可证伪输入族为真实终态可核、管道尾部持有 0 至 65,536 个公开诊断字节的失败记录；度量为应用显式请求写入字节数，验收保留原字节和独立回执。仅在要求传递完整正文再持久封存的策略族中，规范允许的常规直接 I/O 仍需两笔正文字节。以 65,536 字节 stderr 的空 stdout 夹具为例，旧 Base64 记录仅 stderr 字段已有 87,384 字节，两次写加 816 字节头至少 175,584，较预留多 44,512。该夹具是接口形状对照，未声称现有 Probe 在实际四阶段会生成该诊断。成熟的单次持久写入加句柄或已验证对象引用，是适用于此条件的最强普通基线；对它没有已证的严格差距，因此本轮只作预算比较。若改为独立 Supervisor 同物读回、固定头引用，仍须证明只有一次完整正文写且报告副本可复核，并核清独立文件柄、退出与 EOF 成本。 [原失败前缀编码](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_RUNNER_V9.ps1:934) · [原 R6 定义](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_WINDOWS_HOST_QUALIFICATION_DECISION_BUNDLE_V2.md:44)

## 状态

源路径静态核对和目录权限观察已记账。装载连续性、受保护的回执创建／交接、真实普通及提升进程绑定仍待证。R2 当前条件工作／收尾读量及 R6 现有独立预留不足以发票。完整引导、R3 未知终态同窗及 R8 迟到启动持有者仍须同次核定。本轮未修改项目实现，四阶段、凭据读取、登录、槽写入、发布和 ACL 设置均为 0。已有历史取证和发布额度保持各自终态。
