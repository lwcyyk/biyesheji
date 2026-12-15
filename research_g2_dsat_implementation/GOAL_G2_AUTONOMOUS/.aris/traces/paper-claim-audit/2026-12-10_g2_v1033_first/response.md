总体 **WARN**。共拆分 **65 项原子声明：61 PASS、4 WARN、0 FAIL**。全部明确数值与可重算算术一致；四处 WARN 涉及措辞超出限定材料直接记录的精度。普通夹具、条件预算与正式结果的主要边界保持。

只读取指定的补充文档与 10 份证据 JSON；V4、证据中的外链及底层工作负载均未打开或执行，文件保持原样。

证据简称采用版本号，字段均指对应指定 JSON。

| 声明编号 | 文稿行 | 核验内容与字段 | 状态 |
|---|---:|---|---|
| C01–02 | 3 | 新增证据来自普通夹具；正式结论受冻结账本约束。各证据 `scope`／`exact_scope` 与 V1030 正式状态支持。 | PASS ×2 |
| C03–04 | 7 | V1020 普通 Windows 文件夹具、首次短写注入：`scope`；`cases.first_partial.producer_phases.management.result.json.short_injection` 记录 SDK 请求 893 B、适配器请求 11 B。 | PASS ×2 |
| C05–06 | 7 | 42 次收尾完成失败回证原写柄关闭；41 次对照关闭待确认：两例 `selected_tail_meter.tail_calls`、`phase_status` 和操作列表一致。42 次案例仍有 `directory_guard` 留待清理，正文限定于回证写柄，范围恰当。 | PASS ×2 |
| C07–09 | 7 | 两例回证均为 254 B、SHA-256 相同；41 次例的 `writer_unclosed_at_observation` 包含 `management.unknown.json`。 | PASS ×3 |
| C10 | 7 | 独立读柄完成回读：两例 `files.management.unknown.json.EOF=true`、`read_close_confirmed=true`；`readback_meter.owner=independent_readback`。 | PASS |
| C11 | 7 | “在夹具清理后完成回读”的先后顺序。 | **WARN** |
| C12 | 7 | 正文与哈希一致仍需核验写柄关闭：254 B／同哈希、不同关闭状态构成直接对照。 | PASS |
| C13–14 | 11 | 普通管道与相同输出：V1024 `scope`；dense／fragmented 的 stdout 均 47 B 同哈希，stderr 均 1,024 B 同哈希。 | PASS ×2 |
| C15–16 | 11 | 集中发送 7 次调用、2,560 B 请求：`cases.dense_same_bytes.meter`；独立加和一致。 | PASS ×2 |
| C17 | 11、13 | “逐字节发送”的流范围。 | **WARN** |
| C18–19 | 11 | 分片案例 1,029 次、525,824 B：`cases.fragmented_same_bytes.meter`；独立加和一致。 | PASS ×2 |
| C20–22 | 11 | 读取跨截止、写端关闭后 EOF、原额度内读柄关闭受阻：`deadline_control` 记录返回晚于截止 47,274,400 ns、`EOF_returned_after_writer_close=true`、`selected_close_issue=CC02_DEADLINE`。 | PASS ×3 |
| C23–24 | 13 | V1027 为工作区候选；同字节序列、同发送规则、分开运行：V1028 `scope` 明确记录，原始输出长度／哈希吻合。 | PASS ×2 |
| C25–27 | 13 | 9,279 B、3,079 次、约 26 ms→约 26 s：V1028 fragmented `meter` 与 `elapsed_ns`，旧值取 V1024。 | PASS ×3 |
| C28 | 13 | 两个分片案例双流 EOF、读柄关闭：两份文件 `cases.fragmented_same_bytes.lanes.*` 均为 true。 | PASS |
| C29–31 | 13 | 分片与空管道探查需要计价；发送按读回节奏进行；正式 R2／R8 上限仍待确定。V1028 `peek_calls=2052`、`scope`、两个 `formal_*_approved=null` 支持。 | PASS ×3 |
| C32–34 | 17 | 同一普通 W、14 组、20 变体：V947 `state`、`template_count`、`variant_count`；V1031 `ordinary_workload_verified` 重复确认。 | PASS ×3 |
| C35 | 17 | “37 次故障注入”。 | **WARN** |
| C36 | 17 | 66 次回调：V947 `callbacks=66`；V1031 同值。 | PASS |
| C37–39 | 17 | 原次发行者及 ROOT/H/L 控制探查补账、增加 924 B、合计 27,061,210 B：V1031 `scope`、`ordinary_control_rows` 和汇总字段支持，加和一致。 | PASS ×3 |
| C40 | 17 | W 侧 6 次 CPython 探查待计价：`W_role_BUILTIN_PeekNamedPipe_calls_unpriced=6`，W 的请求字节字段为 null。 | PASS |
| C41–42 | 17 | 历史保护发行者与普通发行者 PID／创建时间均不同，正式额度及资格仍需同次证据：`current_outer_qualification`；`same_original_join=false`；正式读取额度 null。 | PASS ×2 |
| C43–48 | 19 | V1002 条件拓扑、33,675,714–33,675,718 B、历史 32 MiB、差额 121,282–121,286 B、条件预算缺口、实际正式超限 UNKNOWN：相应 `requires_scope`、range、reference、difference 和 `actual_formal_overrun` 全部吻合。 | PASS ×6 |
| C49–52 | 23 | 工作区普通超时夹具、628 B 失败帧、90.8798772 s 标记读柄关闭、V1032 为同次资源核对：V997 `supervisor_scope`、`archive_tail`，V1032 `exact_scope` 支持。 | PASS ×4 |
| C53–55 | 23 | 49,167,562 B 选定读取、316,098 B 选定留存、14,642 B 最终见证追加：V1032 分项、总计和 `R6_witness` 全部可重算。 | PASS ×3 |
| C56 | 23 | 普通模型 8 份 T20 文件：`T20.ordinary_model_phase_files_present=8`；`sources[13:21]` 恰有 8 个 T20 条目。 | PASS |
| C57 | 23 | 8 份 T20 文件“均可回读”。 | **WARN** |
| C58–59 | 23 | 监督器同次 T20 为 UNKNOWN，整次归档 UNKNOWN_NO_RETRY：V1032 `T20`、`V997_R8_observed` 与 V997 `archive_tail.state` 一致。 | PASS ×2 |
| C60–65 | 27 | Native 正式启动 0、剩余 1、R56 尚未启动、R47 尚未启动、正式资源值为空、发布／身份／联合预算仍为后续门槛：V1030 acceptance 顶层及 R47 子项支持；ledger 对 acceptance 的长度／哈希固定关系核对通过。 | PASS ×6 |

