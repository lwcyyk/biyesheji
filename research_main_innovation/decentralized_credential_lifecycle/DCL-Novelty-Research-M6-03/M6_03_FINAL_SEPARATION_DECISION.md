# M6-03 最终分离裁决

2026-11-18，Asia/Shanghai。**SEPARATION_UNRESOLVED。** 本阶段唯一准入阻断是缺少一份可由新验证者独立复核的**双应用效果截止原件包**。其中需要两处实际应用的提交与截止后拒绝原件，以及让验证者从空状态认证其来源的跨域信任锚。现有资料可验证两个真实认证服务的历史操作，并将 M6-02 的一次材料创建绑定到真实请求。应用效果层仍未证，冷启动锚未解，停止正式输入族和严格差分。 [应用原件及缺口](M6_03_APPLICATION_SURFACE_EVIDENCE.md) · [信任锚十项验收](M6_03_COLD_START_TRUST_ANCHOR.md)

## 输入族准入

以下是十二项原件可重建性检查。没有实例化 I_AB，也未缩小其范围。

| 条目 | 当前证据和缺口 |
| --- | --- |
| 1 A 正常提交 | Casdoor 的材料创建可关联，缺 A 应用事务终态。 |
| 2 B 正常提交 | Keycloak 有发行成功，缺 B 应用事务终态。 |
| 3 A 先提交，B 后提交 | 无同一业务 lineage 的可认证 A→B 应用提交链。 |
| 4 B 先提交，A 后提交 | 无可认证 B→A 逆向提交链。 |
| 5 A 截止前、B 截止后拒绝 | 有各 AS 局部拒绝，缺共同应用效果语义、截止和关联证据。 |
| 6 B 截止前、A 截止后拒绝 | 反向同样缺失，M6 本地 ACK 不能用于跨域事实。 |
| 7 一个应用离线 | 无选定应用的离线事实、事务前缀和另一业务面结果。 |
| 8 一个应用权威不可达 | M6 单权威中断 B=UNKNOWN。缺两应用各自的权威与故障域。 |
| 9 真实冷启动 | COLD_START_TRUST_ANCHOR_UNRESOLVED。 |
| 10 信任锚不可用 | 无目标根不可达的验收或允许退化合同。 |
| 11 恢复后验证 | M6 支持本机恢复及限定材料关闭，缺双方独立验证业务提交。 |
| 12 重复提交 | 有历史刷新竞争，缺实际应用的稳定幂等键、提交结果与重复归属。 |

## 对照与度量

只选择**跨域持久提交次数**。计量须按真实提交域和稳定的事务 ID 去重。同一事务内的多项写计一次。持久准备、重试新事务和已提交后置步骤按真实来源记账，超时或终态缺失保留 UNKNOWN。已有 24／31 次本地逻辑提交、原生 HTTP 和物理 I/O 各保留自己的证据口径。

共同 G* 清单含持久工作流、BFT 状态机、事务 outbox、完整请求 lineage、已证应用幂等、相同的独立信任锚、原生提交／截止拒绝来源、跨域恢复及合法批量和缓存。双方必须使用相同协议入口、请求、时序假设、信任和故障能力。共同来源未取齐，候选上界、全正确策略必要下界和严格正差距均未建立。原 H1–H3 的成本裁决保持，不重做七项覆盖比较。 [共同前提](../DCL-R6-Closure-Separation/COMMON_NATIVE_PROFILE.md) · [事务合并反例](../DCL-Novelty-Research/SEPARATION_WITNESS.md:92)

限定到现有认证面的可见接口，在线失效和离线签名真值仍可与不同的外部应用提交相容。要求由这些观察直接证明两个不可见的效果均已截止，在此受限接口上为 MODEL_BLOCKED。全阶段裁决仍为真实证据不足的 SEPARATION_UNRESOLVED。未把这一接口结论推广至未来选定的实际应用。

## 定向文献差分

截至 2026-11-18，分别按已读原文、定理、作者试验及仅有摘要的项判定。反方与证据核对采用同一工作区内的独立检查步骤，未取得外部独立同行复核。

