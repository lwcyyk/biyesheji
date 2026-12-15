# CC02 四阶段协议 3 接线与 R5 实测

目标仍为 ObserverBefore、Writer、Recovery、ObserverAfter 的一次完整实际运行。本文登记 Runner V12、Supervisor V4 和 Probe V8 的接线及实际内存观测。四阶段和凭据读取均为 0。Probe V6 保护副本及此前回证保留。 [先前保护发布](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_PROBE_V6_PROTECTED_PUBLICATION_RUN_WITNESS_V1.json)

## 接线与失败证据

- Runner 独立核桌面宿主的原普通主令牌、创建时间、绝对映像和无 Job 状态。普通 Probe 不继承任何任务句柄，出生后还核真正 PID、普通令牌和 Job 状态。两条命名流在普通进程内绑定原生标准输出，读方经实际对端 PID 后才接收。保管角色继续采用原无 profile 启动和继承流。原始字节、两路 EOF 与同柄实际终态分别判断。 [被动双路实证](C:/ProgramData/G2-CC02-SlotQualification-V1/tool/CC02_ORDINARY_PIPE_EXIT_DIAGNOSTIC_ACTUAL_V1.json) · [Runner V12](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_RUNNER_V12.ps1)
- Runner 实核提升监督者后才请求 HELLO 3 的 ACK。V4 接收实际创建返回的 Runner 进程和线程引用及预建独立回执文件，核当前提升角色、原对象 PID、创建时间、映像和管道 PID。两条管道已建且原线程核实后发一次 Resume。未返回的进程终态和未接纳的交接分别记录。接收器不负责创建 Runner，不会代替实际拥有者关闭未证终态的原引用。 [Supervisor V4](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_SUPERVISOR_V4.ps1)
- 有 stderr 的失败阶段尚未发起对应正常阶段追加。完整失败原文只写入并同步到受保护 after.json。已核物理 ID、路径和 DACL 的独立 Supervisor 收定位和 32 字节摘要，在真实终态与双 EOF 后从同一已持只读柄按位置核精确字节。小报告继续内联，以保留部分写入状态不明时的前缀。实际发布与回读仍须接入统一观测。 [R6 条件分支合同](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_FAILURE_JOURNAL_AND_BOOT_SOURCE_V1.md)

## 解释器同物证据与预算

真实只读核了 C 盘到固定 Windows PowerShell 5.1 映像的父链和普通 ACL。固定解释器为 495,616 字节，SHA-256 为 d8f182560210d43baaf767d482ad1dc1207372522e91413b9d5e515a875e552d，File ID 为 b15eeaec8deaec5e325c2200000001000000000000000000，有两个硬链接。持有拒写、拒删共享的完整读柄时，四个独立只读元数据柄的物理身份、大小及规范名均匹配。该观察没有启动试验角色。

V8 通过提升 Runner 写入的受保护 initial 绑定实际卷、File ID、长度及固定 SHA。各实际角色仍从自己的真实进程确认映像名，并从新的只读柄确认同物和长度。Runner 在所有角色结束前保持原物件。R2 条件账因此少四次 495,616 字节正文和 32 次分块读取。Runner 七个目录的卷相对名和完整 ID 已有同机对照，C 卷根和目录 DACL 仍必核。相对上轮 893 次起点，新增 Runner 工作估算 15、Supervisor 工作估算 15，减去上述 39 项，得 **884 次**，还需计实际入口、模块载入及所有失败前缀。最终执行票必须验证同一次连续持有及全局 896 上限。 [Probe V8](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_QUALIFICATION_PROBE_V8.ps1)

## R5 被动实测

三条配方均为实际三个宿主的进程观测，未调用候选入口、角色事务、凭据或合成案槽写入。每个启动的子进程均保有原参考并确认真实退出。原限制为 256 MiB，即 268,435,456 字节。

| 被动配方 | 峰值工作集 | 峰值私有字节 | 结果 |
|---|---:|---:|---|
| 两个 PowerShell 宿主现场编译 | 451,948,544 | 241,029,120 | 超工作集 |
| 两个 PowerShell 宿主加载已核预编译件 | 318,025,728 | 137,887,744 | 超工作集 |
| PowerShell Runner 加轻量 .NET 9.0.10 Supervisor，另一个 Windows PowerShell 被动进程 | 204,025,856 | 104,673,280 | 被动采样在界内 |

首份样本的汇总器未正确读字典字段，原两个汇总值为 0。上表从 18 行原始正值直接重算，保留原文件原字节。轻量宿主使用现有运行时和相同接收组件，较双 PowerShell 装载减少 114,000,872 字节工作集。此对照的度量为三进程并存的被动工作集上界观测。常规双 PowerShell 布置在本机实际超额，现有精简 .NET 主机布置在此次被动输入达界。没有运行时峰值或研究机制性能优势的额外主张。 [现场编译原样本](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_R5_PASSIVE_RESIDENCY_V1.json) · [双 PowerShell 预编译样本](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_R5_PRECOMPILED_RESIDENCY_V1.json) · [拆分宿主样本](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_R5_SPLIT_HOST_RESIDENCY_V1.json)

Runner 正式分支已切换为受保护固定路径的 43,008 字节预编译组件。给定实际同柄字节 SHA-256 981fbb824e0320c2238e3fca0d8692ac5ac3d0da05b8c68f6b93500ee3844aed 后才装载，并保留 Admission 原分支。实际 DLL 尚未发布。当前 .NET 9.0.10 控制台仅为上述被动宿主测量，后续实际入口须绑定真实原进程、双路和持久回执；完整资源及失败输出尚未封账。
