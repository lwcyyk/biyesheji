# G2 工程验证的论文证据补充

本稿补充 V4 证据草稿。在既有验收截止点之后，新增结果主要来自普通 Windows 文件、管道和进程夹具。正式资格与资源结论以冻结账本为准。 [V4 草稿](../G2_V1004_THESIS_EVIDENCE_CUT_V1003_V1/G2_THESIS_ENGINEERING_EVIDENCE_V4.md) · [V1030 部分验收](../G2_V1030_PARTIAL_ACCEPTANCE_V1.json)

## 回证正文与原写柄关闭

在 V1020 的普通 Windows 文件夹具中，注入首次短写后，Manager 用 42 次收尾调用完成失败回证及其原写柄关闭。收尾额度为 41 次的对照仍保存了同样的 254 字节正文，SHA-256 相同，原写柄关闭当时未获确认。证据分别记录了独立读柄完成回读，以及夹具对遗留句柄的后续处置。这对输入说明，正文与哈希一致时，仍需单独核验原写柄是否按时关闭。 [Win32 收尾原始回证](../G2_V1020_NATIVE_MANAGER_WIN32_RECEIPT_TAIL_V1/win32_receipt_tail_controls.actual.json)

## 双流采集的分片与截止

在 V1024 的普通管道对照中，两次试验分别产生相同的 stdout 和 stderr 原文。集中发送时，采集与两路读柄关闭共计 7 次调用，请求读取 2,560 字节。stdout 保持同一事件且 stderr 逐字节发送时，为 1,029 次和 525,824 字节。静默写端对照中，同步读取跨过截止点，写端关闭后才返回 EOF。该对照同时记录了未能在原额度内关闭的读柄。 [原采集实测](../G2_V1024_NATIVE_MANAGER_WIN32_DUAL_STREAM_TAIL_V1/dual_stream_tail_controls.actual.json)

工作区候选 V1027 在同一字节序列、同一 stderr 分片规则的另一次夹具中，将选定读取请求降到 9,279 字节，调用增至 3,079 次，实测从约 26 毫秒增至约 26 秒。两个夹具均确认双流 EOF 和读柄关闭。资源估算需计入数据分片和空管道探查。该对照只覆盖按读回节奏发送的夹具，正式 R2／R8 的资源上限仍待实测。 [候选分片复测](../G2_V1028_NATIVE_MANAGER_CANDIDATE_DUAL_STREAM_COST_V1/candidate_dual_stream_cost.actual.json)

## R56 同一 W 与正式发行者资格

V947 的同一普通 W 完成 14 组和 20 变体，记录 37 次故障注入预置（fault arms）和 66 次回调。V1031 在原次回证中补计发行者和 ROOT、H、L 的控制管道探查，增加 924 字节选定读取请求，合计 27,061,210 字节。W 侧另有 6 次 CPython 管道探查仍待计价。历史保护夹具的发行者和本次普通发行者具有不同的 PID 和创建时间，正式额度与当前发行者资格仍需同次证据。 [原 W 回证](../G2_V947_R56_V941_CURRENT_SERIAL_LEASE_CHAIN_V1/independent_acceptance.actual.json) · [控制账与原件对照](../G2_V1031_R56_V941_ISSUER_ORIGINAL_AND_CONTROL_PEEK_JOIN_V1.actual.json)

在 V1002 规定的共享读取与角色拓扑条件下，选定读取量为 33,675,714–33,675,718 字节，比历史 32 MiB 对照多 121,282–121,286 字节。该条件差额度量预算证明缺口，正式实际超限保留为 `UNKNOWN`。 [正式拓扑条件账](../G2_V1002_R56_CURRENT_V941_FORMAL_TOPOLOGY_R2_REBIND_V1/R56_current_conditional_topology.actual.json)

## R47 超时分支的资源与 T20

工作区 R997 的普通超时夹具保留了 628 字节失败帧，尾标记的独立读柄在 90.8798772 秒关闭。V1032 按该次记录核对了 49,167,562 字节的选定读取请求和 316,098 字节的选定证据留存。最终见证追加为 14,642 字节。普通模型的 8 份 T20 文件均记录了长度与 SHA-256，监督器在该次的 T20 回读结果仍为 `UNKNOWN`，整次归档保留 `UNKNOWN_NO_RETRY`。 [原超时回证](../G2_V997_R47_R997_FAILURE_FRAME_LIVE_CUTOFF_CONTROL_V1/failure_frame_live_cutoff.actual.json) · [同次资源账](../G2_V1032_R47_R997_SAME_ATTEMPT_TIMEOUT_OWNER_BUDGET_V1.actual.json)

## 正式验收的证据边界

V1030 截面记录 Native 正式启动 0 次、剩余 1 次，R56 和 R47 正式回归均未启动，正式资源值仍为空。发布、当前原件身份和联合预算具备同次回证后，才可据正式结果更新结论。 [V1030 账本](../G2_V1030_PARTIAL_LEDGER_V1.json)
