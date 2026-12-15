# R56 SDK 的同柄权限与完整散列

以现有管理员控制台的实际链接识别令牌，对 SDK 目录和 SDK 文件再次执行 V246 `Protection.protected`。文件使用只读且禁止写共享的同一文件柄，先核身份和有效权限，再分三次读取完整 **187,148 字节**、请求一次 EOF，并在关闭前用该柄复核 File ID、长度及删除状态。实际 SHA-256 为 `1a8397bec67994ad92746c8de3f56b64e7fd80e1538203f107ba3c1e041a973d`，与固定 SDK 摘要一致。

同一文件柄的卷／File ID 组合值为 `ea66413a66410931638c1b00000002000000000000000000`；对象所有者为 Administrators，普通识别令牌最大权限为 `0x120089`，通过当前写入类权限排除门。目录的普通最大权限为 `0x1200a9`。三次正文请求与返回分别为 65,536、65,536、56,076 字节，EOF 请求 1 字节、返回 0。SDK 跟踪句柄均关闭，活体和待确认保留句柄归零；探针另持有的控制台及原始令牌柄均记录关闭返回。

本次具名 SDK 计数为 **44 次 I/O／Win32 charge、202,269 个请求字节、34 次时钟 charge**。与 V250 的权限检查样本相比，增加 4 次 ReadFile、2 次结束元数据查询和 **187,197 个请求字节**；这是两次具名观察的 SDK 口径差额，其余探针、解释器及加载费用另计。

测试使用实际现存文件、合成资源上限和普通夹具进程，没有启动正式 ROOT 或修改源文件。SDK 模块为执行核验而在同柄守卫取得前已装载，因此此结果覆盖守卫持有期间的权限与字节观察；发行者对加载前来源的持续保管、已存在可写映射的排除、完整运行时来源及 R1–R8／2 MiB／32 MiB 仍待证。正式 Native 上次登记启动 0 次、剩余 1 次。

- [同柄身份、散列与实际计数](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_SDK_SAME_HANDLE_PIN_COMPONENT_V1/actual.json)
- [对照程序](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_SDK_SAME_HANDLE_PIN_COMPONENT_V1/probe.py)
- [此前权限样本](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_SDK_OBJECT_ACCESS_ACTUAL_V1.md)
