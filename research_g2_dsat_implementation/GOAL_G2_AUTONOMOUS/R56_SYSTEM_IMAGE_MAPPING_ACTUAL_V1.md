# 21 个系统源原柄与子进程映像的同物对照

非正式普通账户保管进程对 V271 的 21 个系统文件分别打开只读、禁止写共享原柄，核对 File ID、全文 SHA-256、受保护 DACL 和普通令牌权限，随后由这些原柄创建只读映射节。它将 21 个仅具 `SECTION_MAP_READ` 权限的节副本显式继承给已发布 Python 的独立子进程，并持续持有原件至子进程终态。

子进程仅装载 ROOT／H／SDK 定义及选定导入。21 个具名系统映像均为该进程自然加载；对每项，子进程用 `NtAreMappedFilesTheSame` 比较实际 `MEM_IMAGE` 与对应继承节的只读视图，**21 项均返回 0**。将第一项映像与第二项文件节错配时返回 `0xc00000d4`。子进程确认节访问掩码均为 `0x4`，清除继承标志并记录 21 个关闭返回；父进程持原进程柄确认退出 0、stdout／stderr 分别 EOF，终态后复核 21 个原件身份并关闭已跟踪柄。

保管进程 SDK 账为 **806 次工作 charge、43 次收尾 charge、25,227,729 个请求读取字节、峰值 64 个已跟踪柄**；另有真实子进程 **1 次**。SDK 快照中的 `process_starts=0` 只表示该 `Popen` 未接入 SDK 进程计数，不能解释为没有创建子进程。子进程记录中的 `explicit_source_body_reads=0` 仅可用于描述它没有对这 21 个系统源柄直接调用正文 `ReadFile`；夹具仍读取 ROOT、SDK、H 和自身代码，模块加载及映射分页的隐式 I/O 未计入该字段。

若把本次保管进程的 25,227,729 字节与 V269 采样的运行包 80 路径并集正文 **9,454,602 字节**各计一次，具名条件小计为 **34,682,331 字节**，比 32 MiB 多 **1,127,899 字节**；其余来源和费用未加入。该算术假设两组均需在同一次正式预算内完整读取，并不宣称实际正式执行已经超限。

本对照建立了**一个非正式子进程、一个持有窗口**内的实际映像后备对象对应；它尚不覆盖正式四角色、初始化前所有依赖、既存可写映射排除、完整资源账或合格正式发行者。未启动正式 ROOT `main` 或 Native，正式 Native 启动记录 0 次、剩余 1 次。

- [保管方、原进程及 21 项回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_SYSTEM_IMAGE_MAPPING_COMPONENT_V1/actual.json) · [子进程原始 stdout](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_SYSTEM_IMAGE_MAPPING_COMPONENT_V1/child.stdout.raw)
- [保管方源码](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_SYSTEM_IMAGE_MAPPING_COMPONENT_V1/parent.py) · [子进程源码](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_SYSTEM_IMAGE_MAPPING_COMPONENT_V1/child.py) · [完整 SDK 事件](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_SYSTEM_IMAGE_MAPPING_COMPONENT_V1/sdk_events.json)
