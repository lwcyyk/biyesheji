# 历史受保护 Root／S 回证的身份兼容对照

使用 V205 的隔离候选检查器，只读取得历史来源组件 V15 的 Root 与 S 两份原报告。两个文件均通过既有受保护 DACL、属主、普通只读有效权限、完整 SHA-256、EOF 和原柄末态检查；两柄在跨报告比较期间保持打开。

Root 报告记录的 S PID 为 **44216**、创建 FILETIME 为 **134404153966086317**。S 报告 `before_own_report.self` 中的两项与其一致。Root 的 PID、创建和退出时间来自 V15 原权源回证，其原进程终态及退出 0 已由 V15 保存。

历史 S 组件的子 PID 为 0，属于没有启动 P 的来源检查。新一致性函数对这份报告拒绝晋升；旧 Root 报告也缺新 trace 合同字段，继续被新合同检查拒绝。这里的通过仅指真实保护文件读取及 S 身份字段兼容，不代表完整 Root→S→P、真实发行者或受保护声明合入已经通过。

两份原文分别为 12,508 和 62,129 字节，正文与各自 EOF 合计请求 **74,639 字节**；元数据返回缓冲请求 12,608 字节，组件记录工作 32 次、收尾 4 次，已知句柄终态 0。组件进程 PID 54684 的原柄确认出生和退出，退出码 0，stdout/stderr 分别 EOF。该组件费用与正式预算分开登记。

下一步仍需同一构建的真实发行权源、含新字段的受保护 Root/S 报告和各自读回声明，以及完整联合预算。正式 Native 启动 0 次、剩余 1 次；G2 保持 active。

- [组件回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_KEEPER_LINEAGE_PROTECTED_HISTORY_COMPONENT_V1/terminal.json)。
- [组件源码](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_KEEPER_LINEAGE_PROTECTED_HISTORY_COMPONENT_V1/probe.c)，SHA-256 `4c5150d9e9834d0ce5725b6283b72da94ff7170b5a46d94965e8ec71279f9198`。
- [V15 实际验收及来源](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ORIGIN_ACTUAL_ACCEPTANCE_V15.json)。
