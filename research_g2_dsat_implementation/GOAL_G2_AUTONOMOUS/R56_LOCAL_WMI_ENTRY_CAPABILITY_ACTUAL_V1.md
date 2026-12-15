# R56 本机标准创建入口能力

新增实测：提升调用者经本机 Win32_Process.Create 创建了 PID 35592，
创建 FILETIME 为 134405962857137738 的 Python314 诊断进程。
真实主令牌 Type=1、Elevated=1、AppContainer=0，实际 IsProcessInJob=False。
父方在进程存活时绑定 WMI 返回 PID 和创建时刻，完成 ACK 后经所持查询/等待柄确认退出 0，随后关闭柄。
提升调用者的原 PowerShell 子进程句柄、真实退出 0、双路 EOF 和原始 stdout/stderr 已封存。

WMI 暴露 PID。父方随后打开的查询/等待柄明确登记为后取句柄。
正式 ROOT 的原创建句柄须由该宿主在后续 CreateProcessW 时取得并持续保管。
本对照仅查询自身状态，无正式 Native/Job 创建、凭据读取、保护副本发布或服务/策略修改。
WMI 子进程的 stdout/stderr 未被该 API 捕获，其本地有界身份回证用于此能力样本。

对照差异和失败原样保留：显式 CreateFlags 的 V1 返回 21、无 PID；默认标志普通进程对照通过；
普通 WMI 再 runas 的提升子进程处于某个 Job，来源未定，其验收为 UNKNOWN；
提升调用者 V1 受继承的 launcher.slot 新鲜性检查冲突影响，缺少内层回证；
V2 仅修正该内外层门归属及外层缺回证封存，取得本次正向结果。
四份 WMI Create 返回记录已落盘；缺回证的提升 V1 调用量保持 UNKNOWN 0–1。

来源守卫、16 项完整回证及 109 源保管控制继续引用 V394/V395。
正式接入仍需受保护宿主源码、原生进程及流柄、初始化前来源连续性、
可信一次派发状态和完整 R1–R8。正式 Native 启动 0，剩余 1，G2 active、未完成。
