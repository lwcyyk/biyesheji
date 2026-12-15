# CC02 原进程句柄的 R5 峰值取证

目标是验证 Windows 能否在一次真实终止之后，继续用创建时返回的原进程句柄读取该进程的工作集和提交峰值。独立诊断只用一个普通测试进程、两次同步的公开短标志和一段固定小数组。四阶段、合成槽、发布和凭据均不参与。现有入口与 Job 约束继续有效。

## 可证伪声明

输入族为三个可信观察之间出现一次短暂内存高峰、随后释放内存或退出的进程轨迹。具体对照用一个本机 Windows PowerShell 5.1 进程触碰 16 MiB 数组的每一页，恢复后结束，观察者持续保有创建时取得的原引用。度量为工作集与提交两个峰值、漏掉的字节量，以及为覆盖任意短峰值所需的显式查询数。纯当前值轮询的强基线可用同步信号或密集采样缩短盲区，但只要两个观察点之间存在未受信进程控制的正间隔，短于间隔的峰值仍可避开全部当前值读取。该输入族含当前值轮询必须付出连续覆盖代价才可正确报告的例子。Windows 的最强常规做法是直接使用内核维护的峰值，在同一对象上按终态采集。预测该方法在已确认终止之后用一次显式查询便可保留同一进程已经过的峰值。如果调用失败或峰值丢失，终止后取证设想在这台主机上被证伪。这里核验现成 API 的适用性，无新机制主张。 [当前被动样本与限制](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_PROTOCOL3_AND_R5_ADMISSION_V1.md) · [Windows 内存计数器合同](https://learn.microsoft.com/en-us/windows/win32/api/psapi/ns-psapi-process_memory_counters_ex)

若本机支持终态查询，串行四阶段的可审上界为 `Peak(Supervisor)+Peak(Runner)+max(Peak(各阶段))`。对工作集和提交分别求值。该公式要求每个阶段都通过原柄证明与下一阶段不重叠，并保存所有实际创建后退出的异常前缀。新增的外层宿主若进入具名范围，也须计入。该上界用于事后验证观测结果，执行前限制和失败期限仍须另证。只要任一实际终态、峰值或阶段重叠未知，总体即为 UNKNOWN。

## 实际结果

一次独立普通 Windows PowerShell 5.1 进程触碰 16,777,216 字节后释放。父进程只从创建返回的原 `SafeProcessHandle` 查询。原柄等待返回 0，退出码为 0，终止前后创建 FILETIME 一致，最后两个标准流均确认没有剩余数据。三个 `K32GetProcessMemoryInfo` 均返回成功，结构长 80 字节。 [原始实证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_R5_ORIGINAL_HANDLE_PEAK_ACTUAL_V1.json)

| 查询 | 当前工作集 | 工作集峰值 | 当前提交 | 提交峰值 |
|---|---:|---:|---:|---:|
| 初始同步 | 72,708,096 | 72,900,608 | 56,930,304 | 57,188,352 |
| 内存触碰同步 | 93,941,760 | 93,941,760 | 77,725,696 | 77,725,696 |
| 真实终止后 | 36,864 | **94,314,496** | 81,920 | **78,057,472** |

若只取三个观察点的当前值，工作集和提交峰值会分别少报 372,736 和 331,776 字节。该诊断实证了本机 Windows 能在原进程对象终止后返回内核峰值，无须为短峰值密集轮询。实验使用创建返回的默认原柄，正式接收器持有的确切 `0x101000` 查询等待权仍需独立验证。这个点测也未取得四阶段活跃峰值。

## 与正式 R2 和 R3 的接线条件

串行接收器已在接纳下一阶段之前核上一阶段退出。前三项有成功的下一次接纳时，可各附一次 80 字节峰值查询并归工作段。若更早停止，最后一个已发阶段转尾部采集。异常未知终态不可当成功，也不可拿之前的当前值填峰值。最长晚段另计末 Probe、Runner、Supervisor 各 1 次，累计 240 请求字节。在外层预建耐久回执的前提下，原柄等待、身份时间、真实退出码和原柄关闭 4 次，最终写／同步／关闭 3 次，加三项峰值 3 次，共 10 次。继续接入时还须计包括超时和已发失败的真实 I/O，以及未结终态后的持有责任。 [接收器的原句柄顺序](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_SUPERVISOR_V4.ps1:185) · [新核心余量](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_READ_CLOSE_ALLOCATION_V1.md)

还需核实外层原柄承接能否利用合格的现有 Windows 基础设施维持三进程上限。若另外启动常驻的专用收集器，收集器、Supervisor、Runner 和活动 Probe 会同时有四个进程，超出现有上限。绑定合格的既有承接入口和真实开销前，当前账不能准入。现有实际入口的 Job 拒绝维持。 [R3 与 R5 口径](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_WINDOWS_HOST_QUALIFICATION_DECISION_BUNDLE_V2.md:39) · [实际入口拒绝](C:/ProgramData/G2-CC02-SlotQualification-V1/tool/CC02_FOUR_PHASE_ENTRY_V2_PREFLIGHT_ACTUAL_V1.json)
