# 现存管理员控制台的链接令牌核验

只读查询及受限令牌复制针对现存 PowerShell PID `7764`、创建 FILETIME `134401724923287145`。同一进程柄确认查询前后均存活，映像为系统 Windows PowerShell，进程不在 Job 内。主令牌为类型 1、提升值 1、非 AppContainer，用户 SID 与 SDK 的固定所有者 SID 匹配。

实际 `TokenLinkedToken` 返回的链接令牌为 **类型 2、提升值 0**。按照 SDK `linked_ordinary_token` 使用的参数，`DuplicateTokenEx` 请求 `TOKEN_QUERY`、识别级别 1、类型 2；实际返回的令牌为类型 2、识别级别 1、提升值 0、非 AppContainer，且与主令牌的用户 SID 相同。复制令牌、链接令牌、主令牌和进程句柄均记录关闭返回；用于比较的 SID 内存记录释放返回。本次没有模拟该用户、读取凭据、启动目标进程或创建 Job。

最初只读记录将链接令牌类型 1 作为通过条件，故得到 `FAIL_CONDITION`。该条件比当前 SDK 的实际用法更窄：SDK 将取得的链接令牌复制为类型 2 的识别令牌，并将其用于访问检查。原记录和结果保持原字节；后续复制对照按实际源码参数取得上述通过结果。该更正只涉及链接令牌类型判断。

此回证属于已有管理员控制台及当前系统状态。它证明该次指定令牌复制及句柄关闭，尚不证明 `Protection` 在实际 ROOT 中完整构造成功，也不证明受保护目录访问检查、独立发行者来源、初始化前保管或完整资源账。实际正式进程仍须绑定自己的令牌和原进程对象。正式 Native 上次登记启动 0 次、剩余 1 次。

- [实际复制和身份回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_ADMIN_CONSOLE_LINKED_TOKEN_DUPLICATE_V1/actual.json)
- [核验程序](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_ADMIN_CONSOLE_LINKED_TOKEN_DUPLICATE_V1/probe.py)
- [初次类型假设的原始记录](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_ADMIN_CONSOLE_LINKED_TOKEN_READONLY_V1.json)
- [SDK 链接令牌实现](D:/G2-CC02-FormalHostCode-V1/cc02_windows_host_1a8397bec67994ad.py:896)
