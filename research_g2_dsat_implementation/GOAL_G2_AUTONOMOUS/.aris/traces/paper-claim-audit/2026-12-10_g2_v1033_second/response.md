审计结果：**PASS（限定于补充稿与指定 JSON 证据的对应关系）**。

共核验 **44 个声明组：21 个含定量结果，23 个涉及实测范围或资格边界；PASS 44，WARN 0，FAIL 0**。发现问题 **0 项**。V4 正文及其时间截面按任务要求排除。全程只读，未执行工作负载、未修改文件。

证据简称与实际读取文件如下，均位于 `D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS`：

| 简称 | 实际读取文件 |
|---|---|
| 稿件 | `G2_V1033_THESIS_EVIDENCE_SUPPLEMENT_V1/G2_THESIS_EVIDENCE_SUPPLEMENT_V5.md` |
| A | `G2_V1020_NATIVE_MANAGER_WIN32_RECEIPT_TAIL_V1/win32_receipt_tail_controls.actual.json` |
| B | `G2_V1024_NATIVE_MANAGER_WIN32_DUAL_STREAM_TAIL_V1/dual_stream_tail_controls.actual.json` |
| C | `G2_V1028_NATIVE_MANAGER_CANDIDATE_DUAL_STREAM_COST_V1/candidate_dual_stream_cost.actual.json` |
| D | `G2_V947_R56_V941_CURRENT_SERIAL_LEASE_CHAIN_V1/independent_acceptance.actual.json` |
| E | `G2_V1031_R56_V941_ISSUER_ORIGINAL_AND_CONTROL_PEEK_JOIN_V1.actual.json` |
| F | `G2_V1002_R56_CURRENT_V941_FORMAL_TOPOLOGY_R2_REBIND_V1/R56_current_conditional_topology.actual.json` |
| G | `G2_V997_R47_R997_FAILURE_FRAME_LIVE_CUTOFF_CONTROL_V1/failure_frame_live_cutoff.actual.json` |
| H | `G2_V1032_R47_R997_SAME_ATTEMPT_TIMEOUT_OWNER_BUDGET_V1.actual.json` |
| I | `G2_V1030_PARTIAL_ACCEPTANCE_V1.json` |
| J | `G2_V1030_PARTIAL_LEDGER_V1.json` |

下表全部声明状态为 **PASS**；“字段”均为对应 JSON 路径。

