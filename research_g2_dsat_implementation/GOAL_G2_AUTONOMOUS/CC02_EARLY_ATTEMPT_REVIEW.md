# CC02 两案早拒绝的对象绑定、接线范围与容量审查

本报告冻结两案的纸面范围及成本。前一轮已有 V3 单件保管证据和四角色时序结论。本轮核定两案的原件定位、派生源文件边界和计费，并发现旧回执布局在保留全部交接帧及终结记录时缺少 4,096 字节容量证书。正式 Grant、源码实施与执行尚待授权和资格核验。 [上一轮的阶段边界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FORMAL_INPUT_AND_STAGE_BOUNDARY.md)

## 对象与权源

| 案例 | 已封存的源选择 | 源卷号与 File ID | 新发布槽 |
|---|---|---|---|
| A | `seed/CASE_A.json`，7 字节，SHA-256 `e313adcae40818c4a48a6f5a32c7ab937365ffb0962282a5bf1a629f8d456b63` | `ea66413a6641093133451b00000002000000000000000000` | `published/<attempt_A>/policy.json` |
| B | `seed/CASE_B.json`，7 字节，SHA-256 `9d80fd5b8b1e66e0eb1a8f15644749bbdcb6304691b9d3de20aa4010cdac2bc1` | `ea66413a6641093134451b00000002000000000000000000` | `published/<attempt_B>/policy.json` |

源根为已准备的 `CC02_EARLY_PRE_WRITER_V1`，表中身份来自封存回执，本轮未读取种子。发布根为已验 `CC02_EARLY_ARCHIVE_V1/published`，卷号和目录 File ID 联合标识 `ea66413a66410931ec4d1b00000002000000000000000000`。消费根为同一归档域的 `authority`，联合标识 `ea66413a66410931ed4d1b00000002000000000000000000`。未来发起时须重新核同一根和实物，源对象与 Archive 对象分别保留 File ID。表中的 A、B 没有签发为 Attempt，也不把现有样本改名。 [已封存物理绑定](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/HUMAN_APPROVAL_BUNDLE.json:736)

每案需独立绑定实际签发者、实际保管方、受信发布与恢复方、受信发起方、受限 P、确切源码及同一时钟域有效期。候选保管写端复用已留存 AppContainer，每次只负责一个源只读句柄和一个暂存写句柄。受限 P 在其后启动，只有已发布 Policy 的只读句柄及四个控制、回证和诊断端点。写入方确认退出、发布和回读后才允许消费启动资格。普通目录所有者在既有观察中具备根控制权，该事实可支撑受信主体候选。实际两个 Grant 的用途、范围与目录职责仍须取得真实决定。V3 单次运行的职责和额度只覆盖该次样本。 [候选主体和权源](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/HUMAN_APPROVAL_BUNDLE.json:800) · [V3 已消费回执](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SCOPED_WRITER_V3_ACTUAL_DECISION.md)

## 最小源边界与验收

- 派生测试驱动拟为 `D:\毕业设计\auth-lifecycle\tests\test_cc02_pre_writer_recovery_driver.py`。基线冻结为 R62 SHA-256 `bdfcd8a6ff0a66536aa6640aa588ed638e3174939c2c91ed5667ce65da2d3d73`。允许范围为 `parser`、`admit` 和一个只读交接辅助函数。该入口仅在首次读 Policy 处接管经核只读句柄，在原解析前同步核对实际读取并关闭句柄，随后使用原解析与资源行数逻辑。任何意外越过两案共同的 `RESOURCE_LIMIT_NOT_APPROVED` 终点的轨迹，在 Approval 之前停止。普通入口、原始读取守卫、异常载荷和通用准入仍依据旧合同。 [基线和候选源范围](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/STATIC_EVIDENCE.json:5551)
- 外层拟为 `D:\毕业设计\auth-lifecycle\scripts\run_cc02_pre_writer_recovery.py`，负责实际授权、对象及额度预检、归档、排他消费、挂起进程及句柄核验、读回和完整终结证据。早拒绝使用已封存的 D 盘准备运行包，实际解释器和加载来源仍须核验。授权在读源前检查，耗尽、撤销、物理身份错配或已存在消费记录均停止。保留源路径的重解析与根约束，通过已持有的稳定只读柄证明实际 P 的读取对象。 [R63 原始归档和准入](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r63/R63_CC02_QUALIFICATION_AND_RECOVERY_PROOF.json:289) · [准备运行包证据](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_EARLY_RUNTIME_TOKEN_ACCESS_RETEST_RESULT.json)
- A、B 各具有一份独立执行批准、已占用 Attempt 和独立 P 终点。两案例顺序执行，每案计划至多一个保管写端和一个实际 P，没有自动重跑。可信外层的进程数随最终来源合同另计。无可交付 Approval 路径或正文句柄。三条应用帧完整保留，读回 EOF 早于许可，P 核验许可 EOF 后才解析。stdout/stderr、进程实际退出和消费留存分别核定。两案均须返回原先封存的确切原字节并与各自 P 的实际读取相符。只有 Commit 或已发许可时，结论仍取决于实际读回、解析和终结的独立证据。 [独立端点的已测语义](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_CC02_HANDOFF_CHANNEL_CLOSURE.json)

