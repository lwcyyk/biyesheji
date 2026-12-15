# R56 受保护运行包实际发布与独立回读

按 V255 的计划，Windows 正常提升后的准备进程 PID `48156` 对 `D:\G2-CC02-FormalHostCode-V1\G2_R56_PY312_V1` 执行一次新建发布。实际创建 **10 个目录、88 个文件，正文 9,799,773 字节**；发布者逐件记录同物身份、普通识别令牌权限、受保护 DACL 和完整摘要，外层以原进程柄确认退出 0 并记录关闭返回。发布者的跟踪柄与待确认保留对象均为 0。`ShellExecute` 路径没有捕获该准备进程的 stdout／stderr，这项缺失保留在外层回证中。

随后由独立普通进程取得已核管理员控制台的实际链接识别令牌，对全部 **98 个对象**再次调用当前 `Protection.protected`：10 个目录身份匹配，88 个文件逐一在只读柄上回读完整原文、核 SHA-256、EOF 和末态身份；十个目录的实际条目也与计划相符。该次独立检查 SDK 账为 **1,663 次 I/O／Win32 charge、10,414,357 个请求字节**，目录枚举、解释器装载和进程退出另计。它属于发布后的独立研究核验，正式运行的 32 MiB 预算未使用。

发布后的 `python.exe` 以隔离参数启动一次非正式导入夹具。重绑定 ROOT、H、L/W 的定义及各自 `runtime()` 和 SDK 定义均可加载；`_ctypes.pyd`、`libffi-8.dll` 的观察路径位于新运行包，SHA-256 使用 `_sha2`，观察到的其余绝对模块来源为新包或四个具名测试源。夹具退出 0，原进程柄、stdout 和 stderr 的 EOF 均有回证。沿用的夹具 JSON 中 `STAGED_TREE` 是位置分类标签，该次实际路径为已发布的 `G2_R56_PY312_V1`。夹具没有调用正式 `main`、准入或目标测试。

发布者在最终记录前计 **5,606 次工作调用、30,219,839 个 SDK 请求读取字节、9,818,594 个写入请求字节、101 次收尾调用**；另有前置 231,983 个请求字节、最终记录及外层费用，须按 V255 预留单列。发布、独立回读及导入夹具不证明全部正式 R1–R8、完整加载闭包、预先存在的可写映射排除或发行者从初始化前到终态的连续保管。旧运行包及其 ACL 未改。

R56 的正式 ROOT 源码目录及独立发行者仍待准备，原 28／54 Driver 仍固定旧解释器路径。正式 Native 上次登记启动 **0 次、剩余 1 次**；G2 保持未完成。

- [发布记录](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_RUNTIME_PUBLICATION_V1/publication.actual.json) · [外层原进程终态](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_RUNTIME_PUBLICATION_V1/launch.actual.json) · [逐项意向与回读日志](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_RUNTIME_PUBLICATION_V1/publication.journal.jsonl)
- [98 对象独立回读](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_RUNTIME_INDEPENDENT_READBACK_V1/actual.json) · [已发布解释器导入回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_RUNTIME_PUBLISHED_IMPORT_COMPONENT_V1/rebind.terminal.json)
