# R56 ROOT 目录与文件桥接隔离后继

从受保护 V3 ROOT 原字节派生了[隔离候选](R56_DIRECT_ROOT_COMPONENT_V1/root_provider_direct_candidate.py)，接入目录返回槽桥接、文件创建桥接及文件待处理记录的关闭检查。发布路径与摘要文件路径各登记一次文件柄。候选缺省保持直接组件未绑定，入口会在 `runtime()` 前拒绝；该标志本身不证明传入组件的来源或权源。

[静态 AST 核对](R56_DIRECT_ROOT_COMPONENT_V1/ast_actual.json)显示，15 个其他顶层函数、2 个其他类及 `Protection` 的 10 个其他方法保持一致；构造、发布、关闭和主函数的具名接线差异经归一化后与冻结版本一致。[完整差异](R56_DIRECT_ROOT_COMPONENT_V1/candidate.diff)中保留了目录创建方法的替换。

[合成对象对照](R56_DIRECT_ROOT_COMPONENT_V1/actual.json)通过了候选的目录创建、文件发布、落盘、同物回读和关闭，局部 SDK 账为 34 次调用、4352 字节读取请求、7 字节写入、1 个目录。该对照绕过正式 `Protection` 构造和受保护 ACL 门，使用普通账户、合成 SDDL、模拟额度及现有 ctypes SDK；解释器、源码加载和外层监督费用不在此账中。

[故障对照](R56_DIRECT_ROOT_COMPONENT_V1/fault_actual.json)分别在目录及文件原生返回后注入 `MemoryError`：原调用结果保持 UNKNOWN，返回槽中的原始柄登记后经候选 `Protection.close` 关闭。副作用未明的文件失败使该关闭检查返回 `FILE_RETURN_SLOT_UNKNOWN`。

| 文件 | 字节 | SHA-256 |
| --- | ---: | --- |
| [ROOT 候选](R56_DIRECT_ROOT_COMPONENT_V1/root_provider_direct_candidate.py) | 56948 | `fee7cfe3ce644b8825d0283fb760159202204d2feaef7c0049148936b4e8fc65` |
| [文件桥接 V2](R56_FILE_RECOVERY_COMPONENT_V2/file_bridge_v2.py) | 5318 | `6e84a71c177292e06ed4cbc9a2610158af597ae0cadc930c56396fa64d723454` |
| [合成对照回证](R56_DIRECT_ROOT_COMPONENT_V1/actual.json) | 6554 | `15810f5c2efbd24df969291a90397be46bf6b09a33494274ebc13f083cd20306` |
| [故障对照回证](R56_DIRECT_ROOT_COMPONENT_V1/fault_actual.json) | 1920 | `34c4516359bc29eb9da3b7d2d03c8a3be9f059a62558808d253fd39c99d3f3f5` |

候选仍导入 ctypes；H、L/W 和 SDK 的直接 ABI 接线、可信加载器、组件来源持续保管、提升角色与 R1–R8 全链预算均待证。候选尚未发布或正式运行。工作采用既有 Windows 接口，未提出新的研究机制。正式 Native 启动 0 次、剩余 1 次；G2 目标继续 active。
