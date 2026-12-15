# 现有 SDK 对象的实际访问检查

使用 V249 核对过的管理员控制台 PID `7764` 及相同创建 FILETIME，本次再次从实际进程柄核对映像、主令牌、所有者 SID 和 Job 状态，按 SDK 参数复制该进程的普通识别令牌。随后调用 V246 实际 `Protection.protected` 与已固定摘要的 SDK，对现有 SDK 文件及其父目录分别查询同柄 File ID、对象形状、所有者、受保护 DACL 和该令牌的最大有效权限。

| 现有对象 | File ID 组合值 | 所有者 | 普通令牌最大权限 |
| --- | --- | --- | ---: |
| `D:\G2-CC02-FormalHostCode-V1` | `ea66413a66410931fc8a1b00000002000000000000000000` | Administrators | `0x1200a9` |
| SDK 文件 | `ea66413a66410931638c1b00000002000000000000000000` | Administrators | `0x120089` |

两对象均通过当前 `Protection.protected` 的所有者、DACL 保护和 `0x000d0156` 写入类权限排除条件。SDK 文件长度为 **187,148 字节**。该次 SDK 计数为 **38 次 I/O／Win32 charge、15,072 个请求字节、28 次时钟 charge**；它不含探针自行查询和复制令牌的调用、SDK 原文装载、解释器与进程退出费用，不能当作正式总账。

该次仅查询现有对象并复制识别令牌，没有模拟用户、读取凭据、改 ACL、发布文件或启动正式 ROOT。SDK 跟踪的句柄和保留句柄均归零，探针持有的链接令牌、主令牌及进程柄均记录关闭返回。工具进程退出 0，实际结果和逐项 SDK charge 已保存。

范围仅覆盖本次查询时的两件现有对象及控制台令牌。SDK 原文在取得这些对象守卫前装载，因此该对照未证明源读取至加载的持续保护；ROOT 正式目录尚未创建。实际发行者、初始化前来源、其余来源／父链、构造失败的独立外层保管及完整 R1–R8／2 MiB／32 MiB 继续待证。正式 Native 上次登记启动 0 次、剩余 1 次。

- [实际身份、权限及计数](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_SDK_OBJECT_ACCESS_COMPONENT_V1/actual.json)
- [核验程序](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_SDK_OBJECT_ACCESS_COMPONENT_V1/probe.py)
- [管理员链接令牌前项回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_ADMIN_CONSOLE_LINKED_TOKEN_ACTUAL_V1.md)
