# CC02 同一原件的追加交接

## 可证伪的分离声明

输入族是已由监督方以 `CREATE_NEW` 取得、同步并保有原柄的证据文件，前 16,384 字节留给两个监督角色。具体负例是已经真实存在的 16,384 字节文件。当前 Runner 再次对这一名称执行 `CREATE_NEW`，只能以已存在停止。通用的独立文件加原句柄方案可同时保留两个写者的原始证据，在同一输入上至少触及两个文件名。已有 Windows 同物件能力与定址写方案也能用一个名字，这次复用该方法。衡量文件名数、握手调用数、完整 File ID、实际权限、写入区间及需要重新发起的次数。

预测在同一原物件上，两个 48 字节消息往返内可承诺 File ID 并交付一次精确窄柄。原柄不按名称重开，Runner 的正文从 16,384 开始，定址回执和独立保留区保持同物。相同内容的另一物件、更宽的实际句柄、错误的长度或失败回包均无法取得写入权。第二次申请在发出任何调用前拒绝。旧入口及早期的凭据访问条件继续独立核验。联合资源、外层权源与完整启动仍需要实际证据。

编译和实测只使用自有公开夹具、局部协议和固定合成字节。实际保护根、口令和完整四阶段不进入本轮对照。

## 新候选与实际结果

公开对照中，预留 16,384 字节后再用 `CREATE_NEW` 打开同名，返回 Win32 80，原长度不变。新版 Receiver V9 对输入的原柄检查路径、保护 DACL、预留长度和 File ID。在两个实际管道的 Worker PID 均匹配后，协议 4 先承诺该 File ID。Runner V19 再向原对端对同一 ID 申请一次。Receiver 只对其所持的实际 Worker 原进程柄复制精确的 `0x00100084`。Native V19 校核完整消息、状态、实际权限、物理身份和预留长度后才接管。Runner 将日志偏移以 16,384 起计，并同步接纳前缀后才到凭据读取点。 [Runner V19](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_RUNNER_V19.ps1:260) · [Receiver V9](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_SUPERVISOR_V9.ps1:366)

成功回执继续依赖阶段、真实退出和双路 EOF。异常仍可用原主柄同步已有回执前缀。回执版本 6 用两位分别记录复制尝试和已返回复制成功。复制成功仍无法单独证明对端收到或接管，丢回包留下 UNKNOWN 且禁止重复申请。定位读只借用同一主柄，最低位置为 16,384，并沿用原终态和双路 EOF 的读前门。见证写完后，以该主柄读回仍由正式外层负责。 [Receiver V9](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_SUPERVISOR_V9.ps1:413)

实际生产局部方法在同一公开进程的两路真实 Windows 消息管道运行七项。正例采用真实窄柄，通过实际 Native 写入并同步 23 字节。Supervisor 定址写完 984 字节后，从主柄同一次读回确认监督区、外层保留区和正文。六个负例分别区分同内容异物、实际宽权限、错误预留长度、49 字节消息、丢失回包和旧 HELLO；各自拒绝接管，后续尝试不增调用。公开 49 字节发送夹具首次因发送侧缓冲不足超时。将夹具管道的容量改为 4,096 后，实测确认生产读取方法因消息边界拒绝，候选协议仍为 48 字节。生产 Worker 的跨进程调用者和真实外层未在本次夹具验证。 [七项原始结果](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_SHARED_JOURNAL_PROTOCOL_ACTUAL_V1.json) · [夹具](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_SHARED_JOURNAL_PROTOCOL_EXECUTED.ps1.txt)

Native V19 以 .NET 9.0.10 引用编译，无警告或错误。有一项沿自基线的隐藏未使用引用诊断 `CS8019`。两个 PowerShell 文件静态解析通过。既有 V18、Receiver V8 和 Entry V13 源继续保留。

## 增量账与真实准入

| 项目 | 核对结果 |
|---|---|
| Runner 工作段 | 实测两轮共 7 次、200 请求读字节，不含开始时的管道建立及消息模式设置。去掉 `after` 的缺失检查、重建和发送前 File ID 读取，换成窄柄的权限、File ID、保留长度三查，合计调用增量 0，读取增量 80 字节。 |
| Receiver 工作及尾段 | 相对旧路径，删除按名重开、该柄的路径／属性／DACL 再查和原案 ID 读取，共 5 次。主柄首次路径／描述符核验仍在，加主柄长度、ID和窄柄复制 3 次，局部净减 2。尾段去掉另开的 journal 关闭 1 次，主柄只能由原拥有者释放。独立外层新增操作未并入。 |
| R2/R3 源装载 | Native DLL 从 44,032 增至 46,080 字节，相同的源打开处须再计 2,048 请求字节。两个局部持有的 24 字节 ID 以及核验用的 24 字节缓冲应按各自生命周期入账。联合峰值仍待证。 |
| R6 | 共用这个见证对象可省独立监督回执的一个文件名。依既有成功路径计法，分立的保护范围、Runner 和 Native 来源仍使计划至少涉及 13 个具名路径，上限为 10。 |

Entry V13 保持旧配对和拒绝门。它仍需接入真实外层的 `CREATE_NEW` 保留及同步、原柄交付、来源冻结和真实终态保管。用于 Runner V19／Receiver V9 的受保护范围及配套来源尚未发布。真实处理尚须完成 R1–R8 的联合证据及失败截止，单次额度保留。四阶段启动、凭据读取及保护写入本轮均为 0。 [既有全链路径账](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_TOOL_NAMESPACE_AND_PACKING_V1.md) · [真实外层观测](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_EXTERNAL_WINDOW_READONLY_ACTUAL_V1.json)
