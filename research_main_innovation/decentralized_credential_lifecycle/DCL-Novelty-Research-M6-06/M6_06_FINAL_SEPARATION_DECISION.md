# M6-06 分离裁决

2026-11-18，Asia/Shanghai。**真实双应用提交、截止准入拒绝、重启读回及实验信任链已取证，整体严格分离为 SEPARATION_UNRESOLVED。** 对已执行且仅由成熟组件构成的顺序调用，G* 可等成本模拟，限此范围为 COVERED_BY_G。原候选状态保持，严格分离实例为 0，实施门保持 CLOSED。 [双应用证据](M6_06_DUAL_APP_EVIDENCE.md) · [冷启动边界](M6_06_COLD_START_TRUST.md)

## I_AB 的实测与模型范围

两独立业务存储使用同一隔离实验根、相同输入能力和单一网关，故障域在同机范围。以下给出实际输入投影与对照计划。完整、已取得资格的 I_AB 仍受原生签名清单验收和全部计费绑定限制。

| 场景 | 证据分类 |
| --- | --- |
| 双方成功，A 后接 B | 实测。同一个 lineage 有两处原生成功和相互关联的引用。 |
| B 后接 A | 未执行，模型场景。固定版本引用能否在 A 发布之前安全完成需额外合同。 |
| A 成功、B 首次尝试过期 | 实测。A 持久写保留，B 网关拒绝且引用未变。 |
| B 成功、A 首次尝试过期 | 未执行，模型场景。不可根据前一条推导反向保证。 |
| A 离线、B 继续读取 | 实测。进程停止状态、另一方 200 与恢复明确区分。 |
| B 离线、A 继续读取 | 实测。对侧仍可读到实际 KV 版本。 |
| 根不可用 | 实测于被隔离的验签上下文。未提供根时 CMS 验签失败。远程权威故障为模型场景。 |
| 空缓存、坏签名、旧代 | 实测的离线 OpenSSL 进程和实际应用容器客户端 TLS 验证，作用域与业务主进程验签分开。 |
| 重复请求 | 实测，两种旧前置条件被拒，业务状态保持。 |
| 恢复后证据 | 实测，两个服务的可复核业务状态在重启及 TLS 轮换后保留。 |

## 唯一主指标、反驳和必要边界

CROSS_DOMAIN_DURABLE_COMMIT_COUNT 的本次原生业务组成量获得以下观察。测量窗口中，OpenBao Raft 已提交和已应用 index 均推进 1，Gitea 目标 Git 分支新增 1 个 commit。正常请求在两处独立业务存储完成可读目标变化。未取得跨域协调全过程以及全部有关数据库／审计事务的计数合同和日志，完整主指标仍为 UNKNOWN。两项原生观察不能填补该未知项。 [计数原件](lab/evidence/dual-app/native-count-control/RESULT.json)

对已实测的成功输入，如果双方必须从旧状态产生指定 A 新版本和 B 新引用，且只能通过相同原生写接口，任何正确策略都须至少跨过两处业务存储的提交边界。普通持久工作流可按相同因果顺序执行：先用同一 CAS 写 A，再将真实 request ID 与版本放入同一 Gitea 更新，并用同一文件 SHA 预条件约束重试。G* 允许该工作流使用同一网关、信任根和证据。它可复制观测到的 native 请求序列、部署接口和确认动作。固定相同输入和故障前缀，两边向相同存储施加相同调用，因此在所观察的纯业务路径上可等成本。这个反构造排除该成熟组合在该路径上的严格优势，未建立对完整故障族或未实现新机制的全策略必要下界。

反方检查覆盖三个可能影响结论的事实。第一，同一业务提交可能伴随多个内部持久事件，不能用 API 成功状态上界其总量。第二，网关截止只阻止晚到请求进入上游，不能清除已入队的原生效果。第三，两个应用共用宿主和实验根，而业务主进程的 CMS 互验仍待证。这些限制均应对双方相同。 [混合结果原件](lab/evidence/dual-app/additional-cases/RESULT.json) · [冷启动范围](M6_06_COLD_START_TRUST.md)

## 直接近邻及阶段结论