| 原始材料 | 证据和作用域 |
| --- | --- |
| AID-Guard v1 §III–IV | 已读精确请求绑定、terminalization 和阻止旧送达的 fence。受支持 Provider 的条件安全和作者结果要求真实终态与保留合同。可进入 G*，普通在线令牌失效未实现其前提。 [正文](https://arxiv.org/html/2608.21159v1) |
| EffectBound v1 §III、§V-C | Corollary 1 的 authorization twin 给出观察不足时的安全／完成冲突。Theorem 1 为有限边界归约。Kafka 4.3.1 实验限固定集合的同步非事务 append。对双域独立恢复及本项目性能没有实证。 [正文](https://arxiv.org/html/2609.02866v1) |
| SecureVault | 取得出版方索引的摘要。支持客户端加密、密文存储和链上哈希／时间戳的机制判断。全文及 PDF 直取 403，相关定理、部署与跨域覆盖仍未知。 [出版方条目](https://www.sciencedirect.com/science/article/pii/S1877050926016686) |
| Kintsugi §2、§3.2–3.3 | 门限 OPRF、动态份额刷新与恢复角色成立于原威胁模型。原型未实现 Byzantine 恢复的完整协议。恢复密钥和确认证据最新归属分别比较。 [原文](https://api.repository.cam.ac.uk/server/api/core/bitstreams/bc37adab-7a49-41f7-b006-9d01e0eb7b49/content) |
| BFT 工作流与事务 outbox | Kuznetsov–Tonkikh 的 forward-secure 配置过渡与 slow reader，D1 的有条件 Seal／Ready／Activate，及将业务状态与待发消息一并写入的 outbox 都可为 G* 复用。交付、幂等和外部实际提交须分别核验。 [重配置原文](https://drops.dagstuhl.de/storage/00lipics/lipics-vol179-disc2020/LIPIcs.DISC.2020.27/LIPIcs.DISC.2020.27.pdf) · [outbox 原作者模式](https://microservices.io/patterns/data/transactional-outbox.html) |
| 去中心化撤销 | PRC §4–5 的记录资格及短有效窗，CRSet 的发布周期，WAVE §6.1 的撤销承诺和 merge deadline。资格判断不自动传播到两个独立应用效果提交点。 [PRC](https://www.usenix.org/system/files/usenixsecurity26-edalatnejad.pdf) · [CRSet](https://arxiv.org/html/2501.17089v3) · [WAVE](https://www.samkumar.org/papers/wave_security2019.pdf) |
| 日志、多设备同步与回滚 | RFC 9162 的包含和一致性支持限定日志谓词；SUNDR 的 fork consistency 和 Scarlata 等的恶意同步服务器分析明确风险。它们未提供本项目的应用效果原件与冷启动授权。 [RFC 9162](https://www.rfc-editor.org/rfc/rfc9162.html#section-2.1.3) · [SUNDR](https://www.usenix.org/conference/osdi-04/secure-untrusted-data-repository-sundr) · [USENIX 出版正文](https://www.usenix.org/system/files/usenixsecurity26-scarlata.pdf) |

## 最小外部输入

提供**一份双应用原件包**即可先做只读验收。每个应用需有真实部署身份与版本、受控提交入口、同一业务 lineage 的成功和截止后拒绝原件、可核对的请求／事务标识、权威截止来源、提交域与持久性范围。另附可认证的根发布者、公开根或签名信任清单、两应用角色绑定、轮换与撤销链，以及空缓存验证记录。若原件受限，申请对象仅为两处选定部署的只读审计记录及根发布方的可读材料。无需授权新的提交或实现即可核对现存原件。

继承 GOAL_PARTIAL_VERIFIED、COVERED_BY_G、STRICT_SEPARATION_INSTANCES=0、IMPLEMENTATION_GATE=CLOSED。M6-02 的限定令牌关闭、B 中断时 UNKNOWN 及恢复后继续、24／31 次本地逻辑提交的原适用范围均保持。跨域写和物理落盘未实测。本阶段未达 M6_03_EVIDENCE_READY，也未达 ARCHITECTURAL_NOVELTY_CANDIDATE_VERIFIED。新增动态执行、候选代码及原生提交均为 0，历史文件与 FO 审批原件保持。
