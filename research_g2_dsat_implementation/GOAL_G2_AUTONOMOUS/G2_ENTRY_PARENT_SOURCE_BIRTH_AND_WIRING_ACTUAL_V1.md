# V192：Entry 父来源句柄出生与隔离接线

基于现有 Win32 出生辅助函数，隔离后继将继承列表从 37 扩为 **39 个句柄**：在 22 个提供者句柄之后追加父来源元数据和只读节，并在命令末尾追加 `--parent-source` 及两个句柄值。列表继续逐项检查继承标志与别名；恢复前检查覆盖新增的两个发送侧副本。

一次普通账户合成 Job 对照使用 11 对合成提供者句柄和同一夹具映像的父来源对。子进程核验 54 项参数、父来源同物关系并完成六路七字节原始流；父进程以原始子进程句柄确认出生和退出，并确认 Job 终态、六路内容回读与已知句柄清零。父来源两槽别名、已有来源／提供者别名、过早恢复以及父来源副本仍打开时恢复均被拒绝。对照记录工作调用 427 次、收尾调用 120 次、峰值 51 个句柄；来源显式请求共 217,137 字节，其中夹具自身映像及 EOF 为 217,089 字节。该数据属于独立合成组件，无法替代完整正式执行账。

基于 Entry24 另建隔离接线候选：通过既有发行者资格门后才从 Entry 原柄制作父来源对，传给出生辅助函数；发送侧原有关闭循环覆盖新增副本。由于当前固定 Root30 尚未与 54 项接收候选及资格证明形成同一发行链，候选新增 `ENTRY_PARENT_ROOT_SUCCESSOR_BINDING_PENDING` 停止门。原 `ENTRY_PROVIDER_ISSUER_PENDING` 继续存在，相关资格变量仍为 false；源码和构建产物仅位于研究目录。

诊断版与发行版均通过严格编译。诊断版准入和分配自检通过；缺参及发行版自检入口均按预期拒绝，五个进程取得原柄终态与双路 EOF。发行候选为 244,736 字节、SHA-256 `78c125f31436d61fc91c232a0c520d2809c82845311a4e312528516c61111f68`，PE `SizeOfImage` 为 1,449,984 字节；与 Entry24 的文件长度相同，摘要已经改变。该映像尚未发布或被 Keeper 在真实资格链中散列。

合成 Job 对照使用独立子进程和合成来源资格，未调用完整生产 `g2_entry_close_launch`、真实 Root 接收、受保护 ACL 或正式发行者链。当前报告预留、32 MiB 来源预算、2 MiB 联合证据与全部 R1–R8 仍待同构建证明；正式 Native 启动 0 次、剩余 1 次。

- [39 句柄合成出生回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ENTRY_PARENT_SOURCE_BIRTH_COMPONENT_V1/terminal.json)，SHA-256 `094e68d57fbc618afe811e82827d3a5bcc88af5437681fe2d38346db6d29b9f2`。
- [Entry 隔离候选源码](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ENTRY_PARENT_SOURCE_WIRING_CANDIDATE_V1/entry_parent_source_candidate.c)，SHA-256 `c57d3bc0718ac2b9a7e1e646d89cb0e46569bbe40587a3cf4d758726f3819c0f`。
- [双构建记录](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ENTRY_PARENT_SOURCE_WIRING_CANDIDATE_V1/builds.json)与[自检回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ENTRY_PARENT_SOURCE_WIRING_CANDIDATE_V1/verify.terminal.json)。
