# CC02 终止不明回证的摘要驻留和分支调用账

## 可证伪的分离声明

输入为 V15 有界封存通过的双路 8,192 字节原文、同一旧扩展格式及其 32 字节回证摘要。取至少含一个 a 至 f 十六进制数字的固定摘要。旧系统方式先生成大写再转换小写，在转换时暂持两个等宽字符串，当前已知同窗超过 256 KiB 87 字节。当前平台最强常规方法是 .NET 9 的单次 ToHexStringLower，并采用同样能覆盖整区的五轮读窗口。候选采用同一方法，把共用区从 1,792 减至 1,696 字节，五轮调用不变。预测返回字符串与旧摘要一致，实际每次少一次字符串分配。原字节和原调用计量、同步、拒绝条件保持。允许同样标准库与窗口的常规办法可达到同样结果。

度量为实际 .NET 9.0.10 每线程分配、原终态文件逐字节核验、真实收尾请求和既有作用域。复用旧公开四组夹具验证。形式 R2 分支将单独对照冻结调用路径，不把历史小计当正式证明。任何发布、真实管理员或正式四阶段启动均不由此产生。


## 实际 .NET 9 和封存回证

重新编译上一局部版与冻结 DLL 原字节吻合。当前局部 DLL 177,664 字节，SHA-256 为 eb8782eb90562dd747fe9e65c5c99b030b7d43e7be8b27dd616e16eec98ffc3f。本机原 .NET 9.0.10 进行 4,096 次同一 32 字节输入对照，旧大写再转换合计 1,245,184 分配字节，新单步为 622,592。每调用 304→152，连续生成的 64 字符摘要逐字节一致。明确共用工作区从 1,792→1,696，最大整区仍五轮。真实原物四组再次通过：整区 6 次、有界 16 次、扩展区末字节占用 7 次零写、旧额度不足 1 次零读写。格式、8,192 个双路字节、原位置及原句柄终态吻合。[实际 .NET 9 证据](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_OUTER_PENDING_SEAL_HEX_ACTUAL_V1.json>)

老口径 262,231 同时含两份 64 字符文本。复核后的条件小计为 **262,007 字节**，余 137 字节；若把基准观察的完整字符串分配 152 一并计入，余 113。其余具名项和实际发生同窗还待审定。[实际资源差额](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_OUTER_PENDING_SEAL_HEX_AND_TAIL_DELTA_V1.json>)

## 终止不明与晚回分支

| 真实停止点 | 封存上界 | 再观察及释放 | 外围条件小计 |
|---|---:|---:|---:|
| 任一路或封存持续未决，到点保留原拥有权 | 18 | 0 | 18 |
| 原任务已结算，原进程第二次等待仍超时 | 18 | 1 | 19 |
| 原任务已结算，第二次等待收到信号，身份或退出确认失败 | 18 | 最多 3 | 21 |
| 初次真实终态仍未知，后来原进程确认退出且全数关闭 | 18 | 5＋6 | 29 |
| 同上，以本地发生过的普通待定封存 16 次代入 | 16 | 5＋6 | 27 |

实际条件由源控制流核定。才进入分块分支时旧终态仍未知，后续持有的封存记录 OriginalExit 为 null，不能复用已知终态路径省掉三笔查询。晚回成功需要 Wait、GetProcessTimes、GetExitCodeProcess，随后关闭两个原管道，再关闭原 Supervisor、原主件及实存四个 Pin。关闭、查询失败按已派发前缀计，不把持续未决的零释放加到成功同次。[原晚返查询与双路释放](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_OUTER_INHERITED_LANES_V8.cs.txt>) · [主件和 Pin 的释放](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_OUTER_FORMAL_ENTRY_V15.cs.txt>) · [旧公共实际 5 次晚释放](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_OUTER_LATE_RELEASE_ACTUAL_V1.json>)

在已有四阶段 Probe 条件 57、当前已恢复 Runner 硬门 29、Receiver 19、内部关闭与输出旧条件 5 的保守拼接下，晚回成功为 **139／128**，还未加独立双路尾读。这是可审分项重建，尚无证明所有最坏前缀同次可达，不能视为实际超额样本。Receiver 的 locator 正文读需要相应链齐、Worker 真实终态和两路 EOF，后续应核它与未决持有、内部释放的真实互斥，或找到实际减项。正式入口的扩展用途只留一项，当前小块实现需要 11 项，仍不可启用。[当前 Runner 收尾](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_RUNNER_V32.ps1>) · [Runner 硬门](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RUNNER_V26_NATIVE.cs.txt>) · [Receiver 收尾](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_SUPERVISOR_V25.ps1>) · [条件分项数据](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_OUTER_PENDING_SEAL_HEX_AND_TAIL_DELTA_V1.json>)

正式四阶段启动 0 次，唯一额度保留。当前局部候选尚待完整 R2/R3、真实 R5/R8、运行时和具备无 Job 的管理员入口。