## 交接元数据完整计费

按 CC01 原文，M 聚合每案的授权、Manifest、引用、Commit 和 Handoff 内容。三条原始帧在本案充当 Handoff 和读取源证据，保存在外部文件时仍纳入 M 的保守计费。独立诊断正文同时继续承担其全局、写入与占用费用。以冻结的 canonical JSON 和每帧 4 字节头复算，各自上界为 841、507、251，共 1,599。若每个接收方向另读最多一个 EOF 哨兵，实际观察前缀的合计上界为 1,601。两字节是观察额度，不能限制违规方此前的累计输出。 [CC01 原文](D:/毕业设计/research_g2_dsat_implementation/2026-11-17_r60/R60_MINIMAL_PATCH_OR_CONTRACT_REQUEST.json:62) · [冻结帧和读界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/STATIC_EVIDENCE.json:5567)

| 布局和前提 | 每案 M 预留 | 对 4,096 的结果 |
|---|---:|---|
| 现有早拒绝 7 类记录，加完整三帧和两哨兵 | 2,832 + 1,601 = 4,433 | 超 337 |
| 只给 Policy 权限的候选 Grant，其余记录都保留，加三帧和两哨兵 | 2,608 + 1,601 = 4,209 | 超 113 |
| 上行顺利且另证没有终结失败回执，无尾随字节 | 2,608 − 271 + 1,599 = 3,936 | 剩 160，仅此分支 |
| 同一可信解析许可承载读取证明、保留一个失败回执和两哨兵 | 2,608 − 284 + 1,601 = 3,925 | 剩 171，条件预算 |

第二行把已选 Policy 路径维持为 16 字节，把 Grant 中仅为宽度预留的 Approval 路径改为 JSON `null`、权限固定 `POLICY_ONLY`、原件上限固定 7 字节，Grant 定长宽度从 890 降为 666。此为待审的 Policy-only 子合同。R63 的原候选路径域只接受 1 至 192 字节，因此空值须明确审定，不能静默作为原路径接收。以上是冻结尺寸预留和条件上界。未证明 4,209 字节能在一个获批准的实际轨迹中达到。仅通过第三行不能覆盖完整许可发出后 P 失败或终点不明的路径。 [R63 记录模板和路径域](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r63/R63_CC02_QUALIFICATION_AND_RECOVERY_PROOF.json:461)

末行使用同一可信决定的逻辑证明，尚未替换 R63 持久记录合同。若受信外层在核实真实读取、P 身份、对象、原字节和回证通道 EOF 后，先排他持久提交完整原字节的 `ALLOW_PARSE`，再发给 P，则该受保护记录的 `read_frame_sha256` 绑定中间读回帧。逐字节复核三帧后，原 `read_ack_v1` 的 Attempt、POLICY、启动回执摘要、Commit 摘要和获准门可唯一重建。此处用的可信事实是外层的耐久决定及其下发前核验条件。子端自报、未确认短写或已接受的前缀不能替代该决定。许可记录只证明读取已获核验和解析获准，实际收到许可、解析及退出仍按独立回证判定。无法核定持久许可时，保留已知事实和原证据，合格引用及终点视事实登记 INCOMPLETE 或 UNKNOWN。若必须独立保存原 284 字节读取回执，末行节省不成立。完整读取事实和独立终结状态都须通过新布局验收。 [原回执定义与恢复等价](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r63/R63_CC02_QUALIFICATION_AND_RECOVERY_PROOF.json:617)

