# R56 直接 SDK、ROOT 接线与启动内存修正

隔离 ROOT V3 接入直接 SDK 的进程查询、文件保护、句柄复制和本地关闭检查；远程复制仍标记为 `ROOT_CONFIRMATION_PENDING`，由 ROOT 接收端继续核验。原冻结 SDK 字节仍作为来源读取和散列，但该候选不执行原 SDK 模块。新增代码使用标准 Windows 接口和既有返回槽，未提出新的研究机制。

[普通账户构造对照](R56_DIRECT_ROOT_COMPONENT_V3/ordinary_constructor_actual.json)在真实令牌校验处拒绝，相关句柄与本地账归零，测试进程未加载 ctypes。[受保护目录与合成转交对照](R56_DIRECT_ROOT_COMPONENT_V3/protected_transfer_actual.json)使用实际受保护目录，确认管理员组所有者、普通识别令牌访问掩码 `1179817`，并在合成接收端核对同一 File ID、关闭原始副本及双路 EOF；本地释放后远程状态仍等待 ROOT 确认。该对照绕过正式提升构造器和可信回证入口。

[合成文件对照](R56_DIRECT_ROOT_COMPONENT_V3/root_file_actual.json)通过 64 字节写入、落盘、指针归零、回读及 EOF；[管道对照](R56_DIRECT_SDK_COMPONENT_V9/pipe_actual.json)通过继承标志和 EOF，两个原生返回后异常均保持 UNKNOWN 并阻止本地清理误判。

V3 存在已证实的混合内存不兼容：真实 ctypes 无法直接对候选结构执行 `byref`，候选内存包装也没有 `ctypes.Structure`。[反例](R56_DIRECT_ROOT_COMPONENT_V3/memory_mismatch_actual.json)发生在原生派发前。ROOT V4/V5 改用直接内存包装、直接摘要查询及 32 字节三 PID 结构；[V5 合成对照](R56_DIRECT_ROOT_COMPONENT_V5/actual.json)在未加载 ctypes 的进程中完成只读摘要、空 Job 查询和关闭。该 Job 不含子进程，且使用模拟额度。

V4 的局部测试账漏计了启动前一次对象查询的原生调用；V5 将该笔在预算初始化后补入。对实际候选分支的[隔离核对](R56_DIRECT_ROOT_COMPONENT_V5/ast_actual_v2.json)显示：已确认启动槽计 1 次，槽状态不明时拒绝，无该启动路径时计 0。首次静态核对因期望摘要多写一位而停止，原脚本保留，修正后的独立核对通过。

最终账户增加 `direct_local_resolution` 字段：无远程项增加 80 字节，一位数远程项增加 101 字节。[字节增量](R56_DIRECT_ROOT_COMPONENT_V3/final_report_delta_actual.json)与[合成报告对照](R56_DIRECT_ROOT_COMPONENT_V3/final_account_actual.json)已记录；合法最坏情况的原报告上界及整体 4096 字节适配仍为 UNKNOWN。

| 文件 | 字节 | SHA-256 |
| --- | ---: | --- |
| [直接 SDK V9](R56_DIRECT_SDK_COMPONENT_V9/direct_sdk.py) | 18695 | `89c95210adbf9e613bfd37622f1f9325e17b3e46d2fdc01ba81bec5c4a75f6bb` |
| [ROOT 候选 V5](R56_DIRECT_ROOT_COMPONENT_V5/root_provider_direct_candidate.py) | 54745 | `537e2b7e3ea67e0b91655c34b858df9fda055c5b583eb5a96848f7be2b95502f` |
| [ROOT V5 组件回证](R56_DIRECT_ROOT_COMPONENT_V5/actual.json) | 2436 | `ef8301a8c1c940724dc167f6871148bd0adadbedb3aadcaa94ccd87de7d9517c` |
| [真实目录转交回证](R56_DIRECT_ROOT_COMPONENT_V3/protected_transfer_actual.json) | 1733 | `9101721e69960790713e8023c062daffe7f69b9fe587e270505cced792548ef5` |

候选未发布或正式执行；可信加载、源码重绑定、提升角色成功链、H/L/W 完整启动、三 PID 非空场景及 R1–R8 全链仍待验证。先前 88 项封存失败继续为 UNKNOWN，未重跑。正式 Native 启动 0 次、剩余 1 次；G2 目标继续 active。
