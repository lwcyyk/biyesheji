# Root20 与 S23 的自然加载来源检查

Root20 与 S23 各增加一个只读检查入口，使用原角色的编译和链接范围。保管方在启动前核验 9 件系统 DLL 和两份待启动 EXE。每个正文散列一次，原柄保持到三次检查均有独立终态。检查进程仅得到元数据柄和只读映射节，通过两次模块枚举核对本次观察范围。每个映像均与原柄创建的映射节比较，检查入口正文读取额度为零。

| 检查 | 自然加载映像 | 原进程终态 |
|---|---:|---:|
| Root20 | 自身 EXE 和 8 个系统 DLL 全部同物 | 0x470002FF |
| S23 | 自身 EXE 和 9 个系统 DLL 全部同物，含 bcrypt.dll | 0x470003FF |
| Root20 错误映射对照 | 只交换 ntdll 与 kernel32 的映射节，原元数据仍匹配 | 3，后备对象不符 |

两个成功退出码按检查入口的约定携带已核验模块位图。错误对照只有遇到明确的 STATUS_NOT_SAME_DEVICE 并完成已知句柄关闭才退出 3。三次输出均绑定同一原始进程句柄的 PID、出生和退出 FILETIME。保管方最终退出 0，已知末态句柄 0。PE 导入表复核确认两个后继各自与前代的直接 DLL 集合一致。

保管方实测正文请求 **12,519,739 字节、113 次**，包括 9 个 DLL 的 12,009,273 字节和两份 EXE 的 510,466 字节，各件含一次 EOF 请求。保管方工作调用 270 次、尾部 55 次，峰值持有句柄 35。此账还包含专用于对照的第三次组件启动。保管方与检查进程的系统隐式加载以及失败清理仍按各自范围验收。

按 V8 的明确正文读账，可构造以下条件转移。S 的现有 9 个 DLL 和 S22 EXE 完整读移至较早保管方，Root19 自身完整读也由该方承接。同时改计两份新 EXE 的长度。对于这 11 个单项，一次性从 12,505,403 字节变为 12,519,739 字节，净增 **14,336 字节**。在其余分项原值且旧正文读全部停止的假设下，V8 条件小计变为 **33,406,920 字节**，相对 32 MiB 剩 **147,512 字节**。这个余额仍要覆盖尚未证明的入口、引导及其他费用。

Root20 和 S23 的本轮实测限于新检查入口的加载快照。正式工作路径目前仍使用旧来源守卫。最早保管者自身的独立来源、正式执行全期加载覆盖和停止域外字节锁证明仍待验收，候选费用转移尚未应用。正式 Native 启动 0 次，剩余 1 次。

- [Root20 检查接点](D:/毕业设计/auth-lifecycle/native/g2_native_outer_entry_v20.c:230)
- [S23 检查接点](D:/毕业设计/auth-lifecycle/native/g2_native_supervisor_v23.c:653)
- [模块集合与后备对象检查](D:/毕业设计/auth-lifecycle/native/g2_native_role_source_inspect_v1.h:55)
- [实际结果原文](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_NATIVE_ROLE_SOURCE_INSPECT_BUILD_V1/stdout.raw)
- [编译清单和产物摘要](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_NATIVE_ROLE_SOURCE_INSPECT_BUILD_V1/build.json)
- [新旧 PE 导入比较](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_NATIVE_ROLE_SOURCE_INSPECT_BUILD_V1/imports.json)
