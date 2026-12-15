# CC02 实际记录方法与单叶追加边界

## 固定输入与可证伪对照

输入是一个实际预留 16,384 字节的公开 C 盘文件、两个独立 23／7 字节记录和一份 192 字节外层回执。外层持广写原柄，在窄端两个记录之间改变共享游标并更新自己的区。度量为原 File ID、底层实际长度与记录偏移、发起次数及前缀完整度。强常规的独立文件法能隔离写者但多一个名字；在同一普通广写共享文件的具体实例，同一游标不能保证第一次记录后把位置退回零仍存于物理尾。已核的窄追加可达到同叶隔离。现在实际验证生产 V16 的 `FileStream` 包装和 `WriteRecordPrefix` 是否沿用这些语义。预测两次真实正文各只加到物理尾，切换游标不改变前缀，期满和越界均在任何写入前拒绝，记录写／同步仍各计两次。失败则不能把已测 Win32 裸追加直接用于生产包装。这是现成 NTFS 和运行时能力的验证，不提出通用系统机制优势。 [此前原生能力](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_SINGLE_LEAF_AUTHORITY_V1.md) · [V16 封存](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RUNNER_V16_NATIVE.cs.txt:374)

本轮在同一公开工具进程只调用锁定组件的记录与计量方法。所用能力仅由自己创建的公开原柄复制。真正外层与 Supervisor 进程启动、保管者 `Logon`、实际 `after.json`、受保护路径、口令和四阶段不参与。跨进程交付已有独立公开试验，生产主柄与身份接续仍须取得实际权源。 [此前跨进程实证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_SINGLE_LEAF_CROSS_PROCESS_V1.md)

另取公开已知异常：另一真实进程收窄柄和同物绑定，真实执行已编译 V16 一次追加及同步，而后在回 ACK 前以 77 退出。度量为仍在原物件的完整前缀、原进程终态、缺 ACK 后的独立回执。成熟独立两叶能够提供隔离；成熟单叶保留区及相互认证移交也能在同一物件保全这些事实。候选的可证伪差别是对同一个失败输入只占一个物理名字，同时真实正文已在场且缺 ACK 仍保持 UNKNOWN。确认以原进程柄和实际两路 EOF 独立取得。测试只运行公开胶水及 V16 记录方法，没有实际角色、口令或正式额度。

## 真实 V16 方法结果

当前 PowerShell 7 所用 .NET 10.0.14 上，V16 的 `FileStream(SafeFileHandle, Write, 1, false)` 在实授 `0x00100084` 的同物复制品运行成功。两次发起前均将共享游标置零，实际原长度依次 **16,384 → 16,407 → 16,414**。Supervisor 区和外层预留区逐字节不变。23 字节正常写／同步真实计 2，7 字节尾写／同步真实计 2。越界计数和过期尾截止都被原生调用前的计量／长度守卫拒绝，新增调用计数为 0，原文件未增长。关闭窄柄后，外层广柄仍活着并读到原 File ID。公开临时物件清理完毕。 [实际记录 ABI](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_APPEND_RUNTIME_ACTUAL_V1.json)

## 缺 ACK 的真实跨进程结果

公开父进程从真正创建原柄验证实际子进程，向它仅复制一次窄柄。子进程声明 READY 只作为公开控制通道可用，不充当业务 ACK。子侧用同一 File ID 和精确访问位校核后实际从同 SHA 组件执行一次 V16 `WriteRecordPrefix`。随后原柄确认退出 **77**，创建 FILETIME 一致，READY 之后 stdout、stderr 各自以零剩余字节到 EOF。原同一对象已增长到 **16,407 字节**。外层以同一原柄在偏移 15,360 同步保存公开 192 字节回执。正文末段发 24 请求实回 23，正文与外层见证均精确。全程只有一个物理文件，测试终态保留 **UNKNOWN**，没有再复制或重写原正文。真实已同步字节可证明物理保全，缺失接纳或业务确认仍使用原来的未知判断。 [跨进程无 ACK 原始结果](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_APPEND_NO_ACK_ACTUAL_V1.json) · [实际执行文本](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_APPEND_NO_ACK_EXECUTED.ps1.txt)

## 尚缺的正式接入

原 `after.json` 必须由真实合格外层在实际发起前完成唯一新建、保留区写同步和 File ID 锁定，成功的预约与未知效果均不能复用。要把现有业务链与已测物理链连接，Supervisor 必须从被准许的原外层继承或接纳同物主柄。双方需有真实同一物件证明，Supervisor 仅处理自己的固定回执区并目标明确地对已证明的 Runner 复制一次窄柄。早于凭据读取，Runner 必须通过原 pipe 的授权和准确授权位、File ID、保留区来证真接纳，禁止使用普通 PID 或再次按名开放写权限代替。

跨进程公开测试仍只验证两角色的真实物理行为。Entry V9 实际仍预建 `four-phase-supervisor.bin`，Runner V16 实际仍按独立路径检查并创建 `after.json`。这份证据没有修改上述逻辑。共享主柄的权源、三进程上限内的可用提升无 Job 外层、`-File` 正式来源及全局 R2／R3／R5／R6／R7／R8 均须闭合。没有能够执行真实全部四阶段的范围文件和这些回执。公开范围独立计账，一次普通子进程，实际四阶段启动、凭据读取、受保护写入和生产发布均为零。 [当前 Entry 预建处](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_SUPERVISOR_ENTRY_V9.cs:244) · [当前 Runner 保管处](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_RUNNER_V16.ps1:252)
