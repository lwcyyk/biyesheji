# R56 Protection 构造器的普通令牌拒绝

固定 CPython 3.12 以隔离参数启动独立普通账户夹具，装载 V246 的 ROOT 定义、实际 `Protection` 构造器和已核定摘要的 CC02 Windows SDK。夹具使用合成预算和权源输入，仅查询自身进程及令牌；未运行 ROOT `main`、正式 H/L/W、Job、目标测试或正式 Native。

实际构造读取了 **187,148 字节** SDK，按原入口请求 **187,149 字节**，并完成 SDK 定义加载。其身份门得到：用户 SID 匹配、主令牌类型为 1、提升值为 0、非 AppContainer、解释器映像路径匹配，因而以 `R56_ACTUAL_ADMIN_HOST_REQUIRED` 拒绝。夹具在同一次真实身份判断处捕获已有结果，没有替代令牌查询。`actor` 和普通链接令牌均未赋值；SDK 账本中的已跟踪活体句柄与未确认保留句柄均为 0。

此次具名构造前缀计数为 **19 次 I/O charge、189,821 个请求字节、15 次 Win32 charge、13 次时钟 charge**。其中 4 次及 187,149 字节属于 SDK 源读取；另有 SDK 记账的元数据请求。这里的 charge 是候选代码的计费口径，无法直接等同所有内核调用或物理 I/O；独立观察者、解释器加载、fstat 内部成本、stderr／stdout 以及进程退出仍须另计。

观察者持原子进程句柄核对出生和退出，夹具退出 0，stdout 与 stderr 分别到 EOF，观察者记录原进程柄关闭返回。V1 首次夹具已观察到相同复合身份拒绝，但没有保存各子条件；V2 为补足实际令牌归因新开一次独立普通夹具，两次原始结果均保留。V2 只证明这个具体身份拒绝路径，尚不证明提升令牌成功路径、任意构造故障、完整外层发行者或真实未知句柄保管。

正式发行者、初始化前来源和完整 R1–R8／2 MiB／32 MiB 继续待证。正式 Native 上次登记启动 0 次、剩余 1 次；V228 与 V234 UNKNOWN 保持。

- [V2 身份归因和收尾回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_PROTECTION_CONSTRUCTOR_COMPONENT_V1/observe_v2.terminal.json)
- [V2 夹具](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_PROTECTION_CONSTRUCTOR_COMPONENT_V1/probe_v2.py) · [独立观察者](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_PROTECTION_CONSTRUCTOR_COMPONENT_V1/observe_v2.py)
- [V1 初始回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_PROTECTION_CONSTRUCTOR_COMPONENT_V1/observe.terminal.json)
