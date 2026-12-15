# R56 V9 受保护来源发布与独立回读

一次提升准备在 `D:\G2-CC02-FormalHostCode-V1\G2_R56_DIRECT_SOURCE_V9` 新建目录和 16 份候选副本，共 303009 字节。发布前 16 个来源均完成同柄散列、末态复核和复位，跟踪柄归零。准备进程 PID 30940 退出 0，原进程柄关闭；ShellExecute 的 stdout/stderr 未捕获，该限制保留在[启动回证](R56_DIRECT_V9_PROTECTED_PUBLICATION_V1/launch.actual.json)。[发布回证](R56_DIRECT_V9_PROTECTED_PUBLICATION_V1/publication.actual.json)记录 16 项摘要及身份匹配，跟踪柄和保留未知对象均为 0。

独立只读进程绑定现存管理员控制台 PID 7764 的实际主令牌与创建时间，并使用其链接普通识别令牌复核新目录及 16 份文件：文件身份、完整 SHA-256、EOF 和发布记录一致；所有对象的 `Protection.protected` 检查通过，目录枚举恰为 16 项。管理员控制台在核对末态仍存活，所用进程和令牌句柄均记录关闭返回。[独立回读](R56_DIRECT_V9_INDEPENDENT_READBACK_V1/actual.json)

四个独立普通夹具随后使用已发布的 Python 和 V9 副本，分别绑定 ROOT、H、L/W 组件并在参数解析处截停；四个进程退出 0、stderr 为空、未加载 ctypes。实际加载器入口的 `_QUALIFIED_LOADER_READY` 仍为 `False`，四个夹具均确认默认拒绝。它们未调用正式准入或工作。[受保护副本绑定回证](R56_DIRECT_V9_PROTECTED_BINDING_V1/actual.json)

发布者在最终记录前登记 795 次工作调用、20 次收尾调用、1061243 请求读取字节和 306410 请求写入字节；另有启动前 11 次、206529 请求字节、最终记录及外层费用。独立回读登记 283 次 I/O／Win32 交叉计数、411865 请求读取字节，目录枚举、解释器和外层费用另计。这些是准备与核验费用，正式 2 MiB／32 MiB 合同未改变。

发布及局部回读未证明解释器初始化前的连续来源保管、预先存在的可写映射排除、正式发行者、四角色映像同物、完整 R1–R8 和失败尾部。V9 的正式开关继续关闭；正式 Native 启动 0 次、剩余 1 次，R56 14／20 和原 28／54 尚未完成正式验收。先前 88 项封存 UNKNOWN 保留，G2 继续 active。
