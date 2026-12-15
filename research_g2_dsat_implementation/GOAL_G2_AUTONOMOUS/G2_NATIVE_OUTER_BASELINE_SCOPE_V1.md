# 通用原生Win32外层基线接入

用户现有总授权覆盖此工程工作。该实现直接采用通用Win32独立观察器，作为最强通用方法的工程基线；新增研究候选机制0、预测研究分离0，不把运行时替换当作创新。原CC02研究结论和历史机制声明保持原有证据边界。

## 已有证据改变了接法

只读盘点按物理File ID去重：Framework106项已识别提供者正文228694928字节，Core145项174573464字节。完整正文没有读取。Framework仅已加载的System.Management.Automation.ni.dll为34720768；Core的System.Management.Automation.dll与System.Private.CoreLib.dll合计35700400。若当前Root按每个实际代码提供者整文件核证一次，最小这些项已经超过33554432。该排除属于指定编译方式，实际来源超限保持UNKNOWN。

## 唯一新基线

新增native/g2_native_outer_entry_v1.c及对应构建配方。复用S8已有SHA/JSON/句柄/身份/计数器，不加载Python、CLR或ShellExecute；S仍是现有保护S8。新Root只用自己的高权限主令牌CreateProcessW挂起启动固定S8，保留返回的原进程/线程句柄，核实际PID/创建时刻/映像和高权限同主体现实令牌后恢复。

Root为自身建立一个无KillOnClose的生命周期内存Job Y，约束Root/S/P/H/L/W共六个进程；Root始终保留独立S句柄。S原G和P私有R/O/I保持，整体实验Job新增Y一项、总5项，进程总6。Root不会TerminateJobObject(Y)而伤及自身；停止时仅对所创建的S原句柄请求一次TerminateProcess，S退出的原G保留原KillOnClose责任，Root再以Y活跃数1核验只有Root存活。新增范围与费用在Root层显式登记，S子域原资源声明不改成全域通过。

Root管道/文件日志为单独受保护对象。Root报告保留原进程身份/终态、Job提交与回读、每API/阶段请求和调用计数、关键最后原返回、逐句柄关闭状态、真实两路原字节与EOF、资源及时间。Root是新计量主体，采用固定聚合加关键事件格式，完整原P/S字段保持；新增字段完整计价。

## 时间和未知保管

R57原合同明确90/115/120是checked工作/收集/最后清理准入，阻塞和调度时延另有责任，STRICT_120S_COMPLETION_PROVED=false。Root沿用这一口径：90秒仍未终态则请求停止，115秒停止新的收集，120秒停止新的checked清理。终态仍无法证实时保留UNKNOWN和原句柄，持久化已确认前缀后进入已经发出的保管等待；不声称所有OS动作均于120秒内完成，不自动重跑。未能观察到正常终态/资源/EOF的尝试继续不满足完整G2验收。

实现有inspect和observe两个显式模式。inspect只核实际Root和受保护包，不创建Job或S。observe须先通过Root独立来源、原S全域证明、Root费用/内存/保管资格及真实授权的全部门，再消费Root一次性声明。当前草稿门均false，观察运行停在消费之前。代码构建/内存检查不生成虚假资格。

## 预算与来源

2MiB和32MiB硬数字、P四消息和原3私有Job保持。Root新增Y、进程、所有Root调用/内存/报告、源输入与前后缀均入额外分量。Root的新PE正文也收费。此时的Kernel/库内存、完整G4、R8未知保管和B–H联合全界仍需证据，所有完整资格继续false。当前只实施基线与静态检查，正式Root观察/S8/P2启动均0。
