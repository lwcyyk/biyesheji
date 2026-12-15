# G*等成本构造与直接近邻全文差分

## 1. 反方向的G*构造

G*保留同能力BFT RSM、批准/intent/quota、持久workflow/outbox、完整请求/责任/材料lineage、checkpoint、native Gate与同一W/B证据。来源[BASELINE_G.md](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/BASELINE_G.md)、[BFT_RECONFIGURATION_PROTOCOL.md](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/D1/BFT_RECONFIGURATION_PROTOCOL.md)及R4的[R4_PROTOCOL_REFINEMENT_DELTA.md](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R4/R4_PROTOCOL_REFINEMENT_DELTA.md)。公开材料支持各组件，本文没有声称某篇论文已经发表了整个DCL组合或实际部署了该BFT配置。

这次覆盖不只靠“任何协议能写成状态机”：F1直接应用同一opaque-handler阻塞规则；F2使用已存在Revoke/读已知行和SAT；F3使用真实GetTokens批量分支/已知cohort撤销。G独立从真实接口得到这些简单策略，不需要候选专属的新算法。

对共同前态，把g/epoch、origin/intent/charge、S/U/L、已知material ID/cohort、证据来源/范围、B支持和post-invariant置入普通持久状态行。G选择同样查询/合法处置，使用同一个source/profile检查规则。每个native调用、失败和返回逐项对应；复制/恢复本身不要求额外native探针。checkpoint保留完整字段和待处理责任，不以新epoch重置预算。

三族的G行为为：

- F1：保留正创建余量/UNKNOWN；在缺原生完整观察或fence时拒绝假CLOSED。候选也没有合格完成策略。
- F2：同一当前行读取，或相同已知cohort撤销及后置条件；及时有效回复子域的1调用与0额外读取同达。有效缓存/到期等待若可用，G亦复用。
- F3：相同完整小scope的一次Find判定；若需主动使两cohort失效，用两次相同撤销。完整fault/time模型中的额外失败、等待和收据约束同等保留。

只读判定与主动修复、局部有界成本与全故障最坏费用都分别比较。G可以读更少/批处理/复用，也不被强制采用原I*顺序。本文未证明整体CPU、通信、数据库字节最优；更换内部编码不能自动产生必要native成本差。

## 2. 十项反驳检查

|检查|本轮结论|
|---|---|
|候选证据能否复用|同scope/role/native来源，G可直接验证/保存|
|lineage是否只是重编码|同状态表/outbox/checkpoint即可保持，不新增必须native查询|
|内部结构复杂度|未有同资源模型下CPU/bytes必要差证明；未混入主指标|
|额外B信息|真实加入双方K；独立B支持不等于隐藏A关闭oracle|
|费用定义|查询、控制、失败和预处理都计；0读取不称0native成本|
|预处理|旧发送、发现/归属和B检查、建置/清理共同计账|
|更强Provider|k终态/全域fence仅理想需求，未塞入P0|
|弱完成性|UNKNOWN是安全拒绝，不能替代required CLOSED|
|延后工作|后续查询/外包见证仍付费，没有免费阶段边界|
|缓存/时间/批量|所有真实可用优化同给G；旧点读b=1下界没有强加给完整API|

上述构造使三族没有存活正差距。当前结果COVERED_BY_G；opaque子域同时MODEL_BLOCKED。它限定当前候选与费用/接口模型，不提供“所有未来不同算法都无创新”的结论。

## 3. 全文来源、作者及版本

已取得三篇固定v1的完整官方HTML，包括正文、参考文献和附录；raw/提取文本SHA及首次TLS失败/重试记录见[PAPER_SOURCE_LOCK.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-Closure-Separation/evidence/PAPER_SOURCE_LOCK.json)。本机全文缓存不收入交付ZIP。章节定位采用实际HTMLfragment；RQ个别Definition/Lemma自动编号显示0，采用章节/命名和正文Th10–15，不猜PDF编号。本项目没有复现作者artifact或借其数据认领实验通过。

