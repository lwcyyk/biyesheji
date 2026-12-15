# R56：提升守卫关联令牌的实际停点

一次独立非正式提升对照在来源读取前退出 1，守卫原始状态为 `UNKNOWN_OR_FAIL`、阶段 `ORDINARY_TOKEN`、Win32 5；关联令牌关闭已确认，角色启动 0。外层把早拒绝输出当作未就绪，随后报告缺少写线程记录；两项原始状态均保留。[原始回证](R56_ELEVATED_GUARD_LIVE_DIAGNOSTIC_V1/actual.json) · [外层回证](R56_ELEVATED_GUARD_LIVE_DIAGNOSTIC_V1/launcher.actual.json)

按当前代码及 21 次安全调用计数，停点与关联令牌 `TokenType` 查询失败或返回值不为主令牌一致；该次回证没有记录类型返回值，具体原因保持 UNKNOWN。对同账户现有提升控制台的独立只读查询显示，其关联普通令牌为 **TokenImpersonation、SecurityIdentification**，而当前候选仅接受 TokenPrimary。该控制台是另一个进程，不能直接补写已退出守卫的令牌事实。[控制台查询](R56_LINKED_TOKEN_TYPE_READONLY_V1/actual.json) · [计数与边界](R56_ELEVATED_GUARD_LINKED_TOKEN_CLASSIFICATION_AUDIT_V1.json)

现有受保护 SDK 对关联令牌直接调用 `DuplicateTokenEx` 取得 Identification 令牌。后继应在保留同 SID、非提升、非 AppContainer 和实际类型核验的前提下，接受主令牌或已确认的 Identification 模拟令牌；完整错误和关闭回证仍需实测。原尝试不重跑，正式 Native 启动 0 次、剩余 1 次。