四项待处理问题：

| 编号 | 位置与原文 | 实际证据 | 精确原因与建议 | 状态 |
|---|---|---|---|---|
| W1 / C11 | L7：“独立读柄在夹具清理后完成回读” | V1020 分别记录 `outside_fixture_cleanup`、`readback_meter`、EOF／read-close；指定 JSON 中没有 cleanup 与 readback 的有序事件或时间戳。 | 完成回读及额外清理均有证据，二者先后顺序超出直接字段。建议改为“夹具另行清理遗留句柄，独立读柄完成回读”，或补入明确的顺序回证。 | WARN，待收窄措辞 |
| W2 / C17 | L11、L13：“逐字节发送” | V1024 fragmented stdout：`read_returns={"0":1,"47":1}`；stderr：`{"0":1,"1":1024}`。V1028 stdout 一次 47 B；stderr 1,024 次 ×1 B。 | 当前表述容易被理解为两路都逐字节发送。建议首次写明“stderr 逐字节发送、stdout 保持同一 47 字节事件”；后文可称“同一 stderr 分片规则”。 | WARN，范围精度 |
| W3 / C35 | L17：“37 次故障注入” | V947 `fault_arms=37`；V1031 `ordinary_workload_verified.fault_arms=37`。 | 限定材料明确计数的是故障武装操作；实际触发／生效次数没有独立字段。建议使用“37 次故障武装（fault arms）”，或补充实际触发次数证据。 | WARN，事件语义 |
| W4 / C57 | L23：“8 份 T20 文件均可回读” | V1032 `ordinary_model_phase_files_present=8`，8 个源条目记录长度和 SHA-256；显式 `supervisor_same_attempt_T20_readback=UNKNOWN`。 | 源清单支持文件存在及已有内容哈希记录；普通模型的专门回读结果字段缺位，无法核验“均可回读”的具体语义。建议改为“普通模型的 8 份 T20 文件已记录长度与哈希”，保留监督器 UNKNOWN。 | WARN，证据表述 |