这 171 字节是所有额外每案授权、索引、封套和未合计记录的总余量。对现有受保护消费记录之外的两种候选授权表示进行了精确计量。一个紧凑批准对象含 `scope_sha256`、`approved:true`、`runs:1`、`automatic_reruns:0`，采用 64 个十六进制字符表示摘要，紧凑 canonical JSON 及末尾 LF 共 **130 字节**。另存带 32 字符 `attempt_id` 的撤销对象为 **65 字节**。两者放入 M 后得 **4,120 字节**，超限 24。即使批准和撤销从未同时有效，两份历史仍可同时保留。

若撤销只在精确绑定的受保护 Attempt 槽内追加 `{"revoked":true}` 加 LF，槽本身经根与 Attempt 身份核实，并由受信发布者排他创建，则该固定内容为 **17 字节**。它与 130 字节批准对象合计 **4,072 字节**，剩 **24 字节**。这个计算只在完整审签范围可从已锁定的共同合同和当前已计费记录确定性重建、且实际用户决定由已核定的发布身份绑定时成立。若新增实际签名、审批证据、完整范围副本、索引或包装，计其真实字节；摘要或 `approved:true` 本身不构成审签。撤销检查须覆盖读取与发起的授权点，早期已有复核、时钟域和留存责任继续适用。对槽物理身份、原子发布或时间未知的情形，拒绝继续。此处仅是成熟通用方法的条件性容量路径，没有把尚未取得的权源、实现或资源资格登记为可用。 [已验证目录身份和访问边界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_EARLY_ARCHIVE_NAMESPACE_PREPARATION_RESULT.json) · [R64 有效期与撤销规则](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r64/R64_CC02_BOOTSTRAP_GRANT_DRAFT.md)

## 运行计费和下一项

按既有单案调度，准备运行包的显式正文请求 10,234,341、A 侧已证限定读量 11,349、交接流及一次回读 3,202、P 首读最多 8 字节。具名小计 **10,248,900 字节／案**，两案分别计算为 **20,497,800 字节**。该预算列采用旧 A 侧上界，提前保留量可复用为保守项。完整首读哨兵、额外失败前缀、文件和句柄计数、实际加载、进程收尾、诊断全文与时限还须纳入实际 R1–R8 证据。当前 R1–R8 批准值仍全部为 null。 [旧 A 侧读账](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/EXECUTION_LOG.md:594) · [实际运行包请求](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_EARLY_RUNTIME_TOKEN_ACCESS_RETEST_RESULT.json)

| 实际审签范围字段 | 可使用的已有表示与验证条件 | 当前缺口 |
|---|---|---|
| Attempt、原件及获准动作 | 使用 Grant 对应 Attempt 及 Manifest/Commit 的源、目标物理 ID 和摘要，以独立消费槽固定一次发起 | 实际 Grant、Commit 及消费均无运行证据 |
| 签发者、保管方、发起方和 P | Grant 的角色标识及已核目录根，结合受保护共同合同中的标识到实际 SID、程序和职责映射 | 实际权源和派生源码待冻结，旧 V3 职责仅覆盖其样本 |
| 有效期与撤销 | Grant 的起止数值，绑定签发时的确切时钟域及既有受保护 Attempt 槽 | 无可复用的实际时钟域绑定和实际撤销触发记录 |
| 源码、运行时及命令 | Grant 或共同合同固定源摘要、解释器和预期启动参数规则。进程出生后按实际身份、参数与继承柄独立核对 | 目标源文件尚无，运行时只有合成资格 |
| R1–R8、完整退出证据和追加次数 | 共同合同固定有量值的版本，每次批准对象绑定该版本和实际序列限制，两案分别判定 | 八项批准量全部为 null，完整退出预算待证 |

如果某项实际审签数据依赖未留存的可变输入，启动方仅凭紧凑批准对象无法完成原授权条件核验。应在不改动实际权限的前提下保留该数据及其来源，并计入真实新增字节。一个额外 64 字符摘要即超过 24 字节余量，所以需要复用已经保留的绑定关系，或重新核算容量。摘要承诺的对象仍须在复核时可得到。下一项应固定两案共同合同的确切内容及引用方式，对表中每个字段实际完成重建与计费，随后才能形成可表决的最小源范围。两个拟新增源文件均未创建，本轮未读取种子、生成 Grant 或启动复测。 [R64 授权条件](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r64/R64_NEXT_AUTHORIZATION_REQUEST.json)
