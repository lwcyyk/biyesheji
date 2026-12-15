# CC02 真实批准来源回核

已从 Codex 桌面会话中独立取回 V3 的原用户消息。两条答复的问项和文本与工程状态及运行回执一致。现有路径能够证明 V3 的历史决定，尚未形成两案正式 Grant 和执行批准的受信运行时接口。 [集中审批包](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/HUMAN_APPROVAL_BUNDLE.json) · [V3 实际回执](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RETAINED_PROFILE_SCOPED_WRITER_V3_HOST_EXECUTION.json)

## 1. 独立读取和交叉核对

用只读桌面会话工具 `read_thread` 查找现有证据。实际记录为 `userMessage`。定位为会话 `01a199ca-5704-78e0-afe1-96435604bbd3`、轮次 `01a1f193-bfa8-7c12-9ca3-6a4c99268945`、消息 `01a1f19f-216e-7161-9e0f-f40bb6d96626`。原消息文本长度 642 字符，UTF-8 为 **988 字节**，SHA-256 为 `7730c4ecdc6ec2238517cb929e7457a09383e773386d56f252513fd3e8e9f41b`。该散列覆盖工具返回的原用户文本，包括消息包装和换行。它与审批包中规范化作用域散列使用不同的输入。此处未复制线程页面或无关消息。 [对应的工程状态](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/GOAL_STATE.json)

- 问项 0 的问题包含 V3 原审签摘要，实际答复是“批准按摘要执行一次 V3 合成复测”。问项 1 在同一问项组中明确引用“同一审签摘要”，实际答复是“确认本次 V3 合成样本目录职责”。核对两者的问项组相同、序号各自为 0 和 1，两条都来自上述实际用户消息。运行回执中的两个问项与该消息吻合。 [原审签范围](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SCOPED_WRITER_V3_EXACT_EXECUTION_REVIEW.md) · [实际回执](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RETAINED_PROFILE_SCOPED_WRITER_V3_HOST_EXECUTION.json)
- 冻结 V3 审签包的真实批准事件数组为空，决策仍记 `UNDECIDED`。单独复算其 `target` 的 canonical JSON，得到已记录的作用域摘要 `0ad4b90179550bb5bfceee9a927a4559b10652c04d1e6f33d1e4f723d61acbd2`。相同待批范围可以收到批准或拒绝，二者不会改变事先冻结的作用域摘要。由此可知，`scope_sha256` 只能绑定待批范围，实际回复还需从独立权源取得。 [冻结包和待决字段](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RETAINED_PROFILE_SCOPED_WRITER_V3_APPROVAL_BUNDLE.json:5)
- V3 宿主校验活动来源锁、问项形状和由既定占位符绑定的执行源码。该宿主没有直接向桌面消息权源查询真实答复。历史 V3 的证据由受信操作者实际收到回复并绑定后执行，以及本轮独立回核共同支持。新接线仍须证明是谁从正式权源取得、验证和持久关联该回复。 [V3 宿主前置校验](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RETAINED_PROFILE_SCOPED_WRITER_V3_EXECUTION_SOURCE.py.txt:70)

正式 `CC02_BOOTSTRAP_GRANT` 当前为 `UNDECIDED/NOT_RUN`，应继续按两案分别核对实际用途授权及执行决定。V3 的用户消息和当前范围只证明它自己的授权用途。 [正式事项状态](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/HUMAN_APPROVAL_BUNDLE.json) · [阶段权源合同](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r64/R64_CC02_BOOTSTRAP_GRANT_DRAFT.md)

## 2. 稳定定位与费用

如果同一会话标识由已核的共用范围给出，两项决定分别用 `(turn_id, item_id)` 定位。按两个字段 `grant`、`launch` 各保存一个二元列表，每个 ID 为 36 个 ASCII 字符，紧凑 canonical JSON 加 LF 共 **179 字节**。字段分别关联两条决定。两条历史 V3 答复在同一消息，验证时仍用各自的问项及精确范围区分。正式两案可以使用不同的消息定位。再把会话 ID 写入每案对象会增加 51 字节，达到 **230 字节**。 [前一轮的 216 字节空间](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_EARLY_SCOPE_RECONSTRUCTION.md:29)

| 计费条件 | 在 3,880 字节预留上新增 | 合计 |
|---|---:|---:|
| 共用范围固定会话 ID，且只须新增两项稳定逻辑定位 | 179 | 4,059 字节，余 37 |
| 两项定位另带会话 ID | 230 | 4,110 字节，超 14 |
| 原用户消息也须作为每案 M 内容保留，采用 V3 历史消息作尺度对照 | 至少 988，未计定位 | 至少 4,868 字节 |

第一行的剩余空间仅适用于正式原件继续由合格权源保存、能受信取回并且已有费用归属已明确的条件。原件的 UTF-8、查找、校验和任一新增每案索引仍按合同计费。表中 V3 消息的宽度只用于评估已有表示，未推定两案未来答复的宽度。把待批范围和决定的两个摘要并排保存，也无法替代经核定的原件来源。 [CC01 每案聚合口径](D:/毕业设计/research_g2_dsat_implementation/2026-11-17_r60/R60_MINIMAL_PATCH_OR_CONTRACT_REQUEST.json:62)

## 3. 分页回核及缺口

桌面接口按历史轮次分页，未发现可按稳定消息 ID 直取这一记录的现有桌面工具。在实际回核中，从头取 10 个轮次的工具响应文本为 **239,088 UTF-8 字节**，其中含目标用户消息。另一路先取四轮，实际 83,753 字节，再使用工具返回的 130 字节游标取一轮，实际 44,467 字节，再次取回同一用户消息，两页共 **128,220 字节**。这两组数只计工具响应文本，不代表 Windows 物理 I/O 或正式的 R2 上界。两路径的目标消息 ID、原用户文本和两条答复一致。

固定页数的从头查找只覆盖有限的新近轮次。如果旧决定之后追加足量普通轮次，目标会移出固定页数。保留一个本轮观察到的游标作为每案额外材料时，179 加 130 已达 309，自身超过 216 字节。该游标当前测试可用，尚缺独立长期有效性与待验证进程可用性证明。此前纸面预算不应假定桌面插件在正式 P 内可用或默认提供固定延迟。

下一项核对已有受信外层能否沿用核定的原件持有与接收路径，在发起前稳定提供两份真实决定原件和各自可核的消息来源。由受信外层保管或导入时，先锁定来源、读取、保留和失效恢复，再以 37 字节剩余容量核算每案新增内容。若须复制宽于余量的原件或依赖无界分页，当前 4,059 字节布局尚无完整证书。正式共同范围、R1–R8 和原件恢复仍待验收。本轮只读取审批元数据与已有会话证据。
