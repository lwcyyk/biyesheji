# R56 ROOT 预算前置的 main 前缀对照

对 V245 和 V246 的实际 `main` AST 前缀、实际 `RootBudget` 及临时普通文件进行对照。夹具替换 `Protection`、运行时身份与部分来源常量；前缀在构造器返回及原差额导入之后人为停止。它验证实际嵌套 `initial_read` 闭包何时取得预算，未执行完整 ROOT 或真实 SDK。

十项对照覆盖直接摘要与出生后摘要两个参数分支，各检查调用额度用尽、读取额度差一字节和充足情况。V245 的两种额度不足路径均先读取 64 字节合成 SDK，随后在差额导入时报 `ROOT_BUDGET`；V246 在调用额度不足时于打开前拒绝，在读取额度不足时于正文读取前拒绝，并关闭夹具文件。充足路径的计数和预算在构造后差额导入完成时相等，未对 SDK 读取重复收费。

出生后摘要的本次夹具以合成函数代入固定的 **7 次计数、121 个请求字节**，它没有执行继承句柄交付。V246 的 `read_manifest_bootstrap` AST 与此前已测的 [真实只读继承文件组件](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_ROOT_MANIFEST_BOOTSTRAP_COMPONENT_V1/reader.terminal.json)一致；两个独立结果仍不能合并宣称正式发行者和完整交付链已通过。

测试进程退出 0，保留 stdout／stderr 原字节；普通夹具文件已删除。V246 候选源码与历史 UNKNOWN 保持原样。发行者资格、初始化前来源连续性、构造失败时外层保管和完整 R1–R8／2 MiB／32 MiB 继续待证；正式 Native 上次登记启动 0 次、剩余 1 次。

- [十项对照源码](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_BUDGET_MAIN_INTEGRATION_COMPONENT_V1/verify_main_v2.py)
- [十项对照结果](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_BUDGET_MAIN_INTEGRATION_COMPONENT_V1/verify_v2.terminal.json)
- [原始 stdout](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_BUDGET_MAIN_INTEGRATION_COMPONENT_V1/verify_v2.stdout.raw)