关键重算结果：

- V1020：`13+10+9+10=42`；短一调用对照 `13+10+9+9=41`。
- V1024：集中 `(2+3)+2=7` 次、`1024+1536=2560 B`；分片 `(2+1025)+2=1029` 次、`1024+524800=525824 B`。
- V1028：`2052 peek +1025 read +2 close=3079` 次；`1071+2052×4=9279 B`。时间为 **25.852 ms → 26.0397488 s**。
- V1031：发行者 `68+60+64+624=816 B`；角色侧 `36×3=108 B`；合计增加 `924 B`；`27,060,286+924=27,061,210 B`。
- V1002：`32 MiB=33,554,432 B`；两端差值为 **121,282、121,286 B**。完整条件总量在材料中为已给出的派生结果，底层 V930 推导超出指定读取范围。
- V1032 R2：`48,923,204+109+628+243,047+574=49,167,562 B`。
- V1032 R7：`72,424+243,046+628=316,098 B`。
- 最终见证追加：`243,046−228,404=14,642 B`。
- 指定文件之间发现 **9 个长度／SHA-256 引用关系，全部匹配**。

正式边界检查通过：文稿明确保留工作区／普通夹具限定、V1002 条件预算限定及正式 `UNKNOWN`／null 状态。V1028 的时间对比属于同输入规则的分次实测；V1032 是选定所有者资源清单，仍留有外层 Peek 元数据请求量 null 等未计价项。

实际读取文件清单，均相对 `D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS`：

1. `G2_V1033_THESIS_EVIDENCE_SUPPLEMENT_V1/G2_THESIS_EVIDENCE_SUPPLEMENT_V5.md`
2. `G2_V1020_NATIVE_MANAGER_WIN32_RECEIPT_TAIL_V1/win32_receipt_tail_controls.actual.json`
3. `G2_V1024_NATIVE_MANAGER_WIN32_DUAL_STREAM_TAIL_V1/dual_stream_tail_controls.actual.json`
4. `G2_V1028_NATIVE_MANAGER_CANDIDATE_DUAL_STREAM_COST_V1/candidate_dual_stream_cost.actual.json`
5. `G2_V947_R56_V941_CURRENT_SERIAL_LEASE_CHAIN_V1/independent_acceptance.actual.json`
6. `G2_V1031_R56_V941_ISSUER_ORIGINAL_AND_CONTROL_PEEK_JOIN_V1.actual.json`
7. `G2_V1002_R56_CURRENT_V941_FORMAL_TOPOLOGY_R2_REBIND_V1/R56_current_conditional_topology.actual.json`
8. `G2_V997_R47_R997_FAILURE_FRAME_LIVE_CUTOFF_CONTROL_V1/failure_frame_live_cutoff.actual.json`
9. `G2_V1032_R47_R997_SAME_ATTEMPT_TIMEOUT_OWNER_BUDGET_V1.actual.json`
10. `G2_V1030_PARTIAL_ACCEPTANCE_V1.json`
11. `G2_V1030_PARTIAL_LEDGER_V1.json`
