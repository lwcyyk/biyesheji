# CC02 轻量实际入口及启动准入

真实四阶段仍是 ObserverBefore、Writer、Recovery、ObserverAfter 的一套执行。本轮完成轻量生产入口、同钟截止、组件保护发布和实际入口诊断。合成四阶段启动和凭据读取均为 0。 [活动账本](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/GOAL_STATE.json)

## 已完成的入口及部署

- 基于已实测的本机 .NET 9.0.10 构建 Supervisor V1 生产入口。生产分支从明确的技术预算合约进入，验原 Win32 句柄和真实出生，创建挂起 Runner，交付原进程、线程与受保护回执，由接收器在原对象及两条管道已验证后恢复一次。若恢复后终态或交接未知，保留原柄。普通阶段、保护尾部及凭据代码保持现有范围。预检模式不会进入 Runner。 [构建源码](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_SUPERVISOR_ENTRY_V1.cs)
- Runner 由独立 Supervisor 给出同一系统单调时钟的工作和最终截止，第二窗不越过共同截止。该次只改 PowerShell 时序和门，预编译内嵌组件的源范围保持。 [Runner V12](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_RUNNER_V12.ps1)
- 轻量入口、运行时配置、Runner V12、Runner 库、Probe V8 和启动核验范围共六个固定物件，实际在既有保护目录无覆盖发布。逐件保护 DACL、同柄真实写后回读、摘要、File ID 由发布者保存。独立普通回读再次匹配所有六件的原摘要及长度。核心发布实账 146 次、544,752 字节读取、240,058 字节写入、16 次关闭。发布者原柄退出 0，准备费用与唯一四阶段运行分开。 [六件保护发布回证](C:/ProgramData/G2-CC02-SlotQualification-V1/tool/CC02_FOUR_PHASE_BOOT_PACKAGE_PUBLISHED_V1.json) · [发布者真实终态](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_BOOT_PACKAGE_TERMINAL_V1.json)

## 实际拒绝点

对保护的 V1 入口单独发起一次 boot-check，.NET 进程原柄确认退出 2，未生成启动回执。启动代码只有完成创建前门才会预留回执及创建 Runner。V1 没有把创建前拒绝写进持久回执，因此保留具体拒绝为初次未知。该动作没有使用真实四阶段模式。 [V1 调度与终态](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_BOOT_ENTRY_TERMINAL_V1.json)

派生并单独保护发布 V2 以输出创建前诊断；该模式在任何子进程创建或四阶段效果前返回。第一次 V2 收集器在无错误流时对空值读取 Length，退出 1，两个保护物件已成功发布。改正收集器，以独立只读诊断采集到真实 V2 子进程终态和拒绝。实际为 HOST_JOB_AND_TIME:SUPERVISOR_JOB_OR_CREATION_TIME，退出 2，准备账 4 次、36 字节，workerCreated 为 false。源码中 IsProcessInJob 与 GetProcessTimes 的查询成功之后才会到该分支，外层实际保留的同一进程创建 FILETIME 为正值。拒绝位于既定 No Job 提升宿主条件。保留 V1 拒绝、V2 发布和第一次收集原终态，未重发 V1 启动。 [V2 实测保护回证](C:/ProgramData/G2-CC02-SlotQualification-V1/tool/CC02_FOUR_PHASE_ENTRY_V2_PREFLIGHT_ACTUAL_V1.json) · [V2 发布回证](C:/ProgramData/G2-CC02-SlotQualification-V1/tool/CC02_FOUR_PHASE_ENTRY_V2_PACKAGE_PUBLISHED_V1.json)

## 尚待闭合

该次真正发现的是当前受控启动路径下的宿主条件，不据此推断本机所有合法入口都不能提供无 Job 宿主。保持现有隔离和系统策略。应使用能提供本机真实提升、无 Job 和原柄的既有合格入口，实际再次判定运行准备。上轮 R2 阶段条件数 884 尚未计尽实际入口和模块读取。当前代码的较长正常路径在创建子进程前可见 16 个直接准备调用，Runner 固定库还需打开、查长度、读和关。如果只抵扣旧条件模型已经预算且确实相同的创建和回执预留两项，条件估计为 902，仍差六次，尚未包含额外测量。需要合并全账，不能据旧阶段数排定完整运行。两套实验令牌的实授范围、Writer 与 Recovery 的完整运行和 R5 实际校核均待证。 [原 R2、R5 阈值与被动状态](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_PROTOCOL3_AND_R5_ADMISSION_V1.md)
