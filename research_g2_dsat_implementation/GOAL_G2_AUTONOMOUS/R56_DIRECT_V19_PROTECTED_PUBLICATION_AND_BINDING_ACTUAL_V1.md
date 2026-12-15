# R56 V19 目录接线与受保护来源

从 V19 ROOT 源码提取实际目录检查语句，在七组新合成目录上与新 ABI、FileFacade 结合验证；名称集合与预期一致，额外文件被拒绝，同柄身份检查通过，目录句柄关闭。该对照没有运行完整 ROOT，也没有重跑六项或超长名称的历史 UNKNOWN。[接线对照](R56_V19_ROOT_DIRECTORY_WIRING_CONTROL_V1/audit_actual.json)

V19 的 16 个来源文件已一次性发布到新的受保护目录，合计 309355 字节。独立普通账户回读确认文件身份、长度、完整摘要、EOF、有效权限及目录清单；发布与回读进程正常退出，记录的句柄关闭和双流收集均完成。[发布回读](R56_DIRECT_V19_INDEPENDENT_READBACK_V1/audit_actual.json)

ROOT、H、L、W 分别从受保护目录做非正式限定装载，并在解析器前截停；四者退出 0，原进程身份和双流收集已核对，启动时均处于工具 Job。默认正式加载门拒绝，夹具直接调用 `prepare`；正式准入与 Driver `main` 均未调用。四角色加载器自报读取请求合计 688572 字节，比 V18 多 8685 字节；其余初始化、守卫和隐式费用另计。[角色回证](R56_DIRECT_V19_PROTECTED_BINDING_V1/audit_actual.json)

发行者、出生前来源持续保管、完整动态闭包和 R1–R8 预算仍待证明；V360 的乐观条件模型仍超 32 MiB。正式 Native 启动 0 次，剩余 1 次。
