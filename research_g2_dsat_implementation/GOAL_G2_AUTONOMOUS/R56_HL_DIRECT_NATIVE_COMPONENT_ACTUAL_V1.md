# R56 H/L 直接 ABI 与合成 Job 组件

候选复用既有 R62 直接 ABI 的有界内存布局，为 H 和 L 的 25 个具名 Windows 调用接入预分配返回帧及句柄登记。调用方尚需处理保留的未决返回槽，原调用结果不因后续句柄回收而改变。该工程接线使用现有 Win64 接口，未提出新的研究机制。

首版在 H 的原生调用截止检查中漏用了原有 `tick()` 时钟计数，故首版资源账不能作为合格 H 账。首版合成现象仍保留；V2 恢复该调用后，重新完成下列独立对照：

- [H/L 管道和异常对照](R56_HL_DIRECT_NATIVE_COMPONENT_V2/actual.json)：两个角色均在未加载 ctypes 的合成进程中完成固定七字节往返及 EOF，正常句柄和返回槽归零。`CreatePipe` 返回后注入异常时，两个原始柄被登记并关闭，原结果保持 UNKNOWN、待处理调用仍保留。
- [启动属性对照](R56_HL_DIRECT_NATIVE_COMPONENT_V2/attribute_actual.json)和[布局对照](R56_HL_DIRECT_NATIVE_COMPONENT_V2/layout_actual.json)：单句柄列表及 `STARTUPINFOEX` 调用通过；H 的 61 个字段和 L 的 50 个字段的大小／偏移与本机 ctypes 类型一致。
- [合成 Job 对照](R56_HL_DIRECT_NATIVE_COMPONENT_V2/job_actual.json)：在已有外层 Job 的合成进程中，以 Job 列表和句柄列表创建一次挂起子进程，确认成员资格后恢复；子进程退出码 0，stdout、stderr 分别 EOF，所有跟踪柄与返回槽归零。子进程原始流分别保存在 `job_child.stdout.raw` 和 `job_child.stderr.raw`。
- [实际 H 预算类时钟对照](R56_HL_DIRECT_NATIVE_COMPONENT_V2/clock_actual.json)：一次工作调用计 2 次时钟查询，一次收尾调用计 1 次；时钟额度为 0 时在原生派发前拒绝。Job 夹具使用模拟准入，记录 56 次原生调用和 56 次直接截止检查；实际 `HostBudget.admit()` 的额外工作段时钟费用及其他所有角色费用须另计。

| 文件 | 字节 | SHA-256 |
| --- | ---: | --- |
| [Win64 内存布局候选](R56_HL_DIRECT_NATIVE_COMPONENT_V2/r56_direct_memory.py) | 4525 | `4a4913f2e1fe735e5c5e901c3cde3943db55300b3648bead7d7c1d317efd4a30` |
| [H/L 直接 ABI 候选 V2](R56_HL_DIRECT_NATIVE_COMPONENT_V2/r56_native_direct.py) | 8133 | `9ff20ca2d8fd0937c9e018a802082814fbea25a81a05d6461c1e1fc977970fb7` |
| [H/L 管道回证](R56_HL_DIRECT_NATIVE_COMPONENT_V2/actual.json) | 1960 | `999b98447768b8942d6948687c70ee29384ab9bd10776fa44c815a3c539f5270` |
| [合成 Job 回证](R56_HL_DIRECT_NATIVE_COMPONENT_V2/job_actual.json) | 1149 | `76f538b133f54f3e47755f2dc441f5a28917393602946f82887489ca3c89779f` |

候选通过内存中的私有模块接线，尚未改写或发布正式 H/L。完整 H/L 控制流、所有接口与失败分支、可信加载器、SDK 的 ctypes 依赖、来源连续性及 R1–R8 全链仍待验证。合成 Job 包含一次非正式子进程创建；正式 Native 启动 0 次、剩余 1 次。G2 目标继续 active。
