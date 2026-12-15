# R56 保管监督器终态记录后继草案

V319 的监督器先取得进程时间，再查询终态映像；后者返回 Win32 31 后，函数以异常退出，已取得的时间没有写入回证。[原结果](R56_ISSUER_PROTECTED_DEPS_IMPORT_ACTUAL_V1.md)保持 UNKNOWN，原进程句柄已关闭，历史结果没有补写，也不会自动重跑。

已生成 [V2 草案](R56_ISSUER_PROTECTED_DEPS_IMPORT_FIXTURE_V1/supervisor_v2.py.txt)，独立保存进程时间、映像及 Job 查询的结果或错误。草案在同一进程柄对象持续持有、PID 与创建时间一致、启动时映像匹配、终态时间有效的条件下，允许终态映像查询返回 31，同时保留该错误。其他映像查询错误、柄变化、时间缺失或身份不一致均不能通过同一身份判断。[源码摘要与范围](R56_ISSUER_PROTECTED_DEPS_IMPORT_FIXTURE_V1/supervisor_v2_static.json)

从草案提取的布尔条件通过 8 项内存对照，覆盖 31、其他错误、不同柄、创建时间不一致、缺失时间、缺失启动映像及终态映像匹配／不匹配。[对照结果](R56_ISSUER_PROTECTED_DEPS_IMPORT_FIXTURE_V1/supervisor_v2_controls.json)属于纯逻辑检查；Windows 同句柄终态行为、实际资源和正式发行者资格仍待独立证据。草案未执行；原尝试的单次启动槽保持占用。

正式 Native 启动 0 次、剩余 1 次。V319、历史 W 和 88 项 UNKNOWN 继续保留，G2 仍未完成。