# M6-04 最终分离裁决

2026-11-18，Asia/Shanghai。**SEPARATION_UNRESOLVED。** 已按上限检查三个候选，无一具备在同一业务 lineage 核对持久成功与截止后拒绝的历史原件。正式 I_AB 未构造。跨域冷启动保持 COLD_START_TRUST_ANCHOR_UNRESOLVED。没有扩大搜索、生成模拟记录、增加业务执行或修改审批。 [应用和请求关联](M6_04_APPLICATION_AND_LINEAGE.md) · [冷启动核验](M6_04_COLD_START_TRUST_AUDIT.md)

## 唯一主指标和严格分离门

只保留 **CROSS_DOMAIN_DURABLE_COMMIT_COUNT**。一次计费须在对应独立域完成真实事务并具有共同合同所需的持久证明。同域同事务的合并状态更新计一次，持久准备和新事务式重试按真实提交边界计量。普通函数、内存修改、HTTP 成功、本地逻辑提交和无法验证的异步写均不自动计入。未知提交保留 UNKNOWN，成本也不能登记为 0。

当前无适格双应用输入，A/B 正常、双向先后、双向成功／晚到拒绝、单应用离线、根不可达、冷启动、重复提交和恢复后证据核验均待真实接口与原件确定。候选和 G* 共同获得实际接口、相同信任与故障能力、持久工作流、BFT、outbox、lineage、幂等、合法批量及缓存。完整提交轨迹、候选上界、全正确策略必要下界和正差距均未建立。未重做 H1–H3 的否定裁决或把现有本地成本用作跨域数据。

对查到的 HomeworkFlow 固定普通入库路径，若仅靠现有 is_late 标记作为截止后拒绝条件，源码控制流可写入逾期状态后提交。该取证接口对所求拒绝命题不足，限此用法可裁决 MODEL_BLOCKED。全阶段证据裁决仍为 SEPARATION_UNRESOLVED。 [实际源码和适用范围](M6_04_APPLICATION_AND_LINEAGE.md)

## 直接近邻核对

截至 2026-11-18。下表仅按已核原文、原型作用域或可核摘要比较，外部独立复核和新实验均为 0。

| 来源 | 对当前差分有约束的内容 |
| --- | --- |
| AID-Guard v1 §III–IV | 受支持 Provider 上的提交绑定、终态化及迟到 fence 均有具体前提。历史撤销响应无此应用事务合约。 [官方正文](https://arxiv.org/html/2608.21159v1) |
| EffectBound v1 §III、§V-C | 授权 twin 给出可见证据不足时的安全／进展冲突。Kafka 试验限固定 broker/controller 集合的同步非事务 append，不能充任本项目的两部署原件。 [官方正文](https://arxiv.org/html/2609.02866v1) |
| Kintsugi §2、§3 | 已有门限密码恢复、份额刷新；DHT 自身无完整性保证。作者原型的 Byzantine 恢复与目标跨域冷启动的信任合同仍需分别成立。 [作者原文](https://api.repository.cam.ac.uk/server/api/core/bitstreams/bc37adab-7a49-41f7-b006-9d01e0eb7b49/content) |
| 撤销与多应用授权 | PRC 的非撤销记录证据绑定其版本和逻辑状态库，WAVE §6.1 的承诺撤销有合并时限。业务效果提交的原子截止仍需外部合约。 [PRC](https://www.usenix.org/system/files/usenixsecurity26-edalatnejad.pdf) · [WAVE](https://www.samkumar.org/papers/wave_security2019.pdf) |
| 透明日志、可验证存储与持久工作流 | RFC 9162 证明指定日志内的包含／一致性；Temporal 恢复依赖同一工作流的事件记录；事务 outbox 可合并本地域的业务写与待发消息。均可给 G* 同等能力，外部提交和持久性另证。 [日志规范](https://www.rfc-editor.org/rfc/rfc9162.html#section-2.1.3) · [Temporal](https://docs.temporal.io/workflow-execution/event) · [事务 outbox](https://microservices.io/patterns/data/transactional-outbox.html) |
| SecureVault，DOI 10.1016/j.procs.2026.06.037 | 本次复试出版方 PDF 得到 403，Elsevier API 全文入口不可访问。作者发表列表和会议录用官方 PDF 仅核实书目信息；对 Graphic Era 域和公开机构库做了题名／DOI 定向检索，未找到全文；OpenAlex／OpenAIRE 入口未能取到材料。现有摘要只支持加密和链上完整性机制，不能据它排除论文已有双域机制。**全文未核验。** [出版方索引](https://www.sciencedirect.com/science/article/pii/S1877050926016686) · [作者发表列表](https://sites.google.com/site/mwazidiiith/home/publications) · [会议记录](https://www.ftnct.com/ListofAcceptedPapersFTNCT08.pdf) |

## 最小资料请求

请提供**两处真实独立应用的名称、仓库、版本或部署摘要、实际提交入口，以及已保存的原件路径**。每处需有同一业务 lineage 的成功提交和截止后拒绝，能通过真实请求／事务字段对照；还需有明确 deadline 来源和 Provider 事务／WAL／outbox 或等价持久性证据，能判断拒绝后的业务副作用。附已认可的公开根或签名清单与身份绑定，以及空缓存核验原件。仅需非秘密元数据和已有授权路径，不需要任何私钥、令牌、邮箱密码或真实邮件正文。

M6_04_EVIDENCE_READY 与 ARCHITECTURAL_NOVELTY_CANDIDATE_VERIFIED 均未达到。STRICT_SEPARATION_INSTANCES=0，原候选 COVERED_BY_G、实施门 CLOSED 以及 FO-P2／FO-P3 历史状态继续按原裁决。 [机器可读清单](M6_04_EVIDENCE_MANIFEST.json)
