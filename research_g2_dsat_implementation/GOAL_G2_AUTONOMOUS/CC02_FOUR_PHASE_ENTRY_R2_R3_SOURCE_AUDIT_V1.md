# CC02 四阶段入口 R2 与 R3 源码复核

核对范围为实际发布入口的 V2 源、Supervisor V4 接收器、Runner V12 和 Probe V8。R2 以明示操作为单位，短读和已发失败请求照计。旧的 902 次为条件估计，以下重建当前源码的分项。合成四阶段启动仍为 0。 [原启动准入](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_REAL_ENTRY_BOOT_ADMISSION_V1.md)

## R2 工作段

| 所属 | 当前源码可见上界 | 依据 |
|---|---:|---|
| 四次 Probe | 464 | 四个实际工作门分别为 82、125、116、141。Runner 的 460 是计算式估计。 |
| Runner 核心 | 310 | `Budget.ChargeCore` 的运行分支。 |
| Supervisor 接收器 | 71 | 启动验证与连接 29，HELLO 2，journal 7，首阶段 5，后续三次接纳各 9，最后一次接收 1。 |
| V2 入口 | 16 | 身份 2，Job 与出生 2，范围文件 4，映像开／长度／读 3，回执与创建 2，Runner 初始 Job、出生、线程身份 3。 |
| Runner 脚本装载 | 4 | 编码命令生成的脚本打开、长度、读、关闭。 |
| Runner 预编译库载入 | 4 | Runner 进入核心计量前的打开、长度、读、关闭。 |
| 内部小计 | **869／896** | 外层实际派发、终态回证、R5 查询和其他未计动作须另外封账。 |

接收器 29 次顺序为回执空文件与位置 2、路径／属性／DACL 3、当前身份获取／角色与令牌／释放 5、Runner 的 PID／线程 PID／出生／映像 4、Runner 令牌 7、建两路管道 2、恢复与关初始线程 2、两路连接及 PID 互认 4。接收器只放行一次 HELLO、一次 journal 绑定、至多四次顺序报到，以及一次末帧。提前失败会停止该分支。`BindJournal` 已打开后校验失败的关闭占用同一路径原 ACK 额度。以上按源码可见收费点计算，Windows 和框架隐式开销继续单列。 [接收器](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_SUPERVISOR_V4.ps1:209) · [Runner 准入计算](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_RUNNER_V12.ps1:1545) · [Probe 工作门](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_QUALIFICATION_PROBE_V8.ps1:182)

尾部接收器按最多 17 次计。依次覆盖末阶段终态与释放 4、最终 ACK 和正文／摘要 2、双 EOF 2、Runner 终态 3、同柄 journal 位置读 1、管道与 journal 关闭 3、回执写和同步 2。进入最终 Runner 等待前出错时，`finally` 的备用终态检查最多占原等待额度。已释放 Runner 的常规路径中，拥有方还须关闭 Runner 原进程引用、映像 pin 和回执，共 3 次。进入接收器前或恢复前失败须另计仍开放的线程柄和实际终止收尾。沿旧晚段 82+27 即得到 `82+27+17+3=129`，比 128 多 1。按当前 Runner 晚段运行上限 29 合账为 131。两个值均为组合估计，需把当前晚段的可达 Runner 首次失败前缀压到 26 次以内，或等价收紧其它已计上界，才能给外层收尾另留额度。当前未封联合准入。 [原尾分支](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_DIRECT_DURABLE_ENVELOPE_STUDY_V1.md) · [入口拥有方 finally](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_SUPERVISOR_ENTRY_V2.cs:242)

## R3 可证伪对照与修复边界

具体输入族为固定保护路径下带确切长度和完整 SHA-256 的本机运行时映像，取现有 301,360 字节 `pwsh.exe` 为实例。度量为同一已核文件流进行完整哈希时的具名正文缓冲峰值、明示读取次数与请求总字节。当前通用整文件路径 `Bytes` 先创建长度为 N 的托管数组，再发一次正文读。此实例单份数组已超 262,144 字节 **39,216**，即使尚未创建 Runner 也成立。在一次调用必须交付完整正文的读取方式中，N 字节接收区是必付费用。允许流式读取时，已采用的最强常规基线为同柄分块和增量 SHA-256。复用 Runner 已有的 64 KiB 分块方法应得到相同完整摘要、5 次正文读取、301,360 请求字节和 65,536 字节正文区。可用真实固定映像和短读、错误摘要拒绝来证伪。这个改动属于现有工程方法复用，通用流式基线本身可达到同一结果。 [V2 全文字节分配](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_SUPERVISOR_ENTRY_V2.cs:78) · [现有 Runner 分块](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_RUNNER_V12.ps1:449)

快速路径继续以实际打开的文件流校长度并持有拒写、拒删共享 pin。每块预先计请求，任一短读或摘要不符即拒绝，保留原异常和关闭责任。只修入口映像 pin，在现有 V2 基础上另存后继；工作段需加 4 次。范围 JSON、角色身份、Job 门、源码保护、生产命令与接收器不变。整体 R3 的并存峰值仍须另证。

## V3 复核结果及剩余执行条件

- V3 源码为 16,832 字节，SHA-256 `4f5cbcfe9b47980905c0a2c6d61c9a83bd867ff2750834a9f9f22d7ca8bf526c`。差异仅为后继类型名和 `Pin` 正文。同冻结 V4 接收器基于本机 .NET 9.0.10 引用在内存编译，零警告、零错误。只调用编译后的 `Pin`，真实 `pwsh.exe` 成功读取 301,360 字节，5 次正文读、含开柄与查询共 7 次，返回同一仍打开的流。错误长度在正文读取前拒绝并关闭，共 3 次。错误摘要在 5 次读后拒绝并关闭，共 8 次。入口 `Main`、角色和测试均未执行。V3 内部 R2 工作小计更新为 **873／896**，另留 23 次给尚未合账的工作段。短读拒绝在源码可见，未人为制造短读。 [V3 源码](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_SUPERVISOR_ENTRY_V3.cs:86)
- 核到第二个 R3 反例。Runner V12 实际原文为 **105,093 字节、105,093 个 UTF-16 单元**。编码命令先在 `$b` 完整读入原文，再调用 `GetString($b)`，其返回之后才清空 `$b`。两份正文同时至少占 `105093 + 2×105093 = 315279` 字节，单该步比 256 KiB 多 **53,135 字节**，不含托管对象头和解析工作区。最小修订边界为 Runner 脚本装载，先解决保护同物连续性、完整 SHA 和有界解码，保留原脚本和 V3 实际映像 pin。工作段应重计分块和源引用。 [现有编码命令](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_SUPERVISOR_ENTRY_V2.cs:116) · [Runner V12 原文](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_RUNNER_V12.ps1)
- 只读查询正式运行范围文件及 10 个已冻结的合成槽和验收文件名，均返回 Win32 2。这个断面支持本轮仍未创建合成案记录。已保存的 V2 实际拒绝仍是当前入口的正证据，原进程已退出 2，未创建 Runner。具备实际提升主令牌、无 Job 且能保有原句柄的正式入口待证。R5 有被动样本，活跃四阶段峰值及失败路径尚无实证。单次四阶段额度完整保留，未读取凭据、发布候选或变更 ACL。 [原保护诊断](C:/ProgramData/G2-CC02-SlotQualification-V1/tool/CC02_FOUR_PHASE_ENTRY_V2_PREFLIGHT_ACTUAL_V1.json)
