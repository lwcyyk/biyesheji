# V190：同次组合报告与原始同物状态

基于 V189 的同次隔离组件，在关闭前调用 Root 报告渲染器，并通过夹具 stdout 保存报告原字节。两次报告均为 `INCOMPLETE`，各有 81 个 API 汇总行和 41 个句柄槽；持有方随后以原子进程句柄确认终态及双路 EOF。

| 原编码对照 | 原报告字节 | 观察 |
| --- | ---: | --- |
| 同物 | 14,390 | 同物比较返回零，进入既有“非成功形状”行 |
| 异物 | 14,380 | 非零 NTSTATUS 未进入既有返回行；此对照的总体错误字段为 `0xC00000D4` |

既有筛选以零返回或非零 `GetLastError` 等形状选行，对 NTSTATUS 的解释并不完整。总体错误字段只记录首个错误，不能代替每一次比较的原始状态。

隔离诊断后继保留既有字段，并新增 `native_backing_returns`，列出来源和父来源比较的操作编号、阶段、原始返回值、错误字段、时间和低 32 位状态。成功及异物对照分别记录状态 `0` 和 `0xC00000D4`，两次均关闭 41 个登记槽。新报告分别为 14,511 和 14,529 字节；在各自原字节中，新增字段分别占 121 和 149 字节。只有 `stage=2` 且调用完成时才能解释状态；缺失或未完成保持 UNKNOWN。

报告内的写入、读回及关闭后缀是渲染器的条件计费声明。本次夹具通过 stdout 输出，没有实际发布 Root 报告或执行该报告的生产者读回。两个报告及新增字段的样本长度不能替代所有可达调用数、41 槽以上失败路径、其他证据生产者和 2 MiB 联合上界；新增逐次状态行与后继映像变化均需纳入正式预算。受保护 ACL、真实发行者和完整 R1–R8 仍待证。正式 Native 启动 0 次，剩余 1 次。

- [原同物报告原字节](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ROOT_COMBINED_REPORT_COMPONENT_V1/root_report.raw)，SHA-256 `b006b78db2079bff273cb43b8b819a58694f8dc5d74b3bf716b5aeb947153568`。
- [原异物报告原字节](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ROOT_COMBINED_REPORT_MISMATCH_COMPONENT_V1/root_report.raw)，SHA-256 `265021a53fe45b2c2012c508bf09445b3f1dabf84eeeb3efa46283369b958fee`。
- [补充状态的同物对照](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ROOT_BACKING_STATUS_REPORT_COMPONENT_V1/terminal.json)，SHA-256 `f39466c2813b749efdb83a614021e866fdbb1970f76cff714e4da86e7060db76`。
- [补充状态的异物对照](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ROOT_BACKING_STATUS_REPORT_MISMATCH_COMPONENT_V1/terminal.json)，SHA-256 `5a5f1d2fa25de528c86e08715c81db1e5cf98c5abd33cb144cb36d2f5a9c1e42`。
