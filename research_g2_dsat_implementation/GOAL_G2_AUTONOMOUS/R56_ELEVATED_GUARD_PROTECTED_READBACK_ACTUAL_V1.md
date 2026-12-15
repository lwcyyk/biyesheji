# R56：提升守卫候选的受保护副本

已通过一次 Windows 标准提升流程发布诊断守卫：目标目录与单个文件均为新建，文件 **286854 字节**，SHA-256 `d77f61fbcee21bb7f74441c8b6b4a5a99c91330485e249e0d48a0680b1022248`。发布方确认同物回读与清理；独立普通进程复核了文件与目录身份、全文摘要、EOF、受保护 DACL 和普通令牌有效权限。[发布回证](R56_ELEVATED_GUARD_PROTECTED_PUBLICATION_V1/publication.actual.json) · [独立回读](R56_ELEVATED_GUARD_INDEPENDENT_READBACK_V1/actual.json)

候选使用提升主令牌并检查关联普通令牌，17 项替身分支通过；单次普通令牌实机对照按预期在来源读取前拒绝。实际提升守卫和关联令牌路径尚未运行，尚不能认定其为正式发行者。发布进程处于 Job 中；这一事实不建立正式宿主资格。[逐项审计](R56_ELEVATED_GUARD_PROTECTED_READBACK_AUDIT_V1.json)

发布计数器在最终记录前登记 150 次工作调用、885173 字节读请求，预算建立前另列 201125 字节请求；独立回读记录 46 次调用、301975 字节请求。此账仅覆盖指定准备与回读口径，外层启动、隐式 I/O 和正式 R1–R8 另计。正式 Native 启动 0 次、剩余 1 次，历史 UNKNOWN 保留。
