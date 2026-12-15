# R56 保管入口的受保护依赖候选

基于 V311 已完成的普通保管夹具，形成一个默认关闭的[候选源码](R56_ISSUER_PROTECTED_DEPENDENCIES_V1/parent_protected_dependencies_candidate.py.txt)，供后续独立资格和接线使用。候选 **16000 字节**，SHA-256 `06d50283dfdb2d4ddc9d1bac0f7aa3c7daf45e4559726dd1fc8d21924b992e90`，未运行、未发布。V311 原始夹具及回证保持原字节。

候选将 `r56_descriptor.py`、`file_facade.py`、`process_facade.py` 和 `direct_sdk.py` 的读取路径指向现有 V9 受保护目录。四组受保护文件与 V311 夹具所用来源的全文摘要均相同。原 ROOT 辅助文件与 V9 已发布 ROOT 文件整体摘要不同；夹具调用的 `Bridge` 类及其 `need` 函数，两者的 AST 与 V12 候选一致。该局部 AST 对照支持后续接线审核，完整模块环境仍需验证。[摘要和路径记录](R56_ISSUER_PROTECTED_DEPENDENCIES_V1/build_actual.json)

为保留历史结果，候选读取原来源计划及夹具脚本，若将来获得资格则向新研究目录写入其独立结果。源码第二条语句显式关闭入口；语法解析、变更逆向还原和四组正文相等检查通过。本轮没有执行候选或重跑历史工作负载。

这一步缩小了候选对普通研究目录中四个 Python 模块的直接依赖。来源计划、夹具脚本和候选自身仍位于普通研究目录；Python 初始化前依赖、已存在的可写映射、正式发行者与独立进程身份、失败回证及同次 R1–R8 联合账仍为 UNKNOWN。仅凭文件摘要、AST 一致或历史 ACL 回证不能登记正式来源连续性。

正式 Native 启动 0 次、剩余 1 次；先前 W 工作负载和 88 项 UNKNOWN 保持，未重跑。G2 继续 active。