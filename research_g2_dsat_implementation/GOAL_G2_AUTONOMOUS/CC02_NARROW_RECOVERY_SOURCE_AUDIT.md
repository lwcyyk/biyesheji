# CC02 故障恢复的窄来源清单与读取费用

在逐案 32 MiB 的旧具名 R2 模型中，另读入口活动整锁并核验保管、Handoff 已消费会超出 **393,733 字节**。八份定点来源全文连同单案清单可将这部分请求压到 **396,633 字节**，余 **23,142 字节**。准备记录中的当案条目实际只占 **1,260 字节**。在正式权源独立认证该条目、且恢复只依赖它承担种子准备事实的条件下，可将请求压到 **143,949 字节**，余 **275,826 字节**。两种小计均留有实际权源和执行费用待计。 [原逐案底账](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_PER_ATTEMPT_RESOURCE_LEDGER.md) · [当案记录请求量](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_LOST_LAUNCH_ACK_RECOVERY_PREFIX.md) · [可复算清单](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_NARROW_RECOVERY_SOURCE_REFERENCES.json)

## 历史材料与当案复核

以下八项是定点全文复核模型的读取集合。其长度和 SHA-256 逐项匹配本轮入口活动锁。它们提供历史版本、预期物理对象和控制语义。源根固定为研究目录，清单中的相对路径与用途同时绑定。实际恢复应选中该案的唯一 Attempt、Policy 槽以及对应根，按当前授权检查实际物理身份。

| 历史材料 | 完整正文请求，含一个哨兵 | 本次可引用的事实 |
|---|---:|---|
| R60 冻结合同 | 13,627 | 原样保全及 CC01 的 S/C/M 限定。 [合同](D:/毕业设计/research_g2_dsat_implementation/2026-11-17_r60/R60_MINIMAL_PATCH_OR_CONTRACT_REQUEST.json) |
| R61 CC01 决定 | 8,793 | 确认该 Profile 的实际历史批准及其权限边界。 [历史决定](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r61/R61_CC01_DECISION_RECORD.json) |
| R63 恢复合同 | 40,110 | 原件、Manifest、Commit、一次 Handoff、实际 P 读取和完整结案的判断条件。 [恢复证明](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r63/R63_CC02_QUALIFICATION_AND_RECOVERY_PROOF.json:280) |
| R64 Grant 草案 | 6,520 | 角色、有效期、撤销、恢复与清理权的前提。 [Grant 草案](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r64/R64_CC02_BOOTSTRAP_GRANT_DRAFT.md) |
| 两案角色绑定请求 | 9,175 | 两个拟选对象的身份及待决职责。 [角色请求](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FORMAL_ROLE_BINDING_REQUEST_V1.md) |
| 准备记录 | 254,084 | 当案种子的原创建、关闭、身份、ACL、回读摘要。该准备事实集中在一个记录内。 [准备记录](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_EARLY_PREPARATION_RESULT.json) |
| Archive 准备回证 | 24,698 | 已测四处保护目录、物理身份及历史权限对照。 [Archive 回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_EARLY_ARCHIVE_NAMESPACE_PREPARATION_RESULT.json) |
| 受限运行时令牌回证 | 35,220 | 旧 AppContainer 实际令牌及其对已准备对象的 107 项访问结果。 [令牌回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_EARLY_RUNTIME_TOKEN_ACCESS_RETEST_RESULT.json) |
| 合计 | **392,227** | 历史控制文件回读。原有运行包、编译与实际加载分别计费。 |

**恢复时仍需的证据。** 保管恢复须核当前有权读回原件的主体、源及策略版本、有效时间/撤销、已确认的真实 Grant、Manifest、Commit 和归档对象。归档读回核对本案卷、File ID、长度、完整字节与摘要。原 Grant 的时效或撤销状态不明时，当前恢复权限须由独立权源证明，且原 Commit 的旧 Grant 绑定继续保留。报告「已消费」还要求获准的独立启动决定与真实耐久 Handoff 绑到同一 Attempt 和该 Commit。缺少这些事实时消费状态保持 UNKNOWN，禁止重复启动。没有实际启动回执时，P 的出生、使用及最终拒绝仍是 UNKNOWN。Approval 的原阶段门独立，预期早拒绝保持 UNREAD。 [合同原顺序](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r63/R63_CC02_QUALIFICATION_AND_RECOVERY_PROOF.json:289) · [旧 Grant 的时效与恢复](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_CLOCK_AND_COMMIT_RECOVERY.md)

**权源和来源连续性。** 一份未经独立认证的表可以保留入口整锁的真实 SHA 字符串，却换掉任一案标签、路径或文件摘要。这个操作无需产生 SHA-256 碰撞。连续在场的合格观察者可在先前已核的正文和本案物证仍受保护、且原验收认可保留的范围内复用既有判断，其前置读量和持有成本照计。独立恢复则需要由获准发布者从确证的旧材料冻结表的完整字节或摘要，并独立绑定其根、案、用途和版本。涉及字节区间时，还须核定对象、确切偏移、长度、区间摘要及其用途。桌面日志可定位历史答复，正式授权仍需真实发布者和实际用户决定。当前没有正式的 Grant、Manifest、Commit、Handoff、派生 S/P、当案用户决定、恢复权源、实时钟和撤销见证或受信清单锚。两案角色职责仍待确认。 [权源及定位边界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_DESKTOP_ACTUAL_ORIGIN_AND_LOCATOR_BOUNDARY.md) · [派生来源与实际加载](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_ROLE_SOURCE_CONTINUITY.md)