- P1：[AID-Guard: Stateful Authorization for Delegated Agent Effects](https://arxiv.org/html/2608.21159v1)，Yingzhe Tong、Leyu Dai、Songhui Guo，v1，2026-08-21，预印本。
- P2：[When Does Authorization End? Effect Closure at Provider Boundaries](https://arxiv.org/html/2609.02866v1)，Igor Santos-Grueiro，v1，2026-09-02，预印本。
- P3/RQ：[Authorization Revocation for Long-Running AI Agents: Root-Scoped Quiescence under Delegation and Asynchronous Execution](https://arxiv.org/html/2609.21284v1)，Genliang Zhu、Chu Wang，v1，2026-09-18，预印本。

## 4. 定义、能力与已有结果逐维差分

|维度|AID-Guard|EffectBound|RQ|
|---|---|---|---|
|研究/目标|一reservation绑定获批effect，保守恢复|给定边界能否安全且完成required work|退役root下commit authority关闭|
|接口|原子/精确幂等provider，终态查询与截止|观测/控制显式、包括Abort等全部可用动作|issuer cut、各sink fence/frontier、scan/channel|
|隐藏状态|提交/响应丢失和多store状态|全部兼容原生/环境历史|carrier、跨endpoint在途、opaque端点|
|外部见证|限定provider角色、retention、scope|来源支撑的合同/覆盖/精化|签名leaf、manifest及完整frontier|
|故障|崩溃/竞争/重试，TCB可信|合同内非确定调度/失效，未声明Byzantine provider保证|partition/crash/replay，前沿可信|
|成本|测量原型延迟/bundle，未作本µ普适最优结论|有限候选repair集合的相对Pareto序|载体/消息/合成，未据其名词给DCL字节优势|
|证明|P1–P3为条件proof sketch，附录F有限投影验证|命题1、定理1、推论1/2及附录C|Th10/11/12和恢复/收敛Th14/15|
|重叠|UNKNOWN保charge、fence后单继任、原件图|隐藏状态关闭判定与失能证书|来源支持、传递责任、不透明性|
|差异|DCL的BFT/legacy材料scope更宽，需另精化|当前native模型可实例化其框架，未复用其验证器|DCL具体SQL/SAT与材料scope另取证|
|严格差距|没有产生候选专属query上界|相同接口的观察问题未显示脱离其模型|相同B支持/前沿前提没有给C额外能力|

## 5. 关键原文定位与结论限度

文中AID的D2指dispatch binding，项目DCL-D2指费用/配置模型，符号分别解释。

**AID**：[§III-D/E](https://arxiv.org/html/2608.21159v1#S3.SS5)限定四项恢复接口；§III-D还区分提交前后撤回，已提交请求不被事后撤回自动取消；[§IV-C/D](https://arxiv.org/html/2608.21159v1#S4.SS3)给条件效果/原件保证，附录F为有限验证；§VI-E测量原型成本。lineage思想重叠，不能借其保证给P0补出fence或普适最优费用。

**EffectBound**：[§III-C](https://arxiv.org/html/2609.02866v1#S3.SS3)推论1覆盖全部mediator，定理1作有限归约，[附录C-D/E](https://arxiv.org/html/2609.02866v1#A3.SS4)保留grounding/精化前提；[§III-D](https://arxiv.org/html/2609.02866v1#S3.SS4)有有限repair集合的相对Pareto最小性。当前查询实例和命名差异不足以建立新颖性。

**RQ**：[§4.4–4.6](https://arxiv.org/html/2609.21284v1#S4.SS6)、[A.3/A.4](https://arxiv.org/html/2609.21284v1#A1.SS3)的Th11 opacity与Th12独立支持直接相关。其完整leaf/channel和sink前沿假设不能移作P0事实；root-relative commit关闭也不等于B完成或进程全退出。

PBFT及动态SMR负责逻辑顺序/数据接续，事务outbox处理发送歧义，独立native真值仍在Provider/W合同中。给G装同BFT/相同持久状态并未补出native缺口，候选亦然。发表优先权、任一论文全球最小字节和真实部署完整性均未被本轮宣称。当前比较足以否定这三个候选的必要native成本优势，源码审计与条件性工程分析仍有研究价值。
