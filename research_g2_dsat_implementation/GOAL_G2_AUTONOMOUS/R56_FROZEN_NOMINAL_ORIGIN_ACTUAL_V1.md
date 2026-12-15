# R56 冻结模块名义路径与独立运行包

现有 W 本地对照在执行 Driver 后观察到 `importlib.machinery` 的 `spec.origin` 为 `frozen`，其名义 `__file__` 指向 V1 运行包中的 `Lib\importlib\machinery.py`；该文件在本轮核查时不存在。V15 的现有来源合同仍要求绝对 `__file__` 进入可读取的运行时清单，且每次变体后重新检查来源。若保持当前树与观察到的模块状态，这一缺项会阻断完整成功路径。[缺口及 14 个名义路径](R56_FROZEN_NOMINAL_PATH_GAP_V1.json)

为保留既有路径合同，已从原 88 文件运行包逐项核验原字节，另加入固定来源的 **880 字节** `machinery.py`，创建独立的 89 文件运行包 `D:\G2-CC02-FormalHostCode-V1\G2_R56_PY312_V2`。新包和 10 个目录均已发布并独立回读；原 V1 的 88 个文件及摘要再次核对保持一致。[新包回读审计](R56_RUNTIME_FROZEN_ORIGIN_READBACK_V1/audit_actual.json)

V16 的受保护源码已绑定新运行包，四角色非正式装载均通过，正式门保持关闭。W 的限定对照确认该模块仍由 `FrozenImporter` 提供，`_imp.is_frozen` 为 true，名义文件存在、长度及摘要匹配；用实际加载模块路径构造的本地清单通过现有成员检查。[V16 回证](R56_DIRECT_V16_PROTECTED_BINDING_V1/audit_actual.json)

名义 `.py` 文件用于满足现有路径和原文字节合同；冻结代码的实际提供者仍是解释器映像。V2 的文件回读与模块元数据不能替代出生前同窗映像绑定，也不能替代正式、经核的运行时证书。两份审计程序在写完结果后的最终打印发生 `TypeError`，结果文件随后分别独立读取核对；该过程和原错误均已记录。[暂存对照补核](R56_FROZEN_ORIGIN_REBIND_V16/audit_post_write_verification.json) · [受保护对照补核](R56_DIRECT_V16_PROTECTED_BINDING_V1/audit_post_write_verification.json)

V13 W 的样本有 **14 个不同的冻结模块名义绝对路径**未列入原 94 来源保管清单；13 个现有文件共 344036 字节，新增文件 880 字节。若沿用该清单并补齐这 14 条，至少需要 108 个文件槽；原生夹具当前文件数组为 100 且固定接受 94 项，必须另行扩展并重新核对句柄和 R1–R8。新运行包的物理身份也需全部重绑定。

正式发行者、动态来源闭包、完整读取与失败收尾仍为 UNKNOWN；历史 T01、V319 和 88 项 UNKNOWN 未重跑。正式 Native 启动 0 次、剩余 1 次，G2 继续 active。