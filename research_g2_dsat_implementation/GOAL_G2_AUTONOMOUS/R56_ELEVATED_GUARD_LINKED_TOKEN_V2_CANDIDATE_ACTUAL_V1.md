# R56：关联令牌类型后继候选

V2 接受两类经核验的关联普通令牌：主令牌，或 SecurityIdentification 级模拟令牌；两者均需与当前用户 SID 一致、非提升且非 AppContainer。候选继续调用 `DuplicateTokenEx` 创建 Identification 令牌，并在成功前确认关联句柄关闭。新增 `token_stage`、实际类型与模拟级别字段，便于区分后续停点。

对候选原函数的 20 项替身检查通过，覆盖两种允许类型、错误 SID、提升状态、模拟级别、令牌查询和未知句柄关闭。一次普通令牌实机对照按预期在来源读取前拒绝。诊断程序为 286957 字节，SHA-256 `bbbd8d5f0866b4491798b2472be395b3e92f23fe09fc370a289fac6c0919caa2`；真实提升令牌路径尚未执行。[审计](R56_ELEVATED_GUARD_LINKED_TOKEN_V2_CANDIDATE_AUDIT_V1.json)

V1 的非正式提升尝试保持 `UNKNOWN_OR_FAIL`，没有重跑；V2 是不同源码、独立目录和新尝试。正式发行者、当前来源及完整 R1–R8 仍待验证，正式 Native 启动 0 次、剩余 1 次。
