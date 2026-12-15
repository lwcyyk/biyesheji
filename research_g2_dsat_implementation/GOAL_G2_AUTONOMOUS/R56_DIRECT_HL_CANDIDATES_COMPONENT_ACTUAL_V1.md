# R56 H/L 直接调用隔离后继

分别从冻结 H 与 L/W 源码派生隔离候选：运行时以外部注入的直接 ABI 安装器替代 ctypes 导入，H 的上游摘要查询接入直接返回槽，H/L 清理确认增加未决原生返回槽检查，并向 ROOT 保护对象传入直接组件。两个候选的默认入口均在组件未绑定时拒绝。该接线使用既有 Windows 接口，未提出新的研究机制。

[AST 核对](R56_DIRECT_HL_CANDIDATES_V1/ast_actual.json)确认 H 的 19 个其他函数和 4 个类、L/W 的 37 个其他函数和 16 个类保持一致；具名控制流修改经归一化后与冻结版本一致。[H 差异](R56_DIRECT_HL_CANDIDATES_V1/h_direct_candidate.diff)与 [L/W 差异](R56_DIRECT_HL_CANDIDATES_V1/l_direct_candidate.diff)保留完整修改。

[合成进程对照](R56_DIRECT_HL_CANDIDATES_V1/actual.json)中，两个未绑定入口拒绝，随后以普通目录中注入的组件完成 H 的只读 64 字节摘要、H/L 七字节管道和 EOF；此阶段未加载 ctypes。H 实际 `HostBudget` 的夹具账为 6 次启动 I/O、128 字节总读取请求、9 次原生调用、14 次时钟查询；L 使用模拟预算。解释器与组件加载、父进程和正式链费用另计。

[清理门对照](R56_DIRECT_HL_CANDIDATES_V1/cleanup_gate_actual.json)显示，存在未决返回槽时 H 和 L 均不确认清理。ROOT V2 对直接内存结构的进程信息回证在[内存对照](R56_DIRECT_ROOT_COMPONENT_V2/receipt_actual.json)中与 ctypes 结构一致；失败返回仍标记为未可信解释。

| 文件 | 字节 | SHA-256 |
| --- | ---: | --- |
| [H 候选](R56_DIRECT_HL_CANDIDATES_V1/h_direct_candidate.py) | 61571 | `deb384c4a9bb87c8dd275eb334c46074cd014a01d98376a26e599ca9eb32204a` |
| [L/W 候选](R56_DIRECT_HL_CANDIDATES_V1/l_direct_candidate.py) | 77974 | `4f93f0e999a9eb6137a81a9a38f3f24435a5df4ca51baa0a89f8df78a3c58d5f` |
| [ROOT 候选 V2](R56_DIRECT_ROOT_COMPONENT_V2/root_provider_direct_candidate.py) | 57192 | `4c7fdc7634ea95c2f9b95f4ab61ab6ce6953ad2237ea0e63748e7eb445662067` |
| [合成进程回证](R56_DIRECT_HL_CANDIDATES_V1/actual.json) | 1311 | `b1b19841f4a755f4966e5659e90318dbf2a0e638f62de81efd57f84dfb775942` |

组件注入来自未保护的测试目录；缺省门并未核验组件来源。候选中的原冻结路径和源码摘要尚未重新绑定，H/L 完整运行、W 的独立接入、后续 ROOT helper 与 SDK 的 ctypes 依赖、可信加载器及 R1–R8 仍待证明。正式 Native 启动 0 次、剩余 1 次；G2 目标继续 active。
