# CC02 截止收尾与原引用保管

## 可证伪的分离声明

具体输入是本轮实际创建、仍有活体的 Worker，其恢复调用已经发出但接收器无法确认终态。可同时存在一个尚未释放的阶段句柄、两个连接和一份原证据文件。度量是入口能否在无新增进程的条件下返回 UNKNOWN、是否仍持确切原引用、截止后新增的显式调用，以及能否阻止再次派发。

现有 Entry V14 的同步保管在该输入上进入 `Thread.Sleep(Timeout.Infinite)`，即使随后 Worker 结束也无法返回。等待真实终止后才释放是强常规的原柄保管方法，但会把等待时长加在入口响应上。已有的持久宿主内所有权交接可以保留同一资源并先退回不确定结果，候选复用该方法。预测入口把原引用放入同一可信进程的受限槽，给出 UNKNOWN 与可复核的持有事实，无等待或查 PID 代替原引用，无新的角色进程。在已知过期输入上，接收器的下一次显式调用计数应保持为零。若丢掉仍在使用的原引用、恢复作用未定时发送终止、截止后的分支仍开始写／关、误登记成功或重复派发，则拒绝。

用公开自有子进程和文件验证局部同物保管及已到期拒绝。实际保管槽只能由持续活体的已核外围使用，系统已发未返调用仍需另证。四阶段及保护目录不进入这些对照。

## 候选及实际对照

Entry V15 把同一个 Receiver 状态对象交给实际执行方。恢复分支在发出 `ResumeThread` 前设置已发标志，即使后续异常离开也可据此避开预恢复停止路径。确认未发过恢复且仍持本轮实际创建原柄时，才可在剩余时间内发一次停止。终态核验使用原柄和真实时间。已知到期或保管不明时，同一个进程中的单槽保留实际引用，退回 UNKNOWN，阻止后续派发。没有新增角色进程。原主文件仍由实际外围负责持有。 [Entry V15](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_SUPERVISOR_ENTRY_V15.cs)

Receiver V12 把普通段和尾段的单调时间判据放入显式计量入口。定址写和同步分别在发出前通过判据。回执版本 8 增加未解除的两路管道标志。已收到的阶段柄和尚未关闭的两路引用可随原状态对象移交。达到截止时未发写入、已发出写入及已发出同步分别有独立状态。只有同步成功才确认回执完成，迟到或内容效果未确证继续为 UNKNOWN。成功封存仍计两次。 [Receiver V12](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_SUPERVISOR_V12.ps1)

公开对照用 Windows `CreateProcessW` 实际创建自有挂起子进程。已过期的工作计量、回执写入和预恢复停止入口各发 **0** 次，原文件起始字节保持。未到期的同柄封存真实写与同步各一次。夹具确发恢复后，保管槽返回时原 Worker 仍活着，原线程、原文件及待保管管道均为原引用。再次派发在入口计数 **0** 时拒绝。夹具随后发出自身事件，通过原进程柄核同一出生的实际退出 **37**，再释放夹具资源。 [原始回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_DEADLINE_CUSTODY_ACTUAL_V1.json) · [可复核夹具](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_DEADLINE_CUSTODY_EXECUTED.ps1.txt)

## 实际外围仍需闭合的条件

本机用只读原进程句柄确认 PID 61200 仍为同一出生的提升候选窗口，实际映像为 `C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe`，处于 Job 外。当前工具进程仍在 Job 内。Entry V15 的宿主门要求冻结的 `C:\Program Files\dotnet\dotnet.exe`。因此已确认窗口可作为用户操作现场的证据，尚不能承担现行同进程接管的实际宿主角色。不能将工具令牌、已有窗口或窗口名当作该角色的实际发起及持续保管。 [旧令牌证据](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_EXTERNAL_WINDOW_READONLY_ACTUAL_V1.json) · [入口宿主门](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_SUPERVISOR_ENTRY_V15.cs:238)

计量检查覆盖截止后开始新动作，已经发出的同步磁盘操作是否会在期限内实际返回仍需验证。静态槽只保证宿主保持活体时的持有，实际外围须维持这个进程及原文件，完成 15,360 起的独立耐久见证，并处置迟到操作。待验收的还有合格宿主的三进程及内存分项、受保护 Probe 和联合量化证明。当前只读查询拟用 Probe V9、运行范围和合成回执均缺席。正式四阶段启动、本轮凭据读取及保护写入均为 0。单次额度保留。
