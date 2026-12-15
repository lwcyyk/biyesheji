# CC02 V7 的 R2 预派发实账与收尾路径复核

## 已执行的来源核验

从已经锁定的外围 V7 联编件，仅调用该构建的 InspectPerson、ExactPins 和 LoadInputs。当前调用者是普通主令牌。身份方法核验当前实际进程，故本次实测覆盖成功查询的调用量，正式提升资格继续沿原现场证据及实际派发门核验。Main、正式票读取、保护主件创建和四阶段均未调用。九件实际来源均用原入口检查通过，包括已发布 Probe V12。尾持有四件 Pin 已由本次取证释放。 [实际计量与逐项结果](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_R2_PREDISPATCH_SOURCE_ACCOUNT_ACTUAL_V1.json>)

| 预派发责任 | 调用 | 请求读取字节 | 状态 |
|---|---:|---:|---|
| 宿主查询与释放 | 11 | 1,580 | 实际，普通令牌对照 |
| 九件来源打开、元数据、内容、Probe DACL、五关闭 | 63 | 475,336 | 实际 |
| 正式包打开、长度、读取、关闭 | 4 | 最多 12,297 | 源码上界，正式包缺席 |
| 本构建之后才转入 Dispatch 的小计 | **78** | **最多 489,213** | 74 次实测，其余条件 |

来源开柄及四项元数据每件五次。九件内容需要十二笔读取，其中 dotnet 三笔、Supervisor 两笔，其余各一笔。Probe DACL 另一次，四成员及 Probe 的五项早关照计。每源最后一笔请求一个尾部探测字节。夹具读取 V7 程序集 167,936 字节用于锁定本次测量，未把它混入候选自身的 74 次；正式装载责任仍须按实际入口计。原 R2 合同纳入实际可用输入验源。Dispatch 在预读之后捕获共同 R8 时钟，这个时间分界不会将 78 项免除出 R2。 [预派发代码](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_OUTER_FORMAL_ENTRY_V6.cs.txt:273>) · [R2 原合同](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_WINDOWS_HOST_QUALIFICATION_DECISION_BUNDLE_V2.md:40>)

旧工作条件分项 432＋310＋78＋32＋6＋5＝863 是先前分项上界拼接，其中 78 指 Receiver，32 指外围正式派发，均不含本次实测的预派发资产。加入这批调用后的同口径条件和为 941，比 896 多 45，尚未加入外层双路工作读请求等余项。941 不构成实际同次调用下界，也不能推出任何实际运行一定超额。当前需要收紧高层硬门与真实可达前缀之间的差，或在不解除物理 pin 和独立性前提下消除同次重复验源。单靠旧 863 及局部 R2 闸通过已不足以准入。 [旧分项](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_V43_R2_EMBEDDED_TPA_V1.md>)

## 收尾的互斥前缀

Receiver 尾部 19 次中的一笔定位正文读取，必须实际收到定位消息、阶段链齐、Worker 终态和两路 EOF。定位开关未清除时，Receiver 的成功门明示要求非定位。成功内联路径至多 18 次。定位回读不能与有效外层内联成功检查同次发生。Runner 的 34 次预恢复门由 StopKnownUnresumed 启用，触发条件包括该子进程的 Resume 尚未发出。即便是第四次创建失败，该次 Probe 正文未执行。该路径按已经开始的前三次 Probe，使用不超过 42 的前缀，而非叠加第四次自身的 16 次尾部。 [Receiver 定位与成功条件](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_SUPERVISOR_V22.ps1:708>) · [Runner 停止门](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RUNNER_V24_NATIVE.cs.txt:1150>) · [Probe 已有前缀](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_PROBE_WORK_CLOSE_ACCOUNT_V1.md>)

