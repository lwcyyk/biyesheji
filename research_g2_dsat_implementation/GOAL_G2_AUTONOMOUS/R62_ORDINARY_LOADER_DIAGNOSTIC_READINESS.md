# R62 写受限普通启动诊断的具体执行范围

**已冻结一项无 Job 的单次普通诊断，可直接检验当前写受限进程是否进入内置 Python 脚本。** 固定子命令只运行 `import sys; sys.exit(37)`。外侧保留真实创建柄，核子进程映像、实际受限主令牌、创建时间、会话、桌面初态、恢复回值与退出码。若再次出现 `0xc0000142`，本项能记录该次真实启动推进到的边界，确切 DLL 及其初始化错误仍须有独立来源。 [唯一执行申请及原命令输入](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_ORDINARY_LOADER_DIAGNOSTIC_REQUEST_V1.json)

## 现机已有工具与能取证的范围

仅作元数据检查。PATH 可定位系统 `wpr.exe` 与 `logman.exe`。未在 PATH、两处标准 Windows SDK x64 目录和当前普通 WinDbg Appx 项中找到 CDB／WinDbg。`Get-WinEvent -ListProvider` 对 `Microsoft-Windows-Loader` 和 `Microsoft-Windows-SideBySide` 返回 `NoMatchingProvidersFound`。这限于当前命名注册查询。已注册 `Microsoft-Windows-Kernel-Process` 的版本 0 事件 5／6 为 ImageLoad／ImageUnload，schema 包括像基址、尺寸、PID、Checksum、时间戳和名字。由这些字段可核某个映像已被报告映射，无法确认它自己的初始化代码已经成功或失败。没有创建追踪、修改注册表或设置调试器。 [前轮同一桌面和来源边界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_WR_WINDOW_CONTEXT_AND_LOADER_BOUNDARY.md)

因此这份准确申请使用已有固定解释器和标准 `CreateProcessAsUserW` 启动一次自有临时受限进程。它与正式 R62 的三个 Job、三个子进程、Barrier 和原始批准完全分开，不调用项目入口。父命令由固定 Python 读取请求中 `parent_stdin_utf8`，父参数为 `-I -S -B -X utf8 -`，工作目录 `D:\毕业设计`。实际一次执行前须核请求原文件 SHA-256 和研究者真实决定。成功或失败均保留输出，不追加另一试验。 [确切测试范围](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_ORDINARY_LOADER_DIAGNOSTIC_REQUEST_V1.json) · [正式一次 Job 试验与现有权限](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/HUMAN_APPROVAL_BUNDLE.json)

## 静态检查和临界分支

从请求的父 stdin 解析完整 AST。静态核定单个 `CreateProcessAsUserW`、单个 `ResumeThread` 以及最多一个只对已知自有子进程的 `TerminateProcess` 调用点。禁用的实际 Job、Trace、ACL、注册表和远程动作均无入口。使用本机标准类型核验 `STARTUPINFOW=104`、`PROCESS_INFORMATION=24`、`SID_AND_ATTRIBUTES=16`，`lpDesktop`、进程 PID 字段与 SID 数组起点位移分别为 `16/16/8`。`lpDesktop=NULL` 和当前透明的父／子线程观测作为状态表保留。实际处于创建初态时尚未可读取的桌面保持未知。

用内存替身执行原拟定代码的五项控制流。普通退出 `37` 和 `0xc0000142` 均保留真实结果槽。Create 失败即使有不明的输出槽，只保留未知，无权认领这些句柄。超时与恢复计数异常分支对已核可拥有对象只请求一次停止，并观测到具名替身终结和原清理。全部五项只调用内存替身；没有执行原 `CreateProcessAsUserW` 或 Win32 清理。完整命令同时核对实际解释器字节、父子各自精确 argv、当前限制 SID 和当前返回的主令牌。 [原申请的静态预检登记](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_ORDINARY_LOADER_DIAGNOSTIC_REQUEST_V1.json)

这个诊断不先触及加载安全配置、历史目录、真实 R62 Policy/Approval、任何用户数据或凭据。待执行次数最多一次，实际调用 Create 即消费本次额度。8 秒等待和停止后 4 秒等待是所请求的值，物理 OS 阻塞和真正退出必须照实记。现有目标的所有验收条件继续保持本身范围。 [既有正式 `ONE_SYNTHETIC_NATIVE_RUN`](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/HUMAN_APPROVAL_BUNDLE.json)

`R62_ORDINARY_LOADER_PROBE_STATICALLY_READY_ONE_DISTINCT_APPROVAL_PENDING`。已准备该项可独立决定的精确命令。研究者可按该请求 SHA 作一次批准或拒绝。工程代码、目录权限、旧授予、正式原生资格和定向回归当前都未运行或改变。 [独立请求及其判定字段](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_ORDINARY_LOADER_DIAGNOSTIC_REQUEST_V1.json)
