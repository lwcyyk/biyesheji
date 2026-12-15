# R56 项目输入受保护副本准备

ROOT 的实际来源门要求受保护对象及单链接。首次项目源检查中，Driver 原字节摘要匹配，但普通令牌拥有写入类权限，来源保护门拒绝；Runner 的对象形态检查停止，原记录保持 UNKNOWN。只读链接列表及后续独立三源柄查询显示：Driver 为 1 个链接，Runner 和监督器各为 **2 个链接**，第二名称位于现有审计树。三个原文的完整 SHA 与 R56 固定值一致。

计划使用新目录 `D:\G2-CC02-FormalHostCode-V1\G2_R56_PROJECT_INPUTS_V1`，按原字节新建 Driver、Runner、监督器三份副本。来源读取显式允许已知的多个硬链接；三个原始文件柄在复制前同时取得、完整散列并持有，复制期间重新散列，目标逐件回读、核单链接、身份、DACL 和摘要。原文件及其审计树链接不改动。若来源、目标或关闭状态不明，保留现场，不自动重试。

计划含 **3 个文件、3 个新目录、260,401 字节**。已完成三源柄同窗散列与复位对照；发布程序除目标、规模和源链接检查参数外沿用已成功的 V258 准备程序。具名正常路径加外层预留为 **531 / 8,000 次调用、1,561,674 / 33,030,144 个请求读取字节**；正文、最大日志／最终记录及外层写预留合计 **815,409 / 16,777,216 字节**。这些是准备阶段条件账，隐式 I/O、全部异常和内存峰值仍单列；正式 2 MiB／32 MiB 合同不变。

新副本发布不会启动正式 ROOT、H/L/W 或 Native。后续必须按新路径重新绑定候选源码并验证原始字节、实际控制流与独立来源保管；这不自动完成原 28／54 回归。正式 Native 上次登记启动 0 次、剩余 1 次。

- [初次项目源停止记录](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_PROJECT_SOURCE_AUTHORITY_COMPONENT_V1/actual.json)
- [三源柄、链接数和摘要回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_PROJECT_INPUT_PUBLICATION_V1/source_preflight.actual.json)
- [发布计划](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_PROJECT_INPUT_PUBLICATION_V1/plan.json) · [发布程序](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_PROJECT_INPUT_PUBLICATION_V1/publish.py)
