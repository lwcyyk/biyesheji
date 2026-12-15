# R56 与现有直接 ABI 的接口差集

对已发布 R56 V3 源码、现有 Windows SDK 和 `g2_platform_abi.c` 作静态调用名核对。现有 ABI 声明 **41 个 Win32 名称**；H 与 L/W 各自 `Native` 的 25 个具名签名都能在该名称表中找到。

沿 ROOT `Protection` 对 SDK 的静态调用和 SDK 方法调用关系，至少有 8 个具名接口未出现在该 41 名称表中：`AccessCheck`、`ConvertSidToStringSidW`、`ConvertStringSecurityDescriptorToSecurityDescriptorW`、`DuplicateTokenEx`、`FlushFileBuffers`、`GetSecurityDescriptorControl`、`GetSecurityDescriptorOwner`、`LocalFree`。ROOT 还直接使用 `NtCreateFile`、`NtQueryObject` 和 `SetFilePointerEx`，这 3 个也不在表中。当前可见差集至少 **11 个不同名称**。

这是静态名称下界。动态分派、其他 SDK 方法、结构体／缓冲区、线程内 LastError、返回槽及 UNKNOWN 保管可能增加范围；名称相同也不能证明调用参数、ABI、权限或失败语义等价。现有扩展来自另一角色，尚不能直接替换 R56 的 `ctypes`；V273 的 11 项映像节省仍是条件算术。

若继续采用成熟的 Win32／CPython 直接绑定，需在隔离后继中覆盖实际差集，保持真实目录创建、令牌访问检查、源柄身份、进程与 Job 语义，再以真实原件／失败对照核验；正式运行时的映像集合和资源费用须重新测量。这属于既有接口的工程接线，当前没有提出新的研究机制或声称性能分离。

本轮为只读静态核对，未修改现有 ABI、SDK 或 R56 源码，也未启动正式 Native；正式 Native 启动记录 **0 次、剩余 1 次**。

- [接口差集与来源摘要](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_DIRECT_ABI_GAP_V1/actual.json)
- [差集审计程序](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_DIRECT_ABI_GAP_V1/audit.py) · [映像差额对照](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_CTYPES_IMAGE_DELTA_ACTUAL_V1.md)
