# V201：历史受保护 Root 回证的只读拒绝对照

在当前普通账户下，使用 V199 的 Keeper 解析候选只读打开历史 V15 Root 回证。该原件为 12,508 字节，File ID `ea66413a66410931e7b51b00000002000000000000000000`，SHA-256 `0ead7693cf537facb6811a597b97eac9a2d18eea94ae454d79edb42b02c81256`，与历史记录相符。受保护 DACL 和管理员组属主检查通过；普通令牌的实测访问掩码为 `0x00120089`。

同一持有柄完成正文与 EOF 读取、摘要及终态身份复核，来源请求 **12,509 字节**；组件元数据请求 6,304 字节、工作 17 次、收尾 3 次，已知句柄末态 0。新合同要求的三个顶层字段在这份历史报告中均缺失，因此候选拒绝将其提升为新合同下的成功 Root 回证。外层以原进程句柄确认组件退出 0，stdout/stderr 均到 EOF。

历史回证形成于新字段之前，其既有历史结论继续按原合同解释；本对照没有修改原件。此项覆盖真实受保护旧原件的只读拒绝，尚未覆盖含新字段的受保护 Root／S 报告、声明文件和完整 `g2_keeper_join_claimed_receipts` 正向合入。正式 Native 启动 0 次、剩余 1 次。

- [历史 Root 原件](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ORIGIN_COMPONENT_V15_ROOT/ROOT_RECEIPT.json)。
- [只读对照源码](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_KEEPER_HISTORICAL_PROTECTED_RECEIPT_COMPONENT_V1/probe.c)，SHA-256 `63fa486d2825862ff0aae655ac099b90b74e1c64fe5e1e6e0fc4ac216a80cade`。
- [原进程与权限回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_KEEPER_HISTORICAL_PROTECTED_RECEIPT_COMPONENT_V1/terminal.json)，SHA-256 `e5159195429ecc81986a2cb1a57ab5449919533fceba74d407f2a0fd9dd0249e`。
