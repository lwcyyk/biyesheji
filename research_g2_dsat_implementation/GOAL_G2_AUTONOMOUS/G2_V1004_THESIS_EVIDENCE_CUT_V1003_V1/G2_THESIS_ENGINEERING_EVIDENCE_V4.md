# G2 工程验证的论文证据草稿

本稿固定在 V1003 证据截面。评估对象为已冻结的 Windows 合成场景，观察量包括原进程身份和终态、两路原文及各自 EOF、物理文件身份、读取请求及写入留存。统计单位以各条回证中的独立尝试为准。复核脚本检查源摘要并重算本稿事实，运行复核不启动试验。 [V3 证据章节](../G2_V424_THESIS_EVIDENCE_ACCEPTANCE_V1.json) · [V1003 验收状态](../G2_V1003_PARTIAL_ACCEPTANCE_V1.json)

## 已验收的冻结场景

CC02 合成尝试 10 的 ObserverBefore、Writer、Recovery、ObserverAfter 按冻结顺序通过，R1–R8 验收均通过。结论覆盖该输入的进程重建及对应证据完整性。系统重启和断电条件下的持久性尚未建立。 [四阶段验收](../CC02_FOUR_PHASE_ATTEMPT10_R1_R8_FINAL_ACCEPTANCE_V1.json)

CC02 的 CASE_A 与 CASE_B 均通过 Policy 两案恢复验收，共 156 项检查。独立尝试数为两案。适用范围是该 Policy 边界和该次 Windows 来源、进程与回证约束。 [两案验收](../CC02_FORMAL_ACTUAL_TWO_CASE_FINAL_ACCEPTANCE_V2.json)

V3 诊断终态确认了 109 项来源首末关闭。Keeper 预检核对了 11 项来源提供者和 3 个保护映像，Entry 启动 0 次。两组结果用于各自的来源和原件保管范围，当前正式发行者资格仍待实测。 [V3 原始回证](../R56_V3_EMPIRICAL_ACCEPTANCE_V1.json) · [Keeper 原始预检](../G2_V417_KEEPER_PREFLIGHT_V1/outside_host_preflight.actual.json)

## 当前路径的普通实测

| 场景 | 实测结果 | 适用范围和待证项 |
|---|---|---|
| R56 正向 | 同一 W 完成 14 组、20 变体、37 次故障注入和 66 次回调。确认 106 项来源和 17 项租约，T01 核对 4 份 Python 正文与 2 个实载扩展。 | V947 普通夹具的四原进程终态、双流及来源保管。正式外层、发行者和完整资源账仍待。 [正向原始回证](../G2_V947_R56_V941_CURRENT_SERIAL_LEASE_CHAIN_V1/independent_acceptance.actual.json) |
| R56 首败 | 17 项租约回收后，仅接收计划 12 字节中的 11 字节，最终放行保持 `UNKNOWN_NO_RETRY`。 | V1000 普通对照，两原进程终态和双流已封存。该次没有执行正式 W。 [短放行回证](../G2_V1000_R56_V941_LIVE_PARTIAL_RELEASE_CUSTODY_V1/fixture.actual.json) |
| R47 正向与短写 | 当前 R957 的两个普通模型各有 28 案、54 变体及 T20 八相封存，监督器分别退出 0 和 1。 | 两次普通模型，首次短写的未确认前缀按原次保留。正式 Driver 与外层资格待验。 [模型成对回证](../G2_V977_R47_R957_CURRENT_NORMAL_AND_SHORT_WRITE_MODEL_V1/paired_model_readback.actual.json) |
| R47 工作截止 | 工作区 R997 在约 90.009763 秒处置自有 Job，失败帧 628 字节，同次尾标记的独立读柄在 90.879877 秒关闭。 | 归档结果为 `UNKNOWN_NO_RETRY`，工作区来源已核验。保护发布及正式 R8 尚待。 [截止回证](../G2_V997_R47_R997_FAILURE_FRAME_LIVE_CUTOFF_CONTROL_V1/failure_frame_live_cutoff.actual.json) |

## 条件推导与反例

三个固定终态对照在相同的退出码和双流原文字节投影下，分别得到按时完成、确证超时和无法判定。对照表明，单靠该投影无法区分三个场景；原进程上的同域时钟及 EOF、回读和关闭观测提供了区分依据。该结论限于这组输入与观察模型。 [原进程时序对照](../G2_V423_OUTER_TERMINAL_EPOCH_ACCEPTANCE_V1.json)

R56 沿用既定共享读取与角色拓扑，当前来源替换后的选定 R2 条件量为 33,675,714–33,675,718 字节。与历史 32 MiB 对照相比，预算证明缺口为 121,282–121,286 字节。正式实际超限仍为 `UNKNOWN`。 [条件账](../G2_V1002_R56_CURRENT_V941_FORMAL_TOPOLOGY_R2_REBIND_V1/R56_current_conditional_topology.actual.json) 

V971 的 S、ROOT、Entry 和 issuer 同窗时，编译求值得到的具名数据与栈预留下界为 9,023,857 字节。实际并存、复制句柄峰值以及 Python 外层仍待实测。另一个空 Job 对照在当前普通令牌下尝试增加工作集设置，实际返回 Win32 1314，原提交限制保持。该结果只覆盖该普通令牌。 [编译存储值](../G2_V987_NATIVE_V971_R3_NATIVE_NAMED_STORAGE_V1/compiled_named_storage.actual.json) · [空 Job 原件回证](../G2_V991_NATIVE_Y_SAME_ORIGINAL_R5_TRANSITION_CONTROL_V1/native_Y_same_original.actual.json)

两个局部 R7 计费器各自通过时，普通对照在同一目录留存了 16,384 字节，比夹具上限多 1 字节。联合预留候选在创建前拒绝该配置。正式同次 B–H 仍需完整发布者与归档角色的额度和实测。 [联合预留反例](../G2_V969_NATIVE_JOINT_BH_OWNER_RESERVATION_V1/owner_retention_controls.actual.json)

## 当前验收边界

Native 正式启动 0 次，余 1 次。R56 正式 14／20 与原 R47 正式 28／54 均未运行，R1–R8 正式批准值为空。正式结果用于估计总体故障、时延或较大规模行为前，还需要各自的完整同次回证和相应实验设计。 [冻结截面账本所指的验收记录](../G2_V1003_PARTIAL_ACCEPTANCE_V1.json)
