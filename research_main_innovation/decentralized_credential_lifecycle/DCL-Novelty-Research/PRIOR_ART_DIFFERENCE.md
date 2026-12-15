# 直接近邻与差分

范围截至 2026-11-18，覆盖 USENIX、arXiv、IEICE/J-STAGE、DROPS、IACR 及标准规范的定向搜索。H1 查询围绕恶意服务、离线保险库、fork-linearizability、threshold BLS、fork accountability、public tracing 和 witness cosignatures。H2/H3 仅定位后续定向核验入口。未做专利穷尽或逐库系统综述。

## H1 已定位的直接证据

| 来源 | 核验范围 | 与 H1 的关系 |
| --- | --- | --- |
| Scarlata 等，USENIX Security 2026 会议版 | 会议官方 PDF 的模型、讨论及设计说明。作者报告对三个云保险库的安全分析，在 §6 前说明新的设计需要独立形式模型和证明。 | 恶意服务是实际相关威胁。论文结果支持对信任边界的要求，本项目未复现实验。作者主页已列四产品扩展版本，会议版统计沿用三产品，两个范围分开引用。 [会议正文](https://www.usenix.org/system/files/usenixsecurity26-scarlata.pdf) · [作者扩展版入口](https://zkae.io/) |
| SecureVault，Procedia Computer Science 282 | 出版方索引定位 DOI 10.1016/j.procs.2026.06.037 和链上摘要锚定声明，出版方正文直取返回 403。 | 证明该组合已有直接先例线索。见证串通、单证书隐私、可公开归责与实验范围目前缺可核对正文，不据此认定原文覆盖或缺少相应机制。 [出版方入口](https://www.sciencedirect.com/science/article/pii/S1877050926016686) |
| SUNDR；VICOS | SUNDR 正文和公布摘要的 fork consistency；VICOS 正文模型与 §2.4 compatible operations。 | 合法共享客户看到彼此修改／视图时可检验一致性。VICOS 的认证数据结构和客户端视图验证可由 G* 复用，不能强制 G* 只做全量单线程重放。它们没有自动提供本纸面问题的具体公开双签证据。 [SUNDR](https://www.usenix.org/conference/osdi-04/secure-untrusted-data-repository-sundr) · [VICOS](https://cachin.com/cc/papers/vicos.pdf) |
| C2SP Transparency Log Witness v1.1.0、RFC 9162 | 共同签署检查点规范，按已存视图核对一致性；RFC 9162 §2.1.3–2.1.4 说明包含及共同前缀。 | 域分离的见证签名及日志证明已有标准组件。仅有 Merkle 证明无法指出匿名见证的签名成员，也不能补全未送达的分支。 [C2SP](https://c2sp.org/tlog-witness@v1.1.0) · [RFC 9162](https://www.rfc-editor.org/rfc/rfc9162.html#section-2.1.3) |
| Boneh–Shoup；Sheng 等《BFT Protocol Forensics》 | 讲义 0.6 §22.2–22.3 的阈值 BLS 唯一签名及子集隐藏。论文的 Table 1、§4 同视图冲突时可核验签名集合相交和后续 HotStuff 变体讨论。 | 用于 H1 首轮反例及解释强基线可保留来源证据。保留的签名和元数据影响共识故障后的取证，不能把对简化投影的反例推广到全部共识算法。 [阈值签名](https://crypto.stanford.edu/~dabo/cryptobook/BonehShoup_0_6.pdf) · [取证正文](https://arxiv.org/pdf/2010.06785) |
| Fujisaki；Cachin、Collins、Crain、Gramoli《Anonymity Preserving Byzantine Vector Consensus》 | 公开可追踪环签名的 IEICE 摘要。AVCP 作者正文 §3 的 Trace 关系以及引言的匿名传输条件，作者明确报告 100 节点实验。IACR 早期原论文 PDF 直取 403。 | “正常旁观者看不到身份，双签时公开指认”已有成熟原语和共识组合。AVCP 的完整功能为向量共识，本项目的凭据生命周期单槽、失效和实际原生效果需分别证明。未复现作者实验。 [IEICE 原文条目](https://www.jstage.jst.go.jp/article/transfun/E95.A/1/E95.A_1_151/_article) · [AVCP 作者正文](https://6788543.fs1.hubspotusercontent-ap1.net/hubfs/6788543/2020-ESORICS-Anonymous.pdf) |
| Boneh–Komlo，TAPS；动态私有追踪扩展 | CRYPTO 2022 作者讲义的 Trace(skt, m, σ) 接口及隐私游戏，原 ePrint PDF 直取 403；动态扩展 arXiv 正文入口。 | 主动区分须开封密钥的追踪与 H1 的公开追踪。若采用专属开封信任，两边必须共用该成本和故障假设。其存在不证明无开封方时的全局通信下界。 [会议讲义](https://iacr.org/submit/files/slides/2022/crypto/crypto2022/204/slides.pdf) · [动态扩展](https://arxiv.org/abs/2304.07937) |

补充定位 DISC 2026《Accountable MonadBFT》，官方题录显示投机一致和可问责问题已受研究，暂不引用为同一 H1 结论。 [会议条目](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.DISC.2026.47)

## H2/H3 待核验入口

- AID-Guard、EffectBound、RQ 的固定 v1 正文原件及 SHA 已复验，原研究已给出效果关闭、scope 归责、独立支持与真实 Provider 证据条件。H2 还需检查 PRC、CRSet 与 WAVE 如何绑定私有状态、最新根及验证周期，以免把资格查询改进误作原生效果改进。 [既有正文差分](../DCL-R6-Closure-Separation/GSTAR_MIMICRY_AND_LITERATURE.md) · [PRC 官方摘要与论文入口](https://www.usenix.org/conference/usenixsecurity26/presentation/edalatnejad) · [CRSet 预印本](https://arxiv.org/abs/2501.17089)
- Kintsugi 作者全文入口、Pythia、PALPAS 和 Horcrux 已定位。H3 将分别验证恢复密码、复原同一数据密钥、最新状态锚和授权替换由哪一方提供。搜索结果仅用于定位。 [Kintsugi](https://arxiv.org/abs/2507.21122) · [Pythia](https://www.usenix.org/conference/usenixsecurity15/technical-sessions/presentation/everspaugh) · [PALPAS](https://arxiv.org/abs/1506.04549) · [Horcrux](https://arxiv.org/abs/1706.05085)

---

## H2 已核对的原文

2026-11-18 定向读取论文的认证关系、更新合同、时间与信任条款。检索问题聚焦 private record certification、multi-authority atomic snapshot、credential revocation freshness 和 provider-side effect closure。下表区分作者证明和原型报告与本项目的纸面结论。

| 来源原件 | 核读范围与差分 |
| --- | --- |
| EdalatNejad 等，USENIX Security 2026，PRC | 官方正文 §4.1–4.2、§5.1。多个 RA 共同维护一个逻辑撤销库，复制一致性留在论文合同外。证书绑定记录与辅助数据，作者分别给出不可伪造、隐私威胁模型。实际撤销部分追求数秒短有效窗，客户端与验证者均离线达不到其目标。状态认证可用在 G* 的每个来源，但不证明独立自治域的有效交叠或提交时的外部效果。作者性能数据照原范围引用，本文未复现。 [官方正文](https://www.usenix.org/system/files/usenixsecurity26-edalatnejad.pdf) |
| CRSet，arXiv:2501.17089v3 | §3.1 角色、§4.2 容量填充、§4.3 规则周期发布及实验定位。目标包含撤销生态的发行方元数据隐私，周期发布使 RP 读取制定快照。实际独立域的变动至何时生效须按各自合同证明。它不能替代本纸面模式的任意点读，也不能给外部 Provider 增加原子效果提交。 [固定 v3 正文](https://arxiv.org/html/2501.17089v3) |
| WAVE，USENIX Security 2019 | §6.1 原文给出承诺、持有者公开撤销秘密、无对象证明与 merge-promise deadline，允许带有时间戳的签名无对象证明。这个结构支持独立验证跨域授权链，也明确实际保鲜条件。若用 WAVE 自身共同认证地图代替 H2 的两个独立实时写域，须先证明两者来自同一原生事实。 [作者正文](https://www.samkumar.org/papers/wave_security2019.pdf) |
| Afek、Attiya、Dolev、Gafni、Merritt、Shavit，JACM 1993 | §3 的 double collect、Observation 1–2 与 Lemma 3.1。成熟的版本稳定双收集证明快照，写内携带快照进一步提供等待自由方案。可比 G* 无需承诺照搬全表双读，本题只求正向同刻合取和稳定路径完成。与本文精确收费的单域点读子模型对齐处已在证明中列出，未将其写侧语义免费计入。 [作者 PDF](https://groups.csail.mit.edu/tds/papers/Shavit/JACM93.pdf) |
| AID-Guard、EffectBound、RQ 固定 v1 | 重验正文中 AID-Guard 的提交绑定／原生终态化，EffectBound 的 frontier adequacy／授权二世界阻塞，RQ 的独立支持、sink fence／不透明性结论。它们的提交保护、叶端覆盖和责任信任均不可由只读资格包代替；它们也没有给本项目实际 P0 补出控制能力。现有 G* 可组合这些原语。 [固定全文审计和定位](../DCL-R6-Closure-Separation/GSTAR_MIMICRY_AND_LITERATURE.md) |
| Finality-Bound Revocation，draft-das-finality-bound-revocation-00 | IETF 个人草案 §8 区分最终提交的完整中介及原子／等价排序与允许陈旧的、较弱的效力。直接接近 H2 的效果边界，文档处于草案状态。 [草案](https://datatracker.ietf.org/doc/html/draft-das-finality-bound-revocation-00#section-8) |

下一研究方向已取得 Kintsugi 作者正文的 §2 威胁模型入口。已定位其恢复节点可离线／诚实但好奇的条件与刷新份额不改变联合秘密的明示要求。下一轮区分恢复同一密钥、选取最新可信代次和终止旧权限，从换设备时间点到本地旧授权的原生证据都要单独建模。 [剑桥机构库正文](https://api.repository.cam.ac.uk/server/api/core/bitstreams/bc37adab-7a49-41f7-b006-9d01e0eb7b49/content)

---

## H3 直接证据与未取得的合同

2026-11-18 定向搜索了 password-authenticated recovery、post-recovery state、rollback-resistant enclave、Byzantine dissemination quorum 和 reconfiguration / slow reader。以下判断基于原文的作用域。真实部署和第三方独立复现实验为 0。

| 来源原件 | 核验定位及与 H3 的关系 |
| --- | --- |
| Ma、Kleppmann，Kintsugi | 剑桥机构库正文 §2、§3.2、§3.3 的相关段落。多个独立恢复节点用门限 OPRF、可用的加密备份和口令恢复秘密；份额刷新保留联合秘密。正文明确现有原型未实现需用于 Byzantine 恢复的其余协议，DHT 发现本身不提供完整性保护。阈值密码恢复支持 H3 的共同背景，不能作为 H3 修正轮的四域最新代次接口或抗恶意份额实测。 [原文](https://api.repository.cam.ac.uk/server/api/core/bitstreams/bc37adab-7a49-41f7-b006-9d01e0eb7b49/content) |
| Everspaugh 等，Pythia | 作者正文摘要与可验证部分盲 PRF、批量更换旧 PRF 值的相应技术定位。提供加固和轮换组件及作者原型测量。服务端 PRF 值轮换没有给出跨两个外部服务的当前委托或实际停止状态。 [作者 PDF](https://www.cs.cornell.edu/~rahul/papers/Pythia.pdf) |
| PALPAS、Horcrux | PALPAS 正文盐轮换和 Salt Synchronization Service 部分为从同高熵秘密导出凭据和联机同步盐。Horcrux v2 §3.2、§4.2 与 §5 的多 keystore、威胁边界和作者性能实验。两者都给凭据材料处理成熟组件。自治见证核验全设备丢失后的当前授权代次仍须由相应协议合同承担。 [PALPAS](https://arxiv.org/pdf/1506.04549) · [Horcrux](https://arxiv.org/pdf/1706.05085v2) |
| Connell 等，SVR3，OSDI 2024 | 官方正文 §3.2 与 §5 的软件／硬件回滚范围、异构可信硬件域、supermajority 与 promise round。作者报告实际部署空间与恢复表现，恢复记录和猜测计数的新鲜性已有强相关结构。旧 Agent 原生授权生效边界不由该论文的恢复系统自动承担。H3 不把其可信硬件免费放入任一方。 [官方正文](https://www.usenix.org/system/files/osdi24-connell.pdf) |
| Malkhi–Reiter；Attiya、Bar-Noy、Dolev | Malkhi–Reiter 正文的自验信息、正确交叠以及选择最大时间戳。ABD 正文 Lemma 4.5 等说明读写门限与并发区分，二者故障和读写协议不同。H3 的三份读应答设计可由成熟传播 quorum 提供。重叠恢复角色和计入静默请求的具体比较已在本研究单独给出。 [Byzantine Quorum Systems](https://users.ece.cmu.edu/~reiter/papers/1998/DC.pdf) · [ABD](https://groups.csail.mit.edu/tds/papers/Attiya/JACM95.pdf) |
| Kuznetsov–Tonkikh；TUF v1.0.37 | 前者正文的 forward-secure 关键步骤和 slow reader 两阶段保护，后者规范 §5.3–5.6 的根密钥连续、版本、过期和存储策略。本研究的固定同一配置、无进行中更新不需要免费复制它们的解决条件，也不据证明代替动态配置的状态。 [DISC 正文](https://drops.dagstuhl.de/storage/00lipics/lipics-vol179-disc2020/LIPIcs.DISC.2020.27/LIPIcs.DISC.2020.27.pdf) · [TUF 规范](https://theupdateframework.github.io/specification/latest/) |
| 2026 预印本 SoK；RQ | SoK §5.1、§5.4、§10.4 已明确区分恢复秘密与恢复控制权，并把换钥、份额、旧帮助方等作为后恢复问题。RQ v1 §4.6 和 Theorem 11 区分根截止、真实 sink fence 和观察不透明。二者不足以证明新问题存在严格分离，也说明把“恢复可解密”独立于“有效新权威”作为分类已经有直接先例。 [SoK 原文](https://arxiv.org/html/2608.07104) · [RQ v1](https://arxiv.org/html/2609.21284v1) |

检索尚未穷尽全球专利、机构内部系统和未公开研究。H1 的 SecureVault 原文取回限制仍在，不能以缺全文推断其没有相同设计。当前 NO_GO 的决定性依据是明确反例与 G* 等成本构造。 [对抗性裁决](BASELINE_ADVERSARIAL_REVIEW.md)

---

## 新边界中的成熟原生原语

2026-11-18 定向核对 etcd 与 Kafka 官方文档。对象是成熟原生合同可以供候选和 G* 共用的范围，没有取得项目部署证据。

| 可复用素材 | 已核验的作用域 |
| --- | --- |
| etcd v3.6 认证与 KV 事务 | 文档要求线性化写的权限检查进入 apply 顺序，事务可以组合条件与对同一 KV 存储的写。已完成 KV 操作具有规定耐久性，同一事务可含多个写但只分配一个 revision。超时等结果仍可能未知。该规则限一个 KV／权限排序域，不能扩展为两个管理员独立的提交源，也不能保护外部业务效果或容忍未建模的 Byzantine 控制。 [认证设计](https://etcd.io/docs/v3.6/learning/design-auth-v3/) · [事务](https://etcd.io/docs/v3.6/learning/api/#transaction) · [耐久与序列](https://etcd.io/docs/v3.6/learning/api_guarantees/) |
| Kafka 4.4 producer 事务 | 官方 API 明示 `initTransactions()` 处理使用同一 `transactional.id` 的旧实例事务，取得后续消息使用的 producer id 和 epoch。已开始完成的旧事务仍可能等到完成；错误、超时与成功应分别处理。该原语的语义限已绑定 Kafka 事务身份及其实际原生提交，不自动停止消费者在外部服务造成的效果。仍需逐部署确认权限、身份映射与实际可见的提交／拒绝证据。 [官方 API](https://kafka.apache.org/44/javadoc/org/apache/kafka/clients/producer/KafkaProducer.html#initTransactions()) · [KIP-98](https://cwiki.apache.org/confluence/pages/viewpage.action?pageId=67642257) |

这些材料把未来可用的控制面具体化，尚未证明本项目已选定或拥有任何一处这样的部署。使用成熟系统的选定场景必须对候选和 G* 采用相同版本、入口和权限。 [当前项目边界核对](NOVELTY_PROBLEM_STATEMENT.md)

---

## Kafka 的直接实证先例

EffectBound v1 §V-C 已评估 Kafka 4.3.1 的具体效果边界。作者范围是固定 broker/controller 集合、单一授权主体与 topic 的同步非事务 append。已应用 ACL 删除所支持的未来使用关闭仍可能早于在途 append 真正终止。作者为已授权工作建立 Effect Fence 并报告该配置的实验结果。本项目用它核对收据的作用域。上一轮核对的 Kafka 4.4 事务 producer fence 与该非事务试验须各按自己的合同引用。跨 Provider 应用效果、独立委员会恢复及当前持久写记录仍待证。 [EffectBound v1 §V-C](https://arxiv.org/html/2609.02866v1) · [项目固定来源索引](../DCL-R6-Closure-Separation/evidence/PAPER_SOURCE_LOCK.json)

Keycloak 与 Casdoor 的同批历史实测补足两个实际认证面的来源，效果证据仍需由已选定的原生业务提交面各自提供。 [历史部署作用域](../../../auth-lifecycle/docs/experiments/AUDIT.md) · [原件级回读](evidence/DUAL_PROVIDER_SURVEY_READBACK.json)
