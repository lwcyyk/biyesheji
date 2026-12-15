# G2 实验结果与证据边界

本节检验三个问题。进程退出与输出正文能否确定操作按时结束？发生写入失败时，如何区分已计费、已落盘和已确认持久化的字节？同一测试工作负载的局部通过能够支持哪些正式结论？统计单位为一份原始尝试记录，进程由 PID 和创建时间共同标识。下列读请求以字节计，时间差均在单次尝试的同一时钟内计算。证据截至 V1149，另附 V1150 的来源核对。[验收账本](../G2_V1149_PARTIAL_LEDGER_V1.json) · [来源回读](../G2_V1150_NATIVE_CONSOLE_AND_PHYSICAL_SOURCE_RECONCILIATION_V1/readback.actual.json)

## 同一 W 的事件与文件

普通 R56 夹具由同一发行者连接 ROOT、H、L、W。106 个来源原件保管至终态，H、L、W 各退回 17 项租约。四个原进程均退出 0，八条原始流分别确认 EOF。ROOT 出生后生成的清单显式记录未批准。T01 的四份 Python 正文与两份实载扩展均有同次来源记录。由单个 W 的 20 行 JSONL 逐行复核变体身份、连续事件序号、观察完成标志和结果，得到 14 个模板、20 个通过的变体、1,121 条事件。其中 37 条为 `INJECTED_FAILURE`，66 条为 `SYNTHETIC_CALLBACK`。两个计数均与 W 的预算计数器吻合。每条 PASS 对应一次预定行为判定，其中包括预期拒绝。[同次回证](../G2_V1136_R56_POSTBIRTH_MANIFEST_FOUR_ROLE_SHARED_CUSTODY_V1/nested_chain.actual.json) · [逐变体见证](../G2_V1136_R56_POSTBIRTH_MANIFEST_FOUR_ROLE_SHARED_CUSTODY_V1/outputs/LOCAL_CONTROL_FLOW_WITNESS.jsonl) · [四组原始流](../G2_V1137_R56_POSTBIRTH_MANIFEST_FOUR_ROLE_READBACK_V1/four_role_postbirth_manifest_readback.actual.json)

输出目录有 76 份变体文件和一份 128,147 字节的见证。W 的载荷计费为 182,121 字节，复核时文件长度合计 179,745 字节。差额 2,376 字节全部来自 T06 的 RESULTS.json 和 T09 的 STATE_WITNESS.json。两次写入在准入时被拒绝，各留下零字节文件。下表还列出两项长度完整且协议未通过的输出。[文件级复算](evidence_index.json)

| 变体与文件 | 计费字节 | 文件字节 | 见证记录 |
|---|---:|---:|---|
| T06 · RESULTS.json | 2,360 | 0 | 写入准入拒绝 |
| T07 · RESULTS.json | 2,360 | 2,360 | 原生 fsync 调用前拒绝 |
| T08 · EARLY_FAILURE.json | 870 | 870 | 原生 fsync 调用前拒绝 |
| T09 · STATE_WITNESS.json | 16 | 0 | 写入准入拒绝 |

这四个观测分别约束资源计费和完成判据。由文件长度反推计费会漏掉已预扣的 2,376 字节。用长度相等判定持久化会把 T07 和 T08 计为成功。文件摘要由本次回读计算，用来复核当前所见字节。原生同步是否返回须查看尝试当时记录的事件。断电持久性仍待独立验证。

### R56 读取费用的条件推导

V1139 已把共享来源按每次尝试计一次，发放和最终回复正文也已入账。本次按同次计数和对应源码补入解释器及配置复读、各角色加载前的 ABI 文件、控制管道探查、串行映像元数据和租约探查。正常案还计入 W 的额外工作、固定输入以及发行者读取见证的独立请求。W 的来源计数器从已计的 228,002 字节加载费用起算，合并时扣除这一次重复。W 自身读取见证的费用已含在该计数器内。[原始分项](../G2_V1139_R56_ORDINARY_BRANCH_R2_ATTRIBUTION_V1.json) · [逐项复算](evidence_index.json)

| 普通尝试 | 原小计 | 本次补计 | 可归因读取请求 |
|---|---:|---:|---:|
| V1136 正常案 | 25,233,798 | 2,180,145 | 27,413,943 |
| V1130 首次拒绝 | 24,709,722 | 218,827 | 24,928,549 |

首次拒绝案的 H 只收到预期 12 字节中的 11 字节，L 和 W 启动均为 0。该次保留 `UNKNOWN_NO_RETRY`。两行来自独立尝试，工作负载和收尾路径不同。两个小计尚缺发行者在 Python 3.14 下的串行探查、其余隐式操作和正式外层开销。首败 ACK 暂用原账的 9 字节口径。正式资源上限及是否超限仍待判定。[H 首败回证](../G2_V1131_R56_H_PARTIAL_RELEASE_FIRST_REFUSAL_ACCEPTANCE_V1/H_first_failure_acceptance.actual.json) · [Python 3.12 探查依据](../G2_V1064_R56_R47_PINNED_CPYTHON_PEEK_ABI_V1.actual.json)

## T20 阶段观察与最终归档