在四角色全部通过、Runner 发送内联成功的分支，Runner 明示尾部上界是 **21**。一次是凭据原分配释放预留。成功路径保留的十二项是 Receiver 原进程引用、普通父进程引用、八目录句柄及两个文件 Pin。Writer 的原进程和令牌、普通主令牌以及 Recovery 用完的凭据对象已在工作路径明确释放。最后为 journal 写、同步、关闭三项，最终报文发出、应答、正文三项，以及两管道关闭。没有把提前预留的 CredFree 和后面的 SecureString 释放当作同一项。 [凭据预留](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RUNNER_V24_NATIVE.cs.txt:611>) · [工作段出清](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_RUNNER_V28.ps1:303>) · [Runner 末态](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_RUNNER_V28.ps1:337>)

在进入 ObserverAfter 之后发现失败且未启用预恢复门时，Runner 已知的 21 项之外至多有 1 项末阶段原进程和 4 项 Native 尾关闭。后者为当前普通阶段可仍持有的令牌、原线程及两个连接，已经借给未完成读取的连接不发关闭。捕获读使用工作计量。定位和内联分支各只用一次最终报告和一次原 journal 末记录。于是该分支的 Runner 源码条件上界为 **26**。原 29 次硬门继续存在。 [普通末阶段创建和 finally](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RUNNER_V24_NATIVE.cs.txt:1268>)

Supervisor 已经运行四阶段的分支，原 Runner 进程句柄、原映像 Pin、同物证据副本各关闭一次。另保守列托管 Runner DLL 的原生 ReadLease 关闭一项。后者由真实 Worker 在结束前关闭，旧三项账仅覆盖 C# 持有者。已互认启动下，Supervisor 最终输出预算仍是一笔。 [入口释放](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_SUPERVISOR_ENTRY_V43.cs:364>) · [证据副本与回报](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_PROTECTED_SUPERVISOR_PROGRAM_V4.cs:219>) · [原生 DLL 保管](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_HOSTED_RUNNER_ENTRY_EMBEDDED_TPA_V3.cpp:308>)

| 分支 | 旧候选 Probe 条件上界 | Runner 明示 | Receiver | 内部释放与回报 | V7 外围上界含扩展 | 尚未加尾读和其余责任的小计 |
|---|---:|---:|---:|---:|---:|---:|
| 有效内联成功 | 57 | 21 | 18 | 5 | 18 | 119 |
| 有效内联成功且允许扩展 | 57 | 21 | 18 | 5 | 19 | 120 |
| 已知退出、缺 EOF 或内联失败 | 57 | 26 | 19 | 5 | 18 | 125 |
| 先未知终态、原柄随后确认并回收 | 57 | 26 | 19 | 5 | 19 | 126 |
| 未进入第四 Probe，含可能的预恢复停止 | 42 | 34 | 19 | 7 | 19 | 121 |
| V7 外围已准备但尚未恢复 Supervisor | 0 | 0 | 0 | 0 | 19 | 19 |

最后两类的前缀与深路径互斥。未进入第四 Probe 的 7 是放宽计价，含可能留下的初始线程和未互认时第二笔回报操作。第三行仅用于外层已知终态且无需成立有效内层成功记录的失败。若内层成功已成立而外层随后因峰值、封存或释放拒绝，应从前两行计费，继续保留无通过结果。V12 与 V11 的角色主块保持，旧 57／42 被保留为条件分项，非针对 V12 全角色的实测。没有从本表发放正式票。外围读仍有独立预留，宿主固定入口的异常输出与迟返保管的最终责任尚需归属。R5、R8 和运行时信任继续待核。 [外层原账](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_OUTER_REAP_TERMINAL_REUSE_V1.md>) · [V12 源](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_LOW_RESIDENCY_PROBE_SOURCE_V1.md>) · [V7 预恢复回收](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_PRE_RESUME_PREPARED_ABORT_V1.md>)

本轮为只读源码路径与局部计量验证，候选源码与构建保持原字节。正式四阶段 0 次，余 1 次。凭据读取 0，保护写入 0，调度 active。
