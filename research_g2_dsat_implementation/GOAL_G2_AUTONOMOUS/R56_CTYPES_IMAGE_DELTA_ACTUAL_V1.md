# R56 运行时 `ctypes` 的映像差额对照

用已发布的受保护 Python 启动两个非正式普通进程：二者导入相同的具名标准库集合，第二个进程额外导入 `ctypes`。外层持各自原进程柄，在子进程等待控制字节时枚举实际映像路径，随后确认两者退出 0、stdout／stderr 分别 EOF。

基线观察到 17 个映像路径，`ctypes` 样本为 28 个；新增 **11 个路径、文件元数据长度合计 11,201,824 字节**，没有观察到减少项。其中包括 `combase.dll`、`USER32.dll`、`ole32.dll`、`OLEAUT32.dll`、`_ctypes.pyd` 和 `libffi-8.dll`；完整列表见回证。这些路径都出现在 V269 的较宽样本中。路径、文件长度及进程映像枚举没有在本次独立证明加载对象与当前文件同物。

工作区已有标准 Win64 直接 ABI 扩展，受保护副本为 **28,160 字节**、SHA-256 `935353e17715ad15c08f6335a5ce3a6beb36a5822aa5dd7335176e9e7f91a0ca`。仅作算术对照：若 V269 具名单次路径读取方案中的上述 11 项都能经完整等价实现实际消除，且只新增这一个扩展，原 **34,548,482** 字节变为 **23,374,818**，距 32 MiB 余 **10,179,614** 字节；其他来源和费用尚未加入。

实际节省保持 **UNKNOWN**。当前 R56 ROOT、H、L/W 与 SDK 都依赖 `ctypes`，SDK 还显式装载 `user32`、`userenv`；现有 41 项扩展服务于另一执行角色，尚未证明覆盖 R56 的结构、权限、失败和句柄语义。对照结果说明值得核对接口差集，并不授权删除现有来源或宣布等价。上述两个进程均为非正式夹具，正式 Native 启动记录 0 次、剩余 1 次。

- [两进程映像与终态](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_CTYPES_IMAGE_DELTA_COMPONENT_V1/outer.json) · [具名差额](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_CTYPES_IMAGE_DELTA_COMPONENT_V1/price.json)
- [受保护直接 ABI 副本](D:/G2-CC02-FormalHostCode-V1/g2_platform_abi_935353e17715ad15_rx.cp312-win_amd64.pyd) · [现有 41 项实现](D:/毕业设计/auth-lifecycle/native/g2_platform_abi.c)
