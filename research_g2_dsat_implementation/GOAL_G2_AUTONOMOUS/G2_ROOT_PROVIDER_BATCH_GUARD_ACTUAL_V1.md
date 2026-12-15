# Root 来源句柄批量预留

V218 的来源转交已对每次复制执行容量检查，但转交前的 22 槽批量检查只计算已登记活体，没有计入待登记继承槽。在具名夹具中，42 个已登记句柄加 1 个待登记槽时，旧候选复制并检查 21 个句柄，第 22 次才在调用前拒绝，随后回收 63 个已登记句柄。

新隔离候选将待登记槽加入原批量预留；容量不足时在首个 `DuplicateHandle` 前拒绝，并使用既有拒绝记录登记操作和原因。已发出调用的失败／未知返回仍沿用原保管语义。

| 已登记／合成待登记 | 结果 | 已发出的转交工作调用 | 回收 |
| --- | --- | ---: | --- |
| 41／1 | 22 个实际文件／节句柄副本全部转交；计入待登记槽后达到 64 | 44 | 63 个已登记句柄关闭返回确认 |
| 42／1 | 批量预留拒绝，复制 0 个 | 0 | 42 个已登记句柄关闭返回确认 |

对照使用历史保护文件的只读句柄、文件节和合成事件，待登记的 1 个槽为夹具输入；两组件原柄均确认退出 0，stdout/stderr 各自 EOF。与 V218 的同一具名不足槽路径相比，新路径避免 21 次实际复制、21 次继承标志查询及 21 次对应关闭；这是该夹具路径的调用差额，不自动作为正式全路径或 2 MiB 写入节省。

## 构建和限制

新 Root 候选严格编译为 241,152 字节，SHA-256 `fdd58d55a19c0a80dc967a48d6d9e9ea6cdd853dd8c4e5c03f131457a6ee2d75`。Entry 已重绑该摘要，发行候选 247,808 字节，SHA-256 `a22003d93f66822b5cb72876dbb5ba6d7122920916037f1d41c47cbde4177b97`；其原准入／分配自检通过。候选均未发布。

新旧候选的 Root 和 Entry 文件长度相同；在此前一次完整读取及其余条件均不变时，文件长度的来源请求增量为 0。实际受保护发行者、继承向量、失败返回槽、完整 R1–R8 及 2 MiB／32 MiB 账仍须验证；该修复没有使旧条件缺口自动闭合。

正式 Native 启动 0 次、剩余 1 次；G2 未完成。

- [批量预留的两项回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ROOT_PROVIDER_BATCH_GUARD_CANDIDATE_V1/forward.terminal.json)。
- [转交源码](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ROOT_PROVIDER_BATCH_GUARD_CANDIDATE_V1/g2_formal_provider_root_v3.h)，SHA-256 `3ca8cbb5437532cf11b4a94b4ee1939099bba5db307d90464f6d4854287f9b53`。
- [Entry 重绑定自检](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ENTRY_PROVIDER_BATCH_ROOT_REBIND_CANDIDATE_V1/verify.terminal.json)。
