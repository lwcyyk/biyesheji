# CC02 待定流式封存与晚回收同次对照

## 可证伪的分离声明

输入为当前真实读过两个 4,096 字节前缀、截止时两尾哨兵仍在途、同一原进程尚未退出的局部候选。具体实例使用同一公开原进程和同一自有带 Arm 的主件，在确认原 8,472 字节待定记录之后，较晚放行两路和原进程。把早期有界封存和后来五次查询及端点释放视为互斥，在此输入会少计同次真实调用。最强常规把同一拥有权下的两个响应阶段实测串起来。候选见证使用同一办法，预测先实际封存 16 次、随后原柄回收五次，原 UNKNOWN 记录不被提升或重新封存。若真正原句柄再次核到此前未证的退出，则后续同次责任还包括主件、 原 Supervisor、四项 Pin 共六项明确释放。保留每阶段停止及重复拒绝。

度量为原进程、实际两路、前缀冻结、同一原主件和命令时序，不把外部模拟关系当正式资格。仅在公开夹具中初始化用于复用两段生产方法的局部拥有者；不更改正式角色、原截止、原目录或联合预算。从最新实际源码核对，settleUntil 是 I/O 结算截止，原进程回收仍用共同尾窗。此轮核其真实效果，不把该截止解释为新的禁止条件。


## 同次真实结果

| 原拥有者阶段 | 调用或确认数 | 实际结果 |
|---|---:|---|
| 初次原进程仍活体，两路在途 | 16 | 读请求 17,968，原位写回 8,472，UNKNOWN 原记录完整 |
| 晚确认同一原进程和端点 | 5 | 原进程退出 0，两条原端点已关闭 |
| 成功关闭剩余原拥有对象 | 6 | 同一原进程引用、主件和四个真实只读 Pin 均关闭 |
| 重复晚回收 | 0 | 原时间与一次性守卫拒绝 |

公开进程 PID 11604 从原进程对象确认终态和 stdout、stderr 两路 EOF。封存、晚回收与关闭使用同一原进程、主件和原管道。晚回收前后从同一主件读回，原 UNKNOWN 格式、字节、来源区均相同。夹具只连接生产方法所在的局部拥有者字段，使用真实 Win32 对象；未把夹具注入的链接字段录为生产启动资格。两个端点回收次数由原 ReapResult 实发；最终六个关闭由原 ReleaseOriginals 函数和实际六个已经关闭的句柄核定。[真实同次回证](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_PENDING_STREAM_LATE_REAP_ACTUAL_V1.json>) · [执行源码](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_PENDING_STREAM_LATE_REAP_FIXTURE_V1.cs.txt>)

当前 V19 冻结的启动路径仍使用原整区封存。实际 V16 本地流式候选已证同次外围责任 **16＋5＋6＝27**，因此不能将终止不明封存与晚返回收作互斥减项。原源码在 ProcessTimes 或 ExitCode 首次查询缺项时仍可进入流式，保守外围上界为 29。跨角色 139／128 是含该 29 的条件分项算例，仍未加入双路尾读；此局部见证只排除了上述三个外围阶段的互斥，不能作为四角色真实超限样本。[当前联合差额](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_PENDING_STREAM_LATE_REAP_JOINT_DELTA_V1.json>) · [实际晚回代码](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_OUTER_INHERITED_LANES_V8.cs.txt>) · [尾部释放](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_OUTER_FORMAL_ENTRY_V15.cs.txt>)

原合同明确规定先在 settleUntil 等待原 I/O 结算，再保留共同尾窗余量完成原进程查询及释放。核源后保留该时序。后续需要找到可实证的调用节省或跨角色约束，并闭合一直未决时的独立保管。当前 R3 只覆盖具名子集 262,007 字节，R5、R8 与实际执行资格未闭合。正式四阶段 0 次，余 1 次。[冻结时序合同](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_BOUNDED_LATE_SETTLEMENT_V1.md>)
