# R56 子进程入口与组件路径准入

对隔离重绑定 V2 的三份源码核对后，ROOT→H、H→L、L→W 的命令各自直接指定 `trusted_h.py` 或 `targeted_validator.py`。三份入口的首个实际分支在 `_DIRECT_COMPONENTS` 为空时返回 `DIRECT_COMPONENTS_UNQUALIFIED`。局部 Python 控制流调用验证了三个入口的默认拒绝；这次没有创建正式角色进程。[可复核结果](R56_DIRECT_CHILD_ENTRY_SCOPE_COMPONENT_V1/actual.json)

拟用保护目录内的 `direct_loader.py`、`driver_import_guard.py` 和 ABI 文件，在 V2 的 H/L 来源路径门上分别返回 `SOURCE_SCOPE` 和 `PUBLIC_INPUT_PATH_SCOPE`，均发生在文件系统访问之前。已有 ROOT helper 路径通过路径范围对照，随后到达模拟的文件访问边界。实际证书的最终文件集合仍未确定，这些路径案例使用拟用名称。

隔离 V3 候选对 H/L 增加 13 个精确文件名的路径范围，保留证书、正文摘要和后续保护核验；候选重绑定到尚不存在的 `G2_R56_DIRECT_SOURCE_V3`，H 中 L/W 摘要匹配新文件。32 个局部对照包含两角色各 13 个具名路径、两项未列路径和一项穿越路径；具名路径到达模拟文件访问边界，其余路径在访问前拒绝。三份默认未绑定入口继续拒绝。逆向还原语法树与 V2 一致；H 与 ROOT 候选的换行从 CRLF 规范为 LF，V2 原字节保持。[构建结果](R56_DIRECT_COMPONENT_SCOPE_V3/build_actual.json) · [审计结果](R56_DIRECT_COMPONENT_SCOPE_V3/audit_actual.json)

首次审计把 ROOT 摘要转录为错误的 62 位字符串，在读取第一份来源后的哈希断言处停止，未进入角色控制流或产生回证；保留了该审计稿。独立 V2 审计使用现有文件实际 SHA-256 `82c9d064306f85fcf6af8761ca764e54b154f4cb607e06e51192a275c4f6cdd8`，完成上述检查。

路径范围通过只代表可以进入后续文件检查。组件实际发布、可信来源、初始化前持有和加载、组件与证书的精确绑定、权限及全链资源账仍待证明。V3 当前的子进程命令仍直接指向角色源码，跨进程加载器及其启动命令尚未接入，故正式运行门保持关闭。该改动采用固定路径白名单，未提出新的研究机制。先前 88 项封存失败保持 UNKNOWN，未重跑；正式 Native 启动 0 次、剩余 1 次，G2 继续 active。