| ID | 稿件行 | 声明及证据对应 |
|---|---:|---|
| 01 | 3 | 新增工程证据主要属于普通文件、管道、进程夹具。A/B/C 的 `scope`、D 的普通 W 状态、G 的 `supervisor_scope`、H 的 `exact_scope` 一致。 |
| 02 | 3 | 正式资格与资源结论受冻结账本约束。J `state=COMMITTED`；I `formal_dispatch_allowed=false`、`goal_complete=false`。 |
| 03 | 7 | 普通 Windows 文件夹具注入首次短写。A `scope` 与 `cases.first_partial.producer_phases["management.result.json"].short_injection`：SDK 请求 893 字节，Win32 适配器请求 11 字节。 |
| 04 | 7 | 42 次收尾调用完成失败回证及其写柄关闭。A `cases.first_partial.selected_tail_meter.tail_calls=42`；`phase_status=FAILURE_BODY_AND_CLOSE_CONFIRMED`；失败回证操作列表含 `CloseHandle`。 |
| 05 | 7 | 41 次对照中原写柄关闭仍待确认。A `cases.first_partial_one_tail_call_short`：`tail_calls=41`、`phase_status=FAILURE_BODY_CLOSE_UNCONFIRMED`，遗留句柄包含 `management.unknown.json`。 |
| 06 | 7 | 两个失败回证同为 254 字节且 SHA-256 相同。A 两例 `files["management.unknown.json"]` 均为 254 字节，哈希均为 `491f4a8b…2c3a8db9d`。 |
| 07 | 7 | 独立读柄已完成回读。A 两例对应文件均 `EOF=true`、`read_close_confirmed=true`；`readback_meter.owner=independent_readback`。 |
| 08 | 7 | 后续夹具清理单独记录。A 两例 `outside_fixture_cleanup` 明确列出遗留句柄。 |
| 09 | 7 | 正文、哈希相同仍需独立确认原写柄关闭。A 两例形成直接对照；结论限定于这对输入，范围成立。 |
| 10 | 11 | 普通管道两例 stdout/stderr 原文相同。B `dense_same_bytes`、`fragmented_same_bytes` 两路长度和 SHA-256 分别一致。 |
| 11 | 11 | 集中发送共 7 次调用、2,560 字节请求。B `cases.dense_same_bytes.meter.tail_calls/tail_read_requests`；读次数与关闭次数重算一致。 |
| 12 | 11 | stdout 保持同一事件，stderr 逐字节时为 1,029 次、525,824 字节。B `fragmented_same_bytes`：stdout 47 字节；stderr `read_returns["1"]=1024`；计量字段一致。 |
| 13 | 11 | 静默写端使同步读取跨过截止点，关闭写端后返回 EOF。B `deadline_control` 的进入/返回时间、`done_after_cutoff_before_writer_closed=false`、`EOF_returned_after_writer_close=true` 支持。 |
| 14 | 11 | 对照读柄未在原额度内关闭。B `selected_close_issue=CC02_DEADLINE`、`selected_meter.live_handles=1`、`fixture_reader_close_outside_expired_budget=true`。 |
| 15 | 13 | V1027 工作区候选在另一夹具中采用相同字节与 stderr 分片规则。C `scope` 明示工作区适配器、独立试次、相同输入和发送节奏。 |
| 16 | 13 | 候选为 9,279 字节、3,079 次调用。C `cases.fragmented_same_bytes.meter` 与分项重算一致。 |
| 17 | 13 | 耗时约从 26 毫秒增至 26 秒。C `same_raw_comparisons.fragmented_same_bytes`：25,852,000 ns 与 26,039,748,800 ns，即 25.852 ms 与 26.0397488 s。 |
| 18 | 13 | 两次分片夹具均确认双流 EOF 与读柄关闭。B/C 相应 `lanes.stdout/stderr` 均为 `EOF=true`、`reader_close_confirmed=true`。 |
| 19 | 13 | 资源估算应包括分片与空管道探查。B 的分片读请求增幅、C 的 `peek_calls=2052` 及其计量开销支持该有限工程推论。 |
| 20 | 13 | 对照限定于按读回节奏发送，正式 R2/R8 上限待实测。B/C `scope` 明示发送节奏限制；`formal_R2_approved`、`formal_R8_approved` 均为 null。 |
| 21 | 17 | 同一普通 W 完成 14 组、20 变体。D `template_count=14`、`variant_count=20`、同一 W 验收状态；E `ordinary_workload_verified` 交叉一致。 |
| 22 | 17 | 37 次 fault arms、66 次回调。D/E `fault_arms=37`、`callbacks=66`。 |
| 23 | 17 | 原次控制管道账新增 924 字节。E `added_issuer_peek_read_requests=816`、`added_ROOT_H_L_peek_read_requests=108`；角色原件身份与 D 一致。 |
| 24 | 17 | 合计选定请求 27,061,210 字节。E `ordinary_selected_read_requests`；27,060,286 + 816 + 108 重算一致。 |
| 25 | 17 | W 侧 6 次 CPython 探查仍待计价。E `W_role_BUILTIN_PeekNamedPipe_calls_unpriced=6`；W 侧字节字段为 null。 |
| 26 | 17 | 历史保护发行者与当前普通发行者 PID、创建时间不同。E `current_outer_qualification`：当前 `(26800,134413641672045596)`；历史 `(12308,134406484969873034)`；`same_original_join=false`。 |
| 27 | 17 | 正式额度和当前发行者资格需要同次证据。E `current_outer_qualification.still_required`、`formal_R56_approved_read_bytes=null` 支持。 |
| 28 | 19 | V1002 数值依赖共享读取与角色拓扑条件。F `requires_scope` 明列 V930 拓扑、ROOT 复用、H/L 单次成功释放、独立 W 范围。 |
| 29 | 19 | 条件选定读取量为 33,675,714–33,675,718 字节。F `conditional_selected_range_requests` 完全一致。 |
| 30 | 19 | 比历史 32 MiB 多 121,282–121,286 字节。F 历史参考为 33,554,432 字节；二进制单位换算与差值重算一致。 |
| 31 | 19 | 条件差额用于预算证明缺口；正式实际超限保留 UNKNOWN。F `actual_formal_overrun=UNKNOWN`、`formal_R56_read_cap=null`，正文保留了条件性质。 |
| 32 | 23 | R997 证据属于工作区普通超时夹具。G `supervisor_scope=WORKSPACE_SOURCE_ONLY`；H `exact_scope` 明示已有普通超时试次及选定责任主体清单。 |
| 33 | 23 | 失败帧为 628 字节。G `archive_tail.same_original_failure_frame_bytes=628`，与 stdout 元数据一致。 |
| 34 | 23 | 尾标记读柄在 90.8798772 秒关闭。G `archive_tail.marker_read_close_seconds` 与 H `V997_R8_observed.marker_close_elapsed_s` 一致。 |
| 35 | 23 | V1032 核对 49,167,562 字节选定读取请求。H `selected_R2_requested_bytes_total`；五项互斥分项求和一致。 |
| 36 | 23 | 选定证据留存为 316,098 字节。H `R7_selected_retained_total`；三项留存分项求和一致。 |
| 37 | 23 | 最终见证追加为 14,642 字节。H `R6_witness.final_frame_confirmed_bytes`；243,046 − 228,404 重算一致。 |
| 38 | 23 | 普通模型有 8 份 T20 文件，均记录长度和 SHA-256。H `T20.ordinary_model_phase_files_present=8`；`sources` 中恰有八个 T20 条目，均具长度与 64 位十六进制哈希记录。 |
| 39 | 23 | 同次监督器 T20 回读结果 UNKNOWN。H `T20.supervisor_same_attempt_T20_readback=UNKNOWN`、`formal_T20_pass_claim=false`。 |
| 40 | 23 | 整次归档保留 UNKNOWN_NO_RETRY。G `archive_tail.state` 与 H `V997_R8_observed.archive_disposition` 一致。 |
| 41 | 27 | V1030 Native 正式启动 0 次、剩余 1 次。I `formal_native_starts=0`、`formal_native_remaining=1`。 |
| 42 | 27 | R56、R47 正式回归均未启动。I `formal_R56=NOT_RUN`、`formal_28_54=NOT_RUN`，R47 发布和普通外层条目均 `formal_starts=0`；G/H 同时记录 R47 正式启动 0 次。 |
| 43 | 27 | 正式资源值为空。I `formal_approved_resources.R1…R8` 八项均为 null。 |
| 44 | 27 | 发布、当前原件身份与联合预算完成同次回证后才能更新正式结论。I 的当前发布、R47/R56 `next_gate`，E 的资格要求与 H 的正式外层待办共同支持这一必要条件。 |

