# CC02 实际引导与入口传输的宽度一致性

## 可证伪的分离声明

输入族为现有 V31 的双工原 stdout 启动帧，材料按该入口实际冻结。具体取已存 Bootstrap V5 原件，长度 2,694 字节，SHA-256 为 `0aac09d86526026036cb16ed62977a9a1a2f72d808fc5f862baa981b43c136f3`，Binder 仍取实际 9,216 字节原件。Wire V3 的发送和接收都固定要求 2,801 字节。原件在发送前拒绝，补齐的 2,801 字节会在 V31 的源守卫拒绝。这是一处实际可达的接口矛盾。

度量为冻结原件在端到端路径能否零变化抵达源守卫、对旧宽度、截断、长帧、错对端和字节替换的拒绝、以及明示请求数。强常规基线为固定宽度协议从实际消费方的单一契约取准。候选将引导与 Binder 宽度统一到真实消费方，预测在既有三次子端显式调用内交付并验证原字节，允许的最大申请少 107 字节。内容的完整摘要仍由原准入消费方检查。对照只用自有挂起进程、真实原 stdout 与 stderr 和公开范围，保留原句柄、明确继承、先排队再恢复以及原外层认证责任。实际入口与全局准入后续冻结。 [旧 Wire 宽度](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_OUTER_ADMISSION_WIRE_V3.cs.txt:14>) · [V31 约束](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_SUPERVISOR_ENTRY_V31.cs:31>) · [引导正本](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_SHORT_SOURCE_BOOTSTRAP_V5.ps1.txt>)

## 实际接线和对照结果

Entry V32 将 2,694 字节 Bootstrap 和 9,216 字节 Binder 作为程序消费方的唯一长度常量。Wire V4 的打包、长度字段、解包、借用原 stdout 读取和最大帧分配均直接引用这组常量。线协议标识为 `CC02OWR2`。入口沿用原摘要值，在取得原件后仍分别核其完整 SHA-256。项目之前的 V31 和 Wire V3 原字节保留。 [Entry V32](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_SUPERVISOR_ENTRY_V32.cs:148>) · [Wire V4](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_OUTER_ADMISSION_WIRE_V4.cs.txt>)

公开夹具先证实旧 V3 拒绝冻结正本，随后用实际 .NET 父、子进程和 Windows 两柄显式继承执行八项对照。每次在恢复原线程前排入完整的测试消息。准确材料在 **24,454** 字节最大帧中到达原消费方护栏，长度和摘要全部吻合。旧版本、换标记的旧宽度、短帧、超长帧、错服务器 PID、合格宽度中的引导字节和 Binder 字节变化均由预期守卫拒绝。八个自有子进程均从原创建句柄确认其创建时间和退出 0，两路 EOF 均实得。子进程退出 0 表示夹具成功报告预期的拒绝判定。对照未发正式接纳、凭据或槽动作。 [八项原证](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_FROZEN_WIRE_WIDTH_ACTUAL_V1.json>)

最大帧从 24,561 降到 24,454，少 107 字节。子端的正文请求加上一次四字节服务器 PID 请求为 24,458 字节，正向仍是三次明示操作。错服务器 PID 两次操作、四字节请求，在正文读取前拒绝。外层排队写及模式设置沿已有两次调用，正向增量仍为五次。原同次联合预算和 R5 的未决项保持现有裁决。

本地 V32 联编候选为 78,848 字节，SHA-256 为 `662712b75871b9401f34e9da09658d72ea624122956e73e0e8f171306430ae1e`，MVID 为 `2ae1daaa-7376-458e-acec-b416c1c2e67e`。候选尚无 CLR 可执行入口。此次验证明确限于传输和源守卫。实际启动适配器仍需绑定合格外层、独立联合证明权源、原柄和双路回证，并把预排队与迟返保管联成可运行事实。继续使用冻结预检取证，现场派发及回证尚未落盘。四阶段正式启动 0 次，单次额度保留。 [候选库](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_FROZEN_WIRE_WIDTH_CANDIDATE_V1.dll>) · [现场预检](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_EXISTING_CONSOLE_PREFLIGHT_V1.md:22>)