R997 的两次普通模型各覆盖 28 个测试和 54 个变体。每次均从 STATE_WITNESS 出发复核八个阶段文件的长度、摘要、前序摘要和事件编号范围。下表为各次均观测到的事件条数。准备和清理阶段的 0 表示该阶段观察到的适配器事件数，清理是否返回另由 `fixture_cleanup_returned` 记录。[正常模型](../G2_V1070_R47_R997_LIVE_MARKER_PAIR_V1/normal/fixture.actual.json) · [首次短写模型](../G2_V1070_R47_R997_LIVE_MARKER_PAIR_V1/first_failure/fixture.actual.json)

| 变体 | 准备 | 主调用 | 恢复 | 清理 | 主调用持久化判定在恢复后的取值 |
|---|---:|---:|---:|---:|---|
| V01 | 0 | 34 | 471 | 0 | 写入前预留被拒，保持 false |
| V02 | 0 | 38 | 415 | 0 | 已尝试写入，保持 UNKNOWN |

两次模型的阶段摘要链相同，最终结果不同。正常案的监督器退出 0，归档和尾标记关闭在期限内。首败案最终写入请求为 18,061 字节，保留前缀 512 字节，监督器退出 1，结论为 `UNKNOWN_NO_RETRY`。因此，完整阶段链足以核对分阶段观察，整次通过还需独立核对最终写入和收尾。两次模型均记录正式 Driver 启动 0 次。[原进程与归档对照](../G2_V1071_R47_R997_SAME_ATTEMPT_MARKER_CLOSURE_PAIR_V1.actual.json)

## 截止时仍挂起的原读取

同步采集器在截止前发起读取，原管道在截止后 90.1991 毫秒才返回 EOF。旧采集函数正常返回，记录了 EOF。修订后的采集器在另一普通管道上先记录截止时仍挂起，再将晚 87.7138 毫秒返回的 EOF 单独记为迟到。两次等待由夹具控制，时间差只用于验证截止判据。[旧采集对照](../G2_V1143_R47_LATE_EOF_COMPONENT_ACTUAL_V1.json) · [修订后对照](../G2_V1146_R47_ABSOLUTE_CAPTURE_COMPONENT_ACTUAL_V1.json)

在后续两个普通子进程中，stdout 和 stderr 分别输出相同的 10 字节正文，两个原进程都退出 0。正常案最后关柄早于截止 3,860.469 毫秒。迟到案在首次封存时保留四个原柄，随后两路 EOF 分别晚 29.3542 和 29.4053 毫秒，最后关柄晚 38.1389 毫秒。后续收尾计费为 10 次调用、40 字节读取请求。这里的接续由同一夹具进程内的另一计费对象承担，记录覆盖计费归属转移和原柄关闭。跨进程独立保管以及监督器死亡后的恢复仍需另证。原始退出码、正文及最终 EOF 相同的两案，只有期限内的一案满足按时收尾判据。[正常案](../G2_V1148_R47_REAL_CHILD_CAPTURE_CUSTODY_V1/normal/case.actual.json) · [首次截止](../G2_V1148_R47_REAL_CHILD_CAPTURE_CUSTODY_V1/late/first_cutoff.actual.json) · [迟到案终态](../G2_V1148_R47_REAL_CHILD_CAPTURE_CUSTODY_V1/late/case.actual.json)

## Native 资源与结论范围

普通来源夹具中，Manager 在单次正常路径上记录了 47,686,703 字节选定读取请求。共享 SDK 时钟计数为 35,824，相对进程上限 40,000 余 4,176 次。独立截止案第一次观察时有 202 个活柄，原请求后来达到双 EOF。首次截止状态保留。上述数据覆盖固定普通子进程及 167 项运行时来源。[正常案](../G2_V1107_NATIVE_CURRENT_SOURCE_AND_CAPTURE_SHARED_CLOCK_V1/normal/fixture.actual.json) · [首次截止](../G2_V1107_NATIVE_CURRENT_SOURCE_AND_CAPTURE_SHARED_CLOCK_V1/cutoff/first_cutoff.actual.json) · [后续终态](../G2_V1107_NATIVE_CURRENT_SOURCE_AND_CAPTURE_SHARED_CLOCK_V1/cutoff/fixture.actual.json)

按当前六组外部预留及 Manager、Observer 两组本地预留求和，选定留存包络为 3,223,958 字节。相对 B–H 历史参考值 1,441,792 字节，预算证明缺口为 1,782,166 字节。正式完整失败路线的实际超限状态为 `UNKNOWN`。管理器错误流、外层失败归档及完整累计写入仍需定界。[容量依据](../G2_V1100_NATIVE_CURRENT_OUTER_STREAM_AND_AUTHORITY_R7_WITNESS_V1/current_outer_stream_and_authority_R7.actual.json)

当前证据支持上述工程边界和反例。正式 Native 启动 0 次、剩余 1 次，R56 和原 28／54 正式回归均待执行，R1–R8 正式值待定。已通过的 CC02 场景沿用原限定范围。上述样本无法估计故障发生率、尾延迟分布或总体可靠性。[CC02 与历史范围](../G2_V1004_THESIS_EVIDENCE_CUT_V1003_V1/G2_THESIS_ENGINEERING_EVIDENCE_V4.md) · [V5 补充](../G2_V1033_THESIS_EVIDENCE_SUPPLEMENT_V1/G2_THESIS_EVIDENCE_SUPPLEMENT_V5.md)

在本机证据目录中运行 `python -I -S -B verify_evidence.py` 可重算关键数值、核对正文和索引摘要。该命令只读归档文件。[核验脚本](verify_evidence.py)
