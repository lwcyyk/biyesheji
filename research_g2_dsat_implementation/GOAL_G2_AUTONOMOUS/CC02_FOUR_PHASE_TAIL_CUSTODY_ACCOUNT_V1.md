# CC02 迟返保管后的尾部账复核

## 可证伪的分离声明

输入是末阶段终态、最终定位报文、两路 EOF 和旧独立 journal 读柄同时存在的接收路径。度量为对两个接收端、journal 和原保管主柄发出的关闭操作，另核写、同步和等待何时发生。历史 V5 的强常规独立读柄方法必须关闭三个实际拥有的对象。当前单叶路径把定位读取合并到原保管者已有主柄，并在同一活体中借用，预测接收器实关两端、保管者仍持原柄。成熟的同物件借用在这个输入上可同样省一次关闭。

核验历史 118 的组成和两代真实计量调用。不扣除保管者实际应关闭的任何原柄。如果旧账未含第三个独立关闭、当前仍另开同类原柄、借用句柄被提前释放，或真实最长分支不能说明两项成本互换，就保留 1 次差额。只用自有公开对象核正常关闭和保管边界。

## 历史来源、实际关闭和上界

原 116 由 `Probe 70 + Runner 26 + Receiver 17 + 入口 3` 得出，后在末阶段与 Runner 各加入一次原柄峰值查询，形成 118。历史 Receiver V5 确实获取单独只读 journal 句柄，尾部循环包含 raw、control、journal 三件。当前 Receiver V15 的定位读取借原 `receiptHandle`，两条待收管道仍按原路径关闭。保管者关闭原主文件的责任仍计。 [原关闭分配](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_READ_CLOSE_ALLOCATION_V1.md) · [118 的峰值增量](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_R5_RECEIVER_INTEGRATION_V1.md)

从冻结两代源码取出各自实际关闭区段，用各自真实计量与 `Release` 方法测试。旧组有两个具名管道和另开只读的同物句柄，实发 3 次，三柄均关闭。当前组实发 2 次，两个管道均关闭，原主文件句柄仍可读，字节未变。另用上轮已实测的 V15 封存计量 3 次，包括新增一次截止等待。 [关闭实测](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_TAIL_CUSTODY_ACCOUNT_ACTUAL_V1.json) · [封存实测](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_PENDING_SEAL_CUSTODY_ACTUAL_V1.json)

当前 Receiver 在已列最长定位收尾的 19 次由末阶段原柄终态、峰值和释放 5，最终确认和定位 2，双 EOF 2，Worker 终态与峰值 4，定位正文核验 1，两路关闭 2，定址写、同步和截止观察 3 组成。内联路径没有定位正文核验。早失败时备用 Worker 终态分支与已发主终态观察通过同一状态限制，未作为可叠加路径。因而按同口径应以 `118 − 1 + 1 + 8 + 2 = 128` 重算。旧 129 保留为复核前的记录。实际外围的双流收集、迟返和真实资源联合账仍待证，不据此选择运行。 [当前 Receiver](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_SUPERVISOR_V15.ps1) · [外围 8 次加两次关闭](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_OUTER_TERMINAL_WITNESS_V1.md)

## 当前普通桌面与外围缺口

通过系统桌面窗口定位到实际 `explorer.exe`，以查询权限保有同一活体引用。实测 PID 15272、会话 1、创建 FILETIME 134394389157409294、主令牌类型 1、非提升、SID 匹配且无 Job。`seclogon` 为 Running。WindowsIdentity 包装查询此前返回访问拒绝，随后使用只读原生 TokenUser 查询完成，不请求复制或创建进程权限。该范围可提供当前普通桌面身份输入。真正启动父进程能力、提升 Supervisor 的宿主、独立外围原柄和整体连续性均未由此取得。 [普通桌面只读回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_ORDINARY_DESKTOP_READONLY_ACTUAL_V1.json)

正式四阶段启动、本轮凭据读取及保护写入均为 0，单次额度保留。无 Job 的合格 `.NET` 宿主和独立外围接入仍为真实执行前置。