## 两种计费和实际区间

全文方案的单案研究清单按 ASCII 紧凑 JSON 排序并加 LF，大小 **2,691 字节**，请求 **2,692**。区间方案另纳入区间三元组，单案清单 **2,831 字节**，请求 **2,832**。交付 JSON 是研究说明及两个清单样本的容器，运行计费只对应按指定序列化得到的单案清单。所有待签及待运行字段为空。

从已匹配整锁 pin 的准备记录中定位完整对象，再在同一只读、无缓冲句柄作两次有限读，实际请求和返回各为 1,260 字节，并以句柄前后文件属性及 SHA 检查读回。该文件是旧准备回证，两份种子及历史副本的正文均未读取。离线定位需要先读全文。运行中若无法提前从受信权源取得区间，全文定位照计。

| 旧准备回证内的记录 | 从零开始的字节偏移 | 长度 | 区间 SHA-256 |
|---|---:|---:|---|
| CASE_A | 250,162 | 1,260 | `1968407f498d4a8e00e88d428b3b541989dfe51c54c71f07c884f2789d03c65b` |
| CASE_B | 251,430 | 1,260 | `0c50620bb926913338acd9dfce0c8444f90a2609dea4f4e6d44381d2b92cfe49` |

区间包含完整的当案创建结果记录，包括相对路径、记录阶段、物理身份、创建及最终 ACL、写入返回、写端关闭和该对象的 SHA。R2 区间请求为 **1,260**，按受信边界请求固定长度，并校验完整返回和对象身份。该区间只承担当案种子历史准备事实。需要独立复核整个准备包、源清单或其他对象时，所缺的材料须回到实际账。旧完整准备清单另需 **182,657 字节**。若在全文方案「保管与消费」分支再加这笔费用，超额 **159,515 字节**。这项对照只算尚未在原计划支付的读取。 [原 V3 十项控制读取与来源账](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SOURCE_CONTROL_READ_BUDGET.md)

基数为 **33,134,657**，余 **419,775**。这里对恢复多付的读全部加计，避免用可能重叠的旧预留先行抵扣。追加总数含清单、该方案的历史控制输入和当案具名记录。实际 Grant/Manifest/Commit/Handoff 只按原纸面宽度预留。剩余还要覆盖其权限原文及查验、信任锚、实证时钟和撤销、恢复执行源及其加载、保护句柄和失败收尾。

| 当案结果需要读回的记录 | 具名恢复请求 | 全文方案追加／余量 | 区间方案追加／余量 |
|---|---:|---:|---:|
| Grant、Manifest、Commit、7 字节归档原件 | 1,332 | 396,251／23,524 | 143,567／276,208 |
| 以上加 Handoff | 1,714 | 396,633／23,142 | 143,949／275,826 |
| 以上加已有的具名失败回执 | 1,986 | 396,905／22,870 | 144,221／275,554 |

区间方案历史回读合计 `392227−254084+1260=139403`。额外全文回读原 R62 脚本 **72,803 字节**时，全文方案的保管与消费分支超 **49,661 字节**。这个数只说明原脚本额外回读的大小影响，实际派生 S/P 的字节数和复核方式仍须按真计量。入口活动整锁 **811,793 字节**，SHA-256 为 `0c7b01769f6ae25e1b3ec937705a3e9d8a9873f9b89fad09734ad6792e7a69a1`。以一次全文加哨兵的读取方式，该项超 **392,019 字节**，再加 1,714 则超 **393,733 字节**。三种账都只评估同案追加读，已经支付过或换成新签发源的费用须在真正调度中逐项举证。 [冻结原脚本](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py) · [同案失败前缀](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_LOST_LAUNCH_ACK_RECOVERY_PREFIX.md)

## CC01 容量与当前边界

若把 **2,831 字节**的区间清单完整存成单案新增 M 元数据，连具名最短已消费前缀 **1,990** 都达到 **4,821**，超 **725**。至 3,880 的完整具名前缀则达 **6,711**，超 **2,615**。全文清单在同一最短前缀中也超 **585**。合格的共用控制材料须有独立范围并保留确切引用，依法归属于该案的原件、引用、批准及封装仍计入 M、读写账与共存峰值，不能通过改放目录换取份额。完整分支 216 字节余额维持原口径。 [CC01 原冻结合同](D:/毕业设计/research_g2_dsat_implementation/2026-11-17_r60/R60_MINIMAL_PATCH_OR_CONTRACT_REQUEST.json) · [M 前缀及失败保留](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_LOST_LAUNCH_ACK_RECOVERY_PREFIX.md)

`CC02_NARROW_RECOVERY_SOURCE_READS_PRICED_AUTHENTICATED_ISSUER_PENDING`。入口 `authority` 与 `published` 目录各 0 项。研究清单未签，由本轮活动来源锁仅绑定为研究证据。本轮未发放授权、读取两案原件或正式 Approval、修改工程、创建 Attempt 或运行目标。正式恢复、Native Job 及定向回归均为 NOT_RUN。下一项沿用现有角色审签，将候选 S 的真实接收与发布身份、定点材料的认证范围、当前恢复权限及其额外费用绑定到同一审核对象。角色确认本身只提供被确认的身份及职责。 [现有角色审签](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FORMAL_ROLE_BINDING_REQUEST_V1.md)
