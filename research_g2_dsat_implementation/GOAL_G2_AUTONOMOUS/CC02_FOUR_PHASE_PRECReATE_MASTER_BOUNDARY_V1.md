# CC02 在 Worker 创建前核验保护主件

## 可证伪的分离声明

输入族为启动帧内称作主件的实际可写文件引用，已带有相应内联准备记录，但真实路径或保护描述符不符合冻结值。具体可构造为曾在公开相对新建夹具中实建的原文件，其真实路径为临时根下的 after.json。把它传给 V33 的接收器路径检查会得到 `PROTECTED_FILE_PATH`。V33 的原业务顺序在该检查之前已有挂起 Worker 的创建请求。度量为首次发现错误的 Windows 请求、此前发出的 Worker 创建请求数、同柄与计费责任。

最强常规方法在发子进程前核对物理文件身份、目标路径和描述符，再以单次能力交付已核验的同一只句柄。该方法对具体错误路径在一次名称查询处即可停止，Worker 创建为零。候选把既有检查移到 V34 的创建前，使用当前已接纳的同一文件引用和同一 Receiver Meter，成功路线仍只核三次。复用绑定须强制相同 FileStream、SafeFileHandle、附随 ID 及单次消费。若能换柄、片段重复消费或跨失败移除已发计数，则撤回。

用自有公开文件验证原生路径的拒绝，静态检查两条正常入口的真实先后及计费。真实保护主件、现场外层准入和整体一次性执行仍各按原约束核证。 [旧入口的挂起创建](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_SUPERVISOR_ENTRY_V33.cs:311>) · [旧接收器的保护检查](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_SUPERVISOR_V18.ps1:534>)

## 生产顺序、账本和测试

V34 的实际顺序为接纳原主件、核对同柄身份及受保护路径和 DACL、组装引导、创建 Worker、交付。同一次接收只接受先前核对的原 `FileStream`、原 `SafeFileHandle`、确定的 Outcome 和固定 File ID。凭据只能单次领取。Receiver V19 继承创建前所用计量器，失败会在 Outcome 保留已发请求。实际启动者仍须持有原始保护角色与独立联合证明。 [Entry V34](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_SUPERVISOR_ENTRY_V34.cs>) · [Receiver V19](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_SUPERVISOR_V19.ps1>)

公开临时原文件在实际原生路径查询后，以 **1 次和 1,024 个请求字节** 拒绝。对象不匹配以及截止已失效各发出 **0 次**。隔离的交接测试明确构造了内存能力，实测拒绝错流、错 Outcome 和重复消费，确认接收继续持同一计量器。该部分不登记为保护文件正例。公开自有文件全部回收，无 Worker 创建。候选使用本机 .NET 9.0.10 参考联编，Receiver PowerShell AST 通过。正式保护文件上的正向准入仍未验证。 [实测](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_PRECREATE_MASTER_BOUNDARY_ACTUAL_V1.json>)

生产正常路径的三项明示文件查询沿用现有费用。原最大请求为路径缓冲 1,024、属性 8、描述符 4,096，共 5,128 字节。计费挪至同一工作段更早的位置，由同一 Receiver Meter 记录，正常条件仍为 896，收尾仍为 128。条件账须与 实际外围 的创建、证据来源、R5 和后续有效入口一同复核。

本轮联编候选为 83,968 字节，SHA-256 为 `d754cb73e6bfe6b9c2229234f1e91640f9cd6377f4d9612677b6a3a75ed39e22`，MVID 为 `dc236ede-6f6a-4870-982a-584bf4bb9183`。候选以库形态输出，真正的可执行入口和现场权源还需接上已核生效材料。现有管理员只读预检未见派发或回证。正式四阶段启动和凭据读取各为 0，单次额度保留。 [候选库](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_PRECREATE_MASTER_CANDIDATE_V1.dll>) · [现场只读预检](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_EXISTING_CONSOLE_PREFLIGHT_V1.md:22>)
