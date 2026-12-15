# 独立 Native 入口的受保护准入接点

新增纯原生入口，直接 PE 导入为 advapi32、kernel32 与 ntdll，产物 202,752 字节。本轮实现准入预检。入口先核自身预期保护路径、提升主令牌以及位于任何 Job 之外的实际状态，再公布该原进程的 PID 与出生 FILETIME。它从管道取得一份有界的 UTF-8 路径／摘要帧，读取并核对带保护权源的计划。该计划必须绑定同一原进程，满足一次启动、零自动重跑、实际 Grant 及原五项完整证据门。计划合格后，入口核保护目录、Manifest、固定 Root 原件及三份最终文件的身份和正文摘要。

入口核查 Manifest 中的 Root 与计划一致，也用自身保护源柄的只读映射比较实际加载 EXE 的后备对象。Root24 正式分支改为校验 Native 入口的活体原柄、实际映像路径、Manifest 所列保护文件身份和完整摘要。此前两个只读历史诊断分支继续使用既定 PowerShell 权源。S28 相应绑定 Root24 的物理原件。三个新产物均严格编译。

| 实际检查 | 结果 |
|---|---:|
| 合格的无 I/O 清单结构样本 | 1 |
| 启动次数、准入门、PID、出生、Root 摘要、最终路径和 File ID 错误清单 | 7／7 拒绝 |
| 合法 UTF-8 帧／非法或截断帧 | 1 接受／3 拒绝 |
| 从构建目录直接要求读取受保护计划 | 入口拒绝，已知句柄 0 |

测试结构中的批准字段只属于进程内构造样本。真实计划及最终文件尚未冻结，现有正式目录仍未创建。管道等待在正式版本中仍须结合真实受信分发者明确时间与费用。当前实现只完成原生受保护准入预检，尚未接入 Root 的挂起创建和外层保管的正式调用。

费用方面，A 产物若需要一次独立完整读回，请求为 202,753 字节。Root24 和 S28 相对 V8 原角色产物共增加 46,080 字节，两份确认对象的读取增量上界仍为 1,148 字节。把此前 262,144 字节入口与收集器预留暂替换为 A 的这一次正文读取，条件余量为 174,011 字节，尚须覆盖真实计划、证据和入口费用。当前预检与 Root 源码各有一次完整 Root 正文核验。两笔全保留会再加 249,345 字节，于该条件下超 75,334 字节。Root 来源须移交给同一作用窗内的真实保管柄与映像核验，而原保护、逐字节校验和完整回证义务继续有效。

正式 Native 启动 0 次，剩余 1 次。实际加载闭包、所需全部源保管、联合资源和失败路径仍为待证。

- [Native 入口源码](D:/毕业设计/auth-lifecycle/native/g2_native_entry_authority_v1.c)
- [Root24 权源接线](D:/毕业设计/auth-lifecycle/native/g2_native_outer_entry_v24.c)
- [准入和帧实测](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_NATIVE_ENTRY_AUTHORITY_BUILD_V1/admission-checks.json)
- [PE 导入表](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_NATIVE_ENTRY_AUTHORITY_BUILD_V1/imports.json)
