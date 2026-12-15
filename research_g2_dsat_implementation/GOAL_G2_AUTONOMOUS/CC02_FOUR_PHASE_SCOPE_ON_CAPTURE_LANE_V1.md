# CC02 原捕获通道上的启动范围交付

## 可证伪的窄对照

输入族是独立 stdout、stderr 已作为本机具名管道创建的普通观察阶段。具体输入是一份仅含公开数据的 48 字节启动范围和两路可区分的二进制前缀，另取一个同 SID 的第二个活体连接者。度量为真实 PID 互认、不得先向错误进程交付数据、独立双 EOF、附加管道和显式发送／读取数。最强常规做法可另建一条认证启动管道。在要求另管和双原文管道均存活的具体实现中，它至少付一次建立、连接、关闭及一个额外端点。标准已有双向管道可复用其中一路给下行固定范围，然后独立读回原有上行字节，本轮对照此做法。只核同 SID 的方案会在这个活体对照中失去真实目标选择。预测不新建第三条数据管道，已认证两端后一次写一次读传完范围，错绑定的真实同 SID 连接者得到零字节。 [既有两路与普通启动说明](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_PROTOCOL3_AND_R5_ADMISSION_V1.md) · [当前两个普通捕获端](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_RUNNER_V12.ps1:1154)

公开对照仍只操作同一工具账户创建的惰性测试进程。双方由真实 Win32 管道端点 PID 认证，再用真正创建对象和主令牌核同一主体与活体。测试帧只作为数据，任何通过也不用于执行脚本片段。认证成功后，绑定两条不同的原生标准柄并写公开字节；原对象等待、真实退出、各自 EOF 独立留存。它不授予正式范围和管理员权限。既有 `-File` 和来源绑定、真实提升无 Job 宿主及正式资源仍独立待证。

另核保管布局中已有匿名 stdin 的基本条件。输入仍是一份公开 48 字节及独立二进制 stdout、stderr，父侧保有其真实子进程和发送端，度量是否用已建立的 stdin 单写单读承载同样的数据。通用的独立第四管道至少多出创建和关闭，当前候选已有 stdin，可在该具体输入上复用。子侧必须实际观测 `FILE_TYPE_PIPE` 及系统返回的原父 PID 才尝试读取。此对照只覆盖当前普通账户自己创建的三个标准管道，不使用 `CreateProcessWithLogonW`、保管账户或凭据，也不改变实际保管启动条件。

## 同一成员的读取合并对照

把上一轮 Writer 的 10,955 字节真实压缩片段作为固定输入。度量保持相同表和成员双摘要、同柄身份及准确长度时的文件读取和长度查询次数。以固定 4,096 请求的通用强基线为参照，这一个片段要三次读取。标准 16 KiB 限宽可对该已知小成员一次确切请求。沿用按真实长度已分配的数组，不增加缓冲。真实锁定的只读句柄、单一拥有者和已测两端 File ID 足以令同柄长度只取得一次后由紧凑引导传入读取函数。预测实际读次数由四降至二、请求字节及真 Writer 摘要一致，原生启动仍在 700 字符内。遇短读、长度漂移或任何摘要异常维持拒绝。通用有界精确读取也达到此效果。 [上一轮实测宽度](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_COMPACT_BOOTSTRAP_ACTUAL_V2.json)

## 原始运行结果

| 对照 | 真实观察 | 结果 |
|---|---|---|
| 正选具名端 | 两端内核 PID 与所持实际创建柄均吻合。一次写入 48 字节，子端单读所得全部相同。两条原 `SetStdHandle` 后的流分别保留 `5200FF0A30`、`4500FE0A`。 | 双 EOF，原柄核实退出 0。 |
| 同 SID 未选端 | 实际主令牌的用户 SID 与仍活着的预选进程相同。内核报告的两个客户端 PID 都归另一进程。 | **交付零字节**，原柄核未选端退出 22；预选进程按公开停止指示退出 0。 |
| 匿名 stdin | 真 `FILE_TYPE_PIPE`，原生返回的服务器 PID 与创建者一致。一写一读全 48 字节，分别保有 `4900F330`、`4500F230`。 | 原柄退出 0，两路 EOF。仅为真实单账户继承布局。 |
| 合并读取和长度 | 同柄后，表 432 字节与 Writer 10,955 字节各一次请求，**共 2 次、11,387 字节**。同一长度只查询一次并传递。 | 真实命令 **682 字符**，退出 0、双 EOF，38,487 源单元及原 SHA 均合。 |

具名对照只用两条捕获通道。错绑定后父侧一次也未发范围，子侧在读取时看到缺帧。匿名 stdin 一项实际执行了 `GetStdHandle`、`GetFileType` 和 `GetNamedPipeServerProcessId`，成功后才 `ReadFile`。两对照有可重放的工具正文及原始证据。合并读取的临时物件已清理，真正 Windows PowerShell 5.1 仍只解析原 Writer，内存 AST 的真实文件名是 `null`。 [双路原回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_SCOPE_ON_CAPTURE_LANE_ACTUAL_V1.json) · [stdin 原回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_SCOPE_ON_INHERITED_STDIN_ACTUAL_V1.json) · [合并读取](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_COMPACT_BOOTSTRAP_COALESCED_ACTUAL_V1.json)

## 使用与预算边界

- 普通候选在复用真实既有 PID 核验时，每阶段范围的显式增量为 1 写、1 读。按实际公开保管布局，另有 stdin 原柄与类型／服务器 PID 查询共 3 次，故保管每阶段暂加 5。原候选 888 加上 `2×2+2×5=14` 为 902，超过 896。保守保留已发输出的封账和失败事实。现有输入父端关闭只移动，不从原账扣除。 [当前 Runner 两种实际布局](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_RUNNER_V12.ps1:1191) · [旧小计](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_COMPACT_BOOTSTRAP_V1.md)
- 各阶段已测压缩片段均在 16 KiB 内。若四个真实加载版本维持精确请求与共用实际长度，可各少两次读取和一次长度查询。于是已计路径 `902−4×3=890`，余 **6 次**供尚未合账的外层／真实授权。Writer 的新引导 3,728 字节，启动 682 字符。原 Writer 已列模型加两份 48 字节帧为 `260853+2×(3728−3702)+4×(682−673)+96=261037`，余 **1,107 字节**。正式管道控制代码、实际混合输出与持有峰值还未纳入。 [当前受限阶段尺寸](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_BOUNDED_PE_MEMBER_V1.md)
- 生产 48 字节帧宜放边界、一次序号和经真实权源核准的绑定摘要。需要绑定外侧已经验证的载体、成员、案次、原真实进程及截止，而非在帧内同时塞下卷／ID 和完整表 SHA。公开测试帧是固定数据，只核真实终端选择，不含真实运行审批。后继仍须按可信启动者、同一已核物件、`-File` 既定来源和正式运行账审定。不能把本机公开 PID 对照外推给跨用户保管进程。

公开共启动五个进程。未启动四阶段、读取凭据或写入保护根。当前提升无 Job 宿主与联合准入保持待证。 [双路执行原文](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_SCOPE_ON_CAPTURE_LANE_EXECUTED.ps1.txt) · [stdin 执行原文](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_SCOPE_ON_INHERITED_STDIN_EXECUTED.ps1.txt)
