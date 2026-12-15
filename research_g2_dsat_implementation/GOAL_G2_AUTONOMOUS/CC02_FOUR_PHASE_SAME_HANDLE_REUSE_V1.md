# CC02 同一原柄的准入与收尾复用

## 可证伪的分离声明

固定输入为外围实际创建并持有的 Supervisor 进程柄、实际创建且已同步启封的主文件，以及 Supervisor 对同一个文件副本已核过的物理身份和预留长度。具体实例来自 V23 正例的原柄交接。度量为重复调用、实际原引用是否保持、后续磁盘证据是否仍核字节、外来柄及旧启动证据的拒绝。

接收任意原始柄的强常规独立校验必须查询原进程 PID 和主文件 File ID，再读完整启封。当前 V23 接收借用文件时也对同一已接纳实例再次查长度和 File ID。这是已明确的五项。在真实创建结果和所有权从同一程序集原样传递的输入，最强常规的同柄复用可以保留初次观测，并把启封内容读回并入原有终态区读取。候选复用该做法。预测现有重复操作实减五次，终态时仍实读并校完整启封内容，错误引用、范围不符和最终启封损坏均拒绝。独立未封装入口仍发原有校验，不应用这些减项。

只用公开原进程与自有文件验证复用。保持实际主体、主令牌、Job、根路径及 DACL 等检查。不把该局部减项当作真实控制运输或正式执行证据。

## 实测与候选接入

Supervisor 使用实际接纳函数返回的同一 `FileStream`，复用该线程已经核过的 File ID 与预留长度。独立调用仍走原有实际查询。真实公开子进程中，两种入口对同一已接纳对象返回同一个 File ID，分别计 **0** 与 **2** 次。错误预期身份曾在 0 次处被拒。实际父路径及 DACL 检查仍在后续 `Receive`。复用限定在任何 Worker 追加能力尚未发出时。实际外围应仅执行冻结协议中的动作，才能将初次预留长度沿用于这一时间窗。 [Receiver V16](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_SUPERVISOR_V16.ps1) · [V24 入口](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_SUPERVISOR_ENTRY_V24.cs)

外围 `BindPrepared` 只有原创建者保有实际 `Target` 和已同步启封返回的 `Reservation` 时可用。同一公开实例中，原通用绑定为 **3** 次，持有真实既有对象的路径为 **0**。错误联合摘要被拒。原文件身份仍由创建者的一次真实观察支撑，最终先实查 Supervisor 终态，再从原主柄读回完整启封及目标槽。将一个明示位置读合并到旧的终态区读取，不增加尾部调用。缺 EOF 的一次小读取范围从 256 增到 512 字节，仍不访问 Receiver 正文。已损坏启封在零次终态写时拒绝。 [实际跨进程回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_SAME_HANDLE_REUSE_ACTUAL_V1.json) · [外围读取和保全](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_OUTER_TERMINAL_WITNESS_V2.cs.txt)

正常前门由实际 .NET 9.0.10 参考联编为 58,880 字节的候选库。缺范围入口仍在 0 调用前停止。持有原柄接纳、只读副本及同字节异物三项既有性质在新候选中保持。各公开子进程以真正创建引用证实终态 0。 [联编候选](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_SUPERVISOR_CANDIDATE_V24.dll)

## 条件账及尚缺的真实入口

局部实减 **5** 次。沿前一轮未计真实传输的 901 作同口径核算，条件工作为 **896／896**。该基数仍有前提，即实际目标进程的两个首次身份查询已经在外围准备中付费。若未计，则再加两次。实际运输、通道实例和关闭费用仍未核对，尾部仍欠实际外围已发 I/O 保管和资源联合证据。脚本与联编库保持工作区候选，仅当实际独立外围及全部预算齐备时才能启用。

实际管理员窗口预检文件仍缺，本轮正式四阶段、凭据读取与保护目录写入均为零，单次额度保持。 [既有管理员窗口的只读入口](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_EXISTING_CONSOLE_PREFLIGHT_V1.md)