AID-Guard 的精确请求绑定、终态化和迟到 fence 对照；EffectBound 的授权 twin、外部效果前沿与受限 Kafka 原型；Kintsugi 的门限恢复和已明示的 DHT 完整性边界，均与前轮固定原文范围一致。事务 outbox、独立日志和 BFT 亦可为 G* 使用。现有网关及调用次序没有提供不同的可证伪独有能力。SecureVault 继续只按上轮已取得摘要处理，未据全文缺口得出优先权。外部同行复核为 0。 [AID-Guard](https://arxiv.org/html/2608.21159v1) · [EffectBound](https://arxiv.org/html/2609.02866v1) · [Kintsugi](https://api.repository.cam.ac.uk/server/api/core/bitstreams/bc37adab-7a49-41f7-b006-9d01e0eb7b49/content) · [M6-04 文献范围](../DCL-Novelty-Research-M6-04/M6_04_FINAL_SEPARATION_DECISION.md)

按完整目标口径未授予 M6_06_EXPERIMENT_COMPLETE 或 ARCHITECTURAL_NOVELTY_CANDIDATE_VERIFIED。剩余范围是两业务主进程的原生签名清单验收、完整跨域计费和依赖这些条件的新机制分离。成熟标准工具的独立冷启动证明已保留。本轮实施门关闭，无 DCL 候选实现和正式模型运行。继续探索若要求修改应用业务代码、加入新安全机制或扩大部署域，须遵循原独立授权程序。 [证据清单](M6_06_EVIDENCE_MANIFEST.json)


---

## 补充裁决｜有原件的输入子族及严格差分

已重建实验子族 `I_AB^lab`。一个实例由原生 A/B 请求、顺序、共用截止时间、信任初始化条件、故障或重放动作、可见持久状态组成。索引绑定 11 类实验轨迹或组成证据，两种反向顺序已实际执行，按**预先引用未来版本的负例**归档。各应用的 SHA、请求 ID、响应、过期、单进程离线、恢复、空缓存与启用信任后的验签结果可回读。远程独立权威断连、提交时原生认证截止，以及绑定未来真实原生请求 ID 的 B 先提交，仍属于纸面条件。两个存储边界共享宿主和管理员，完整正式 `I_AB` 的适格条件仍未齐全。 [实验子族索引](lab/evidence/I_AB_LAB_SCOPE.json) · [双应用取证](M6_06_DUAL_APP_EVIDENCE.md) · [冷启动取证](M6_06_COLD_START_TRUST.md)

### 固定原生接口的反例

对输入 B 先保存 A 路径和预计版本 2，B 实际成功后可由独立读者观察到该引用，而 A 对该版本返回 404。若 A 第一次提交在入口截止后到达，网关拒绝且 A 仍是 v1，已持久化的 B 引用依然可读。该具体前缀违反“任何时刻公开的目标引用均有对应真实版本”。对较强的真实请求绑定，合法 B 发布要求 A 已完成并实际生成可验证请求 ID，先 B 后首次 A 在现有接口下缺少该先决信息。固定接口与原件要求下，该次序为 `MODEL_BLOCKED`。提前猜测版本和事后填充 ID 都无法认证原先发布的同一条 B 记录。 [计量与反例原件](M6_06_DUAL_APP_EVIDENCE.md)

### 指标与强基线反驳

设 `μ` 为共同合同下、归因至同一 lineage 的跨域持久提交数。两处指定业务对象都须改变的 A→B 成功实例要求至少跨过两个原生存储提交边界。实测 Raft 已提交和已应用索引各推进 1，Git 分支新增 1 个提交。SQLite 另读到同一提交的分支与活动数据，内部事务合并、异步提交和独立协调仍无可核验全账，因此完整 `μ=UNKNOWN`。准备夹具、静态角色登记和验签对照有不同目的及 lineage。

对于已执行的成熟顺序 P，G* 可以选择同一 CAS、同一 A 确认、同一 B 文件 SHA 预条件、同一签名材料及读回，把每次调用在相同故障前缀下送入相同原生服务。将外生故障、负载与原生非确定性固定为同一轨迹时，P 与此 G* 策略产生相同的已归因事件。由此 `μ(G* 在该输入的最优策略) ≤ μ(P)`。即使后续补齐内部计量，此等轨迹构造仍排除该成熟组合的严格正差距。若合同额外要求跨故障恢复、跨管理域或启动时可信新鲜度，两方必须共同承担相应前提与代价，现有实验不为任一方补出全策略下界。 [原生审计关联](lab/evidence/dual-app/native-count-control/AUDIT_BINDING.json) · [SQLite 证据](lab/evidence/dual-app/native-count-control/10-gitea-sqlite-readback.json)

直接近邻的约束仍适用。AID-Guard 的请求绑定、终态化、迟到屏障依赖明确 Provider 语义，NGINX 入站拒绝未达到该提交合同。EffectBound 的权限与可见效果观测边界以及 Kafka 原型支持条件分析。TUF 将当前可信根版本与签名有效性分开处理。三者均可提供给 G*。复核未向外部同行发起。 [AID-Guard](https://arxiv.org/html/2608.21159v1) · [EffectBound](https://arxiv.org/html/2609.02866v1) · [TUF](https://theupdateframework.github.io/specification/latest/)

**最终裁决**。隔离实验取得两处真实业务提交、原始晚到拒绝、重启持久状态、可重建共同 lineage、原生验签和双向前缀证据。原候选与已执行的顺序组合均为 `COVERED_BY_G`，更强合同的比较仍为 `SEPARATION_UNRESOLVED`。业务启动直接验证根签清单及新鲜度、跨管理域故障与完整计费仍缺共同证据，`M6_06_EXPERIMENT_COMPLETE` 和 `ARCHITECTURAL_NOVELTY_CANDIDATE_VERIFIED` 均未授予。严格正差距未取得，`STRICT_SEPARATION_INSTANCES=0`、`IMPLEMENTATION_GATE=CLOSED`。本次证据不满足候选实施申请的入场条件。 [交付清单](M6_06_EVIDENCE_MANIFEST.json)


---

## 补充实测裁决｜发布端故障与提交截止

实测子族索引由 11 类扩展为 14 类。新增一个内网发布端实际停止及恢复案例，以及两个分别绑定原生存储的“截止前入站、截止后完成”案例。完整双管理域和请求绑定合同继续按原要求验收。 [实测子族 V2](lab/evidence/I_AB_LAB_SCOPE_V2.json)

**截止见证。** 同一截止下，尚未进业务代码的请求可以先通过网关检查，再等过截止进入应用。OpenBao 的原生审计记录在截止后收到和写完该请求，Gitea 的 Git 持久引用绑定到截止后创建的 commit。另发送的两条首次晚到请求均被网关拒绝。由此对现用配置的提交时截止给出反例。落在已放行请求与原生提交之间的延迟属于双方共用的故障能力。若允许这段延迟无界，且提交点没有可认证的截止检查或有界终态化保证，固定入口提前量无法证明全轨迹截止。严格合同在此固定接口下继续 `MODEL_BLOCKED`。 [存储原件及提交时间](M6_06_DUAL_APP_EVIDENCE.md)

**冷启动见证。** 在实际停止发布端的窗口，两个新客户进程均无签名清单下载结果，旧纪元的签名本身仍可认证。只有根、相同的旧原件和失联观察时，冷启动者无法区分旧纪元仍最新或已被隐藏的新纪元取代。该限制与密码签名是否有效无关，也不产生一方独占的成本优势。单一发布进程故障已经实测，更强的多管理域最新性合同仍独立待证。 [发布端实验及两世界推导](M6_06_COLD_START_TRUST.md)

**同条件基线。** G* 能复制同一成熟入口流程，并允许相同的延迟、恢复和验证观察。对已有弱合同，其等轨迹结论保持 `COVERED_BY_G`。对无可认证原生截止与新鲜度来源的强合同，两类反例在双方都成立，当前没有可比较的正确策略上界。完整记账仍无法从 Raft 与 Git 索引和 SQLite 行数恢复，`CROSS_DOMAIN_DURABLE_COMMIT_COUNT=UNKNOWN`。完整实验和原创验收继续待证，严格分离实例 0，实施门关闭。 [更新清单](M6_06_EVIDENCE_MANIFEST.json)


---

## 补充裁决｜原生写事务下界与归因缺口

新增计量把已确认的单机实验存储边界下界从两处业务对象推进到**至少四个原生写边界**。一条现实 lineage 中，OpenBao Raft 已提交和已应用同一条新索引，Gitea 目标分支发生一次 Git 推进。该 Git 提交又分别进入 Gitea 的 SQLite branch 和活动事务，中间只读快照看到前者已发布而后者尚不存在。两种 SQLite 写在同一应用管理范围，每笔各计一次，Raft committed 和 applied 只计同一笔。该下界绑定当前未修改的软件与实验范围。 [原生计量与事务原件](M6_06_DUAL_APP_EVIDENCE.md)

B 写窗口的 SQLite 全库 change counter 实际为 +4 和 +5。无本试验 B 写入的两个前置窗口也各有 +1，且目标业务投影保持不变。因此缺少逐事务因果标记时，全库累计量不能支持同 lineage 的精确计数。Gitea 源码还给出仓库大小及更新时间更新路径，有证据支持其发生在该异步任务中，对全窗口每一个增量的对应关系仍未验明。整体 `CROSS_DOMAIN_DURABLE_COMMIT_COUNT=UNKNOWN`。 [计量样本](lab/evidence/dual-app/transaction-accounting/m606-txcounter-cda876ca9373477e/RESULT.json) · [源码范围](lab/evidence/dual-app/transaction-accounting/GITEA_SQLITE_BOUNDARIES.json)

四个已验证边界由双方复用的相同原生路径产生。G* 复制同一请求和确认序列即可承担同样的边界和后续应用事务。实测路径仍为 `COVERED_BY_G`。更强合同的原生截止与失联最新性缺口仍适用于双方，严格分离实例为 0。输入子族补入两条计量样本，完整正式验收仍待证。 [实测子族 V3](lab/evidence/I_AB_LAB_SCOPE_V3.json)


---

## 补充裁决｜主库写已归因，队列持久性需单计

新增同一截止、真实 A→B 输入。通过 OpenBao Raft 与审计、Gitea Git ref、SQLite 前后快照和原生 SQL 事件，在本机实验的已观察窗口归因 **7 个原生写边界**，即 1 笔 Raft、1 次 Git 分支推进、5 笔 SQLite。另从已校验的 LevelDB WAL 锁定同一 Git SHA 的入队和移除批次。队列同步落盘与所有索引、队列、审计副作用的完整归因未验收，完整 `CROSS_DOMAIN_DURABLE_COMMIT_COUNT` 仍为 `UNKNOWN`。 [计量与 WAL 归因](lab/evidence/dual-app/native-sql-trace/m606-txcounter-7c6a5d83bc3746e9/ATTRIBUTION_RESULT.json)

这条见证修正了以一个 Git commit 代表 Gitea 全代价的计量口径。G* 复用同一接口、队列与异步动作时，五笔 SQLite 写和已关联的队列记录均在共同业务路径内。它们仍支持该成熟路径的等轨迹模拟，裁决 `COVERED_BY_G`。更强合同的原生截止、最新性及完整跨域记账仍未验收。严格分离实例 0，实施门关闭。 [输入子族 V4](lab/evidence/I_AB_LAB_SCOPE_V4.json)


---

## 补充裁决｜异步队列批次与耐久性合同

新增同一 Git 提交的三类队列生命周期计量。实际后缀有 16 个键操作和 15 个 WAL 批次。批次 238 在同一提交中合并了两个不同队列的操作。若按队列分别累加批次，会多计这一物理日志批次。若只计目标 Git 引用，又会遗漏许可证及统计队列实际执行的记录。两项归因均以真实仓库 8 的唯一键及 payload 为证据。 [完整队列归因](lab/evidence/dual-app/native-sql-trace/m606-txcounter-7c6a5d83bc3746e9/QUEUE_ATTRIBUTION_BOUND.json)

源码锁确认该窗口内识别出的队列操作采用默认异步写入。对要求写入调用成功时已获得同步落盘保证的合同，这些队列调用本身未提供该保证。现有 WAL 回读可据以论证已观察日志内容，完整跨故障持久事务计费仍为 `UNKNOWN`。已归因 native Raft、Git、SQLite 小计 7，与队列批次单列。同输入和故障条件下，G* 复用相同接口、版本与队列，连批次合并也是共同路径的行为。现有路径裁决 `COVERED_BY_G`，严格分离实例 0，实施门关闭。 [观察输入子族 V5](lab/evidence/I_AB_LAB_SCOPE_V5.json)


---

## 补充裁决｜共同 TUF 基线与空缓存新鲜度

将已冻结的应用清单及角色登记作为标准 TUF 目标，取得真实双客户端引导、根轮换、版本回滚、篡改、错误签名、过期及权威停机恢复结果。已通过空缓存的当前目标继续绑定两应用原生验签与实际证书。实验中已见 v2 的客户端拒绝此前有效的 v1；只有初始根的空缓存客户端仍接受未过期的 v1。 [冷启动结果](M6_06_COLD_START_TRUST.md)

该实测与前述两世界构造一致。初始根的真实性可独立验证。在未获得可信最低代次、未缓存更高版本且旧材料仍有效时，旧材料的签名不区分该版本是否已被更新。已有 v2 状态时，标准 TUF 已提供在该条件下的回滚拒绝。G* 可使用完全相同的认可根、镜像、清单、暂失联观察和标准客户端；现有成熟路径继续 `COVERED_BY_G`。该新增实验不改变完整跨域持久计数的 `UNKNOWN` 状态，严格分离实例仍为 0，实施门关闭。 [观察输入子族 V6](lab/evidence/I_AB_LAB_SCOPE_V6.json)


---

## 当前验收｜实验完成，完整研究范围仍待证

按任务第十节的十项**隔离实验验收**逐项核验，登记 `M6_06_EXPERIMENT_COMPLETE`。本轮重验 Docker Client/Server、两实例运行版本及官方镜像摘要、独立持久卷和网关回环监听。双应用原生成功、晚到未转发、状态重启读回、同一 lineage、空缓存 TUF 引导及原生签名均有对应原件。此实验验收接受已记录的网关入站范围。先入站后迟到提交已经实测，仍反驳更强的原生提交时刻截止。 [十项取证审计](lab/evidence/I_AB_EXPERIMENT_ACCEPTANCE_AUDIT.json)

正式构造实验适用域的 `I_AB = Application_A × Application_B`，用同一 lineage、依赖式原生回执、信任初始状态和故障／执行顺序限定可适用组合。索引共 19 个有原件的场景或对照。完整 B 先行成功、横跨独立管理域及物理介质的故障、完全无 HTTP 响应头的执行结果分别保留未验收或纸面推导。此次实际回执正文缺失在状态头可见的子域内验证。 [正式实验输入族](lab/evidence/I_AB_FORMAL_LAB_PRODUCT.json) · [回执恢复](M6_06_DUAL_APP_EVIDENCE.md)

对当前成熟路径 P，G* 包含使用相同 API、审计权限、信任材料和控制决策的策略。在同一输入和外部执行条件下把 P 与该 G* 策略按步配对。配对关系要求 A/B 状态、可信元数据版本、业务回执和队列状态相同，且每步继续施加相同请求、故障和本地调度。在原生随机值需要比较时，对两侧采用同一实际选择。由此计费事件相同，并且每个 P 可正确处理的输入 (x) 上，G* 的最小成本不高于 P。严格正差距条件无法成立，即使总计还未测出。需要受保护审计的回执恢复也可由 G* 原样进行，审计读与平台副作用应按同一合同计量。

**当前候选裁决为 `COVERED_BY_G`。** 完整跨管理域故障和持久计费没有通过验收，主指标 `CROSS_DOMAIN_DURABLE_COMMIT_COUNT=UNKNOWN`，严格分离实例 0，整体 Goal 保持活动。应用业务启动时强制执行最新性判断也尚无证据。实施门仍为 `CLOSED`。


---

## 补充裁决｜超时的同观察与相反结果

正式实验输入族新增一次 A→B 的完全无回复恢复和两个真实无效果对照，共 20 个归档场景或对照。对每个应用，忽略被重新分配的实验对象 ID 后，客户端在收到退出码 28、零状态码和零回复字节时，存在两条与该观察一致的真实后续轨迹。允许已入站交互在应用恢复后完成，目标原生状态改变。先停止代理再恢复应用，目标状态保持初值。在观察时立即决定最终结果会在两条轨迹中至少一条出错。可从授权的原生状态或审计继续核验，观察不足时结果保留 `UNKNOWN`。 [同观察原件](lab/evidence/dual-app/closed-reply/run-440fdce53c/CROSS_CHECK.json) · [正式输入族 V2](lab/evidence/I_AB_FORMAL_LAB_PRODUCT_V2.json)

RFC 9110 §9.2.2 已要求对非幂等请求的自动重试具备幂等语义依据或确认原请求未执行的手段。当前实验给出了两个具体业务接口上的实际轨迹。共同基线 G* 可以采用相同的 CAS 或旧 SHA 前置条件、授权审计与原生状态核验。上一轮的等轨迹构造因而继续适用，裁决 `COVERED_BY_G`。完整计费仍未测出，严格分离实例 0，隔离实验验收成立，完整 Goal 继续待证。 [HTTP 语义](https://www.rfc-editor.org/rfc/rfc9110.html#section-9.2.2)


---

## 补充裁决｜独立故障域及硬持久性资格

本轮通过原生挂载读回证实两个业务卷位于同一来宾 ext4 块设备，且 OpenBao 仅有一个 Raft 成员。Git 2.49.1 的实际对照和固定 SQLite 3.50.4 驱动校准分别确认默认 ref 更新与 `reference` 显式同步、默认 NORMAL 与显式 FULL 的语义区别。OpenBao 的默认 bbolt 同步路径已有源码证据。宿主物理介质同步和独立存储故障仍缺实际采集。 [同步原件和范围](M6_06_DUAL_APP_EVIDENCE.md)

在硬持久合同下，候选与 G* 必须共享文件系统、同步策略与故障模型。比较当前 Git 默认和显式 ref 同步所产生的计数差异，会连同持久性条件一起改变，不能构成相同合同下的严格分离。进程级同步请求或持久队列日志也不能直接量化为独立故障域的确认提交。本实验中逻辑事务小计为 7，完整 `CROSS_DOMAIN_DURABLE_COMMIT_COUNT` 仍为 `UNKNOWN`。 [正式输入族 V3](lab/evidence/I_AB_FORMAL_LAB_PRODUCT_V3.json)

隔离实验仍为 `M6_06_EXPERIMENT_COMPLETE`。当前成熟路径及其相同同步策略可由 G* 复制，裁决 `COVERED_BY_G`。严格分离实例 0，实施门关闭。若要判定更强合同，需有实际独立故障域与双方共同的存储持久性证据。


---

## 补充裁决｜备份恢复与历史回执

真实隔离恢复验证了冻结的 KV v2、Git ref、SQLite 分支与活动，以及 B blob 对原 A 写入 ID 的绑定。原状态快照不包含 OpenBao 的外置文件审计。恢复数据足以复核当前 A 值和 B 记录的引用，确认该历史 A ID 确由 A 的写入产生需保留原生审计原件。原生快照、Git bundle 与 SQLite online backup 均可供相同授权的 G* 使用。 [恢复证据与引用核验](lab/evidence/dual-app/native-restore-drill/RESTORE_CROSS_CHECK.json) · [正式输入族 V4](lab/evidence/I_AB_FORMAL_LAB_PRODUCT_V4.json)

新增用例覆盖同一宿主内的异卷应用恢复。两次备份分别调用原生接口，得出该已完成业务在备份中的对应状态，未验证并发更新时的原子快照。Windows C:、D: 的物理磁盘相同，两应用业务卷又共享来宾块设备。备份产生的额外写入以及独立介质故障持久性均未计入原样本。完整 `CROSS_DOMAIN_DURABLE_COMMIT_COUNT` 保持 `UNKNOWN`。当前路径及标准恢复仍为 `COVERED_BY_G`，隔离实验验收成立，严格分离实例 0，实施门关闭。


---

## 补充裁决｜跨应用备份的因果闭合

令 a₂ 表示 A 的 v2 原生写入，b₂ 表示包含该确切写入 ID 的 B Git 提交。真实请求、响应和审计给出 a₂ ≺ b₂。把轮换前的 A 快照与 b₂ 组合时，恢复原件包含 b₂，但缺失其前驱 a₂。两个备份各自校验通过仍可能得到不可用的联合引用。保持 b₂ 备份字节相同、换用轮换后的 A 快照，恢复范围包含 a₂，该具体依赖随即闭合。该见证只覆盖这条实验 lineage。 [因果见证](lab/evidence/dual-app/mixed-checkpoint/CAUSAL_CHECKPOINT_WITNESS.json) · [正式输入族 V5](lab/evidence/I_AB_FORMAL_LAB_PRODUCT_V5.json)

Chandy–Lamport 的分布式快照研究已区分局部状态组合及可达全局状态。本次实测给出两个固定提供者的原生例证。持有相同版本元数据与审计权限的 G* 可以核验 B 所声明的原始请求和 A 版本，并据此识别该错配。此项实验未实现通用分布式快照协议，也未验证并发多记录的完整恢复原子性。 [原论文第 3 节](https://lamport.azurewebsites.net/pubs/chandy.pdf)

已执行的成熟流程可由 G* 原样复用，当前候选仍为 `COVERED_BY_G`。完整独立存储故障资格和 `CROSS_DOMAIN_DURABLE_COMMIT_COUNT` 继续待证，严格分离实例为 0，实施门关闭。


---

## 补充裁决｜未来原生回执与 B 先行

新实验在同一写前快照上重放同一 POST 路径、CAS 和凭据 payload，得到相同 lineage、值和版本，真实原生写入 ID 不同。固定 B blob 只绑定原写入。此结果把“恢复同值”和“还原原写入身份”分成两个可核验命题，完整响应中字节及创建时间也可区分。 [同输入重放原件](lab/evidence/dual-app/native-receipt-fork/internal-https-complete/RESULT.json)

OpenBao 固定请求处理源码在解析实际请求时从依赖 UUID 生成器取 ID。依赖 v1.0.3 源码和 OpenBao 的 `go.sum` 已核对，生成器从 `crypto/rand.Reader` 读取随机字节。在固定 API、零错误且 B 公开提交即要求准确的原生 A 写入 ID 时，同一个已选 B ID 无法保证同时满足 A 允许生成的两个不同 ID。此处的严格 B 先行指 B 公开提交发生在 A 请求发出之前，裁决为 `MODEL_BLOCKED`。A 请求解析后而提交前的审计可见性另属时点；提前知道 ID 仍不足以证明 A 已提交。延迟 B 的公开可见性或由应用认证的预分配 ID 属不同合同的能力。G* 在当前 API 上具有同一约束。 [原生 UUID 及固定 B 证据](lab/evidence/dual-app/native-receipt-fork/NATIVE_RECEIPT_SOURCE_AND_WITNESS.json)

A 先行的已执行成熟路径仍为 `COVERED_BY_G`。正式实验输入族现有 24 个有原件的场景或对照，保留独立物理故障及完整 `CROSS_DOMAIN_DURABLE_COMMIT_COUNT=UNKNOWN`。严格分离实例仍为 0，实施门关闭。 [正式输入族 V6](lab/evidence/I_AB_FORMAL_LAB_PRODUCT_V6.json)


---

## 截至当前的完成与外部阻断审计

本机十项实验验收仍为 `M6_06_EXPERIMENT_COMPLETE`，正式实验输入族包含 24 个有原件的场景或对照。当前 A 先行成熟路径为 `COVERED_BY_G`，B 在 A 请求发出前就准确公开原生回执的路线为 `MODEL_BLOCKED`。完整其他故障域的计费仍未验收。 [验收原件](lab/evidence/I_AB_EXPERIMENT_ACCEPTANCE_AUDIT.json) · [正式输入族](lab/evidence/I_AB_FORMAL_LAB_PRODUCT_V6.json)

本轮实际只读枚举见一块在线 NVMe，C: 和 D: 同属磁盘 0。两个配置的 Docker context 都指向本机命名管道。两个业务卷先前已验证同属来宾 ext4 块设备。本机新容器、命名卷、恢复副本均无法提供独立设备失效试验。若故障允许抹除所有获准留存的原状态副本，则两种原值可以留下相同存活观察，零错误恢复无法同时成立。这是明确失效条件下的纸面限制。 [故障域原件及资格审计](lab/evidence/I_AB_EXTERNAL_FAILURE_DOMAIN_AUDIT.json)

完整 `CROSS_DOMAIN_DURABLE_COMMIT_COUNT` 需要一套明确获授权的独立故障域实验环境。该授权须绑定两处可分别失效的试验存储、无生产数据的两应用及允许的失效验证范围。双方使用同一 API、信任、故障及耐久合同，逐项核验原生写入与故障后状态。原 7 个逻辑写入边界与 15 个队列 WAL 批次继续按各自原件计量。严格分离实例 0，实施门关闭。