重算结果：

- V1020：成功关闭分项调用 `13+10+9+10=42`；短一调用分项 `13+10+9+9=41`。
- V1024：集中发送 `2+3+2=7` 次、`1024+1536=2560` 字节；分片发送 `2+1025+2=1029` 次、`1024+524800=525824` 字节。
- V1028：`2052+1025+2=3079` 次；正文请求 `1071` 加探查元数据 `2052×4`，共 `9279` 字节。
- V1031：发行者 `68+60+64+624=816`；ROOT/H/L `36×3=108`；新增 `924`，总计 `27061210` 字节。
- V1002：`32×1024²=33554432`；两端差值分别为 `121282`、`121286` 字节。
- V1032：R2 `48923204+109+628+243047+574=49167562`；R7 `72424+243046+628=316098`；见证追加 `243046−228404=14642`。
- T20 八文件长度合计 `49480`，加状态见证 `22944` 得 `72424`，与普通模型阶段及状态文件留存分项相符。
- 指定文件之间共 **9 处引用关系**可校验长度和 SHA-256，**全部吻合**，包括 J 到 I 的冻结引用。

范围说明：42 次仅覆盖所述 Manager 收尾调用，目录守卫的夹具清理另计；9,279、27,061,210、49,167,562 和 316,098 均保持“选定”范围；V1002 保持条件预算性质；八份 T20 元数据保持普通模型证据性质。稿件在这些边界上均与来源一致。源文件清单之外的原始帧、逐事件日志、上游预算底账以及 T20 正文未展开核验。
