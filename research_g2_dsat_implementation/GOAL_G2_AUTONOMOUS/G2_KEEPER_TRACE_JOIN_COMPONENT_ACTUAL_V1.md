# V200：Keeper 新字段与既有回证合入对照

使用 V199 的 Entry 隔离候选，组合调用新增 Root trace／同物状态检查、既有 Root／S 回证解析和四路快照合入。Root／S 身份、状态和长文本均为合成 JSON；六路历史原始流只查询已有物理元数据，没有读取正文或改变文件。

独立组件结果为 **2 份合格样本通过、25 份错配或损坏样本拒绝**，最大合成回证 74,011 字节；来源正文读取 0，组件已知句柄末态 0。拒绝集包含既有身份、时间和 JSON 错配，以及新增的 trace 拒绝、路径失败、非零同物状态、重复字段和未完成调用。原进程句柄确认退出 0，stdout/stderr 均到 EOF。

该对照验证新增检查与既有解析／内层合入可以在同一实例组合；它没有调用受保护文件的完整 `g2_keeper_join_claimed_receipts` 打开、ACL 和声明读回路径。此前 131,072／131,073 字节的长度对照仍是独立组件，不能替代真实受保护报告合入。正式来源、运行预算和同一次真实回证仍待验证；正式 Native 启动 0 次、剩余 1 次。

- [组件源码](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_KEEPER_TRACE_JOIN_COMPONENT_V1/keeper_trace_join_fixture.c)，SHA-256 `bce91798c1ad03f04b0ce65ef21fb1f9891d7372737b34447ecf8dff87924f16`。
- [原进程与对照回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_KEEPER_TRACE_JOIN_COMPONENT_V1/terminal.json)，SHA-256 `06c1b5ce6219c31cbc499d75474d9d3e4f3959ab02590d70e0542561828a49ed`。
