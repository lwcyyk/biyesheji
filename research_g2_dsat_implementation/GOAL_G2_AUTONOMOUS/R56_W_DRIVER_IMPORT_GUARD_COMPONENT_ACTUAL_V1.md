# R56 W 冻结 Driver 的导入对照

[W 导入样本](R56_DIRECT_W_IMPORT_COMPONENT_V1/actual.json)确认：进入冻结 Driver `main` 的导入语句会加载 ctypes，所见映像路径由 17 增至 28，新增 11 个路径的文件元数据长度为 `11201824` 字节。在“每个具名映像各完整读取一次及一次 EOF、计入已观察探针请求”的条件下，[四角色小计](R56_DIRECT_W_IMPORT_COMPONENT_V1/price_actual.json)为 `33622141` 字节，比 32 MiB 多 `67709` 字节；正式超额保持 UNKNOWN。

R56 的 W 本地替身会替换冻结 Driver 的 `FaultSchedule` 和目标加载函数。[AST 核对](R56_DRIVER_IMPORT_GUARD_COMPONENT_V1/ast_actual.json)显示，冻结 Driver 的 12 处 `ctypes` 名称引用都在被替换的 `FaultSchedule.measure_rss`，`main` 内有一次普通导入。隔离候选只在该 Driver 模块内将此导入接到拒绝实际 ctypes 属性使用的对象；意外访问会拒绝，Driver 原字节和 SHA 保持。该限制仅适用于 R56 已替换这两个边界的本地路径，原 28/54 正式执行仍须独立处理。

[两组各 20 个本地变体](R56_DRIVER_IMPORT_GUARD_COMPONENT_V1/contrast_actual.json)均通过既有独立判定，所列状态、异常、协议和结果行字段一致；基线加载 ctypes，受限导入组未加载。两组的 76 个输出文件中有 32 个原字节不同，[逐文件摘要](R56_DRIVER_IMPORT_GUARD_COMPONENT_V1/contrast_audit_actual.json)保留；其中源码锁包含不同候选摘要，样本回溯也包含不同测试模块名和路径。该对照不证明全部原始证据字节相同。受限组相对基线观察到追踪计数少 106、写入计费少 26 字节、显式读取少 25 字节；这些为本次样本差额，不能直接当作正式资源上界。

两组共 152 份合成输出已完成[同柄长度与 SHA-256 回读清单](R56_DRIVER_IMPORT_GUARD_COMPONENT_V1/artifact_manifest_actual.json)，总正文 `110865` 字节；工作区文件的长期保护仍待另证。

[受限导入样本](R56_DIRECT_W_IMPORT_COMPONENT_V2/actual.json)观察到 17 个映像路径，未加载 ctypes；加入相同条件模型后的[小计](R56_DIRECT_W_IMPORT_COMPONENT_V2/price_actual.json)为 `22399172` 字节，距 32 MiB 余 `11155260` 字节。物理同物、可信加载、完整 W 工作、其他来源和失败收尾尚未纳入，正式适配保持 UNKNOWN。

| 文件 | 字节 | SHA-256 |
| --- | ---: | --- |
| [模块内导入限制候选](R56_DRIVER_IMPORT_GUARD_COMPONENT_V1/driver_import_guard.py) | 1214 | `7d97248e161ecb7eb7f3085571553855fee6d02961b33a44b3c1501fce1461bb` |
| [两组本地判定回证](R56_DRIVER_IMPORT_GUARD_COMPONENT_V1/contrast_actual.json) | 66905 | `95df575e00af6530723a7889af65b84d2a639662416924783cdf90fceb8d2ca2` |
| [逐文件差异回证](R56_DRIVER_IMPORT_GUARD_COMPONENT_V1/contrast_audit_actual.json) | 12865 | `065855b6f065d95a1263050381cb54e4630d441c0ff9f4eab146acfc6764ac7f` |
| [受限 W 映像样本](R56_DIRECT_W_IMPORT_COMPONENT_V2/actual.json) | 11144 | `7e9668362fcfab71be3d87502a39af6184bba7f449145a03e04bba0dbc9abcb7` |

隔离重绑定 V2 的三份源码及 H 对 L/W 的摘要已通过[静态核对](R56_DIRECT_REBIND_COMPONENT_V2/ast_actual.json)，尚未受保护发布。上述两组是本地替身对照，原 28/54 保持 NOT_RUN，正式 14/20 验收也未完成。该工作采用标准模块级导入控制，没有提出新的研究机制。正式 Native 启动 0 次、剩余 1 次；先前 88 项封存失败仍为 UNKNOWN，G2 目标继续 active。

早期另生成的[直接 Driver 草案](R56_DIRECT_DRIVER_COMPONENT_V1/direct_driver.py)尚未运行或接入；本轮对照使用冻结 Driver 原字节。
