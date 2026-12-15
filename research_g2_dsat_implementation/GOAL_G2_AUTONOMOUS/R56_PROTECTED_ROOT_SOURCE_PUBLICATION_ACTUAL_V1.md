# R56 ROOT 源码实际发布与路径核验

按 V257 计划，提升后的准备进程 PID `37832` 在受保护代码根下新建 `G2_R56_ROOT_SOURCE_V1`，发布 **1 个目录、3 份源码，共 196,971 字节**。外层以原进程柄确认退出 0 并记录关闭；准备程序的 stdout／stderr 未由 ShellExecute 路径捕获，这一限制保留在原记录中。

独立普通进程以实际管理员链接识别令牌重新检查该目录和三份文件：身份均与发布记录相符，`Protection.protected` 的所有者、DACL 和普通令牌权限检查通过，三份文件同柄全文 SHA-256、EOF 和末态身份均匹配；目录条目恰为三份源码。该次独立回读 SDK 账为 **75 次调用、224,590 个请求字节**，目录枚举和解释器等开销另计。

使用已发布的受保护 Python 和三份实际发布源码，非正式夹具检查了 9 项真实路径门：ROOT 提供者、H、L/W 及未来精确票据路径获得允许；同目录的其他源码或控制文件被拒绝。夹具退出 0，stdout／stderr 分别 EOF，原进程柄关闭返回。它没有调用正式 `main` 或运行目标测试。

发布者在最终记录前计 **217 次工作调用、632,538 个 SDK 请求读取字节、197,941 个写入请求字节、7 次收尾调用**；发布记录本身及外层费用另计。V257 准备说明的读取条件小计少算了 144 字节：按实际 SDK 计数、前置 201,786 字节和外层 524,288 字节预留，应为 **1,358,612 / 33,030,144**，原 V257 文件保持。该修正不改变正式 2 MiB／32 MiB 合同。

当前已实际具备受保护的 R56 解释器副本及 ROOT 三份源码。正式发行者、初始化前来源持续保管、完整运行分支与联合 R1–R8 仍待证；原 28／54 Driver 的旧解释器绑定也待处理。正式 Native 上次登记启动 0 次、剩余 1 次，G2 保持未完成。

- [发布记录](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_ROOT_SOURCE_PUBLICATION_V1/publication.actual.json) · [外层终态](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_ROOT_SOURCE_PUBLICATION_V1/launch.actual.json)
- [四对象独立回读](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_ROOT_SOURCE_INDEPENDENT_READBACK_V1/actual.json) · [真实路径门回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_ROOT_PUBLISHED_SCOPE_COMPONENT_V1/scope.terminal.json)
