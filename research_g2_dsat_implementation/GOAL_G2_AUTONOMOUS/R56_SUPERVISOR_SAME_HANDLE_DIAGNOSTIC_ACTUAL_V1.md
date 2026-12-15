# R56 监督器 V2 同句柄终态对照

在一次独立的普通无害子进程对照中，直接提取监督器 V2 的 `snapshot` 函数和同一身份判断，分别在子进程存活及退出后使用原进程句柄查询。两次记录的 PID、句柄值和创建 FILETIME 一致；首次退出时间为 0，终态退出时间大于创建时间。终态映像查询返回 Win32 31，终态时间仍完整保留，V2 判断同一身份为 true。[原回证](R56_SUPERVISOR_SAME_HANDLE_DIAGNOSTIC_V1/actual.json) · [独立逐项复核](R56_SUPERVISOR_SAME_HANDLE_DIAGNOSTIC_V1/audit_actual.json)

子进程退出 0，stdout 和 stderr 分别收到预期原字节并到达 EOF；原进程句柄随后关闭。此对照各调用 `GetProcessTimes`、`QueryFullProcessImageNameW` 和 `IsProcessInJob` 两次；这些数字只覆盖具名观察调用，进程创建、管道、缓冲及外层费用另计。当前进程处于工具 Job 内，测试未建立正式发行者资格。

本次运行独立于 V319 四角色夹具，也未执行其失败的 W 工作负载。V319 的终态时间在原句柄关闭前没有记录，历史身份状态继续保持 UNKNOWN；此对照提供后继代码的局部运行证据，完整监督器、初始化前来源、全链资源及失败路径仍需资格证明。

正式 Native 启动 0 次、剩余 1 次；G2 保持 active。