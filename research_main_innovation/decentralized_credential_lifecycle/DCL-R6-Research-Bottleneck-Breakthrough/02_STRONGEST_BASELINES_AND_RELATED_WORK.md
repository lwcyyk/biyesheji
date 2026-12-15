# 强通用基线与直接相关工作

## 范围与证据标签

DCL-R6-Research-Bottleneck-Breakthrough，2026-11-17，Asia/Shanghai。ANALYZED：本会话只读源级/文献/数学审查；外部独立复核与动态实验均0。PROVED仅标静态字节核验或所声明数学模型中的证明；CONDITIONALLY_PROVED列明前提，COUNTEREXAMPLE_FOUND区分纸面执行与真实运行，HYPOTHESIS/UNPROVEN/NOT_AUTHORIZED保持各自含义。本轮没有候选实现、原工程修改、模型/参考导入运行、WSL/容器/服务、动态计量、预算或T0。

**选择G*：同一BFT状态机底座＋持久授权/工作流/outbox＋完整lineage/UNKNOWN状态＋同一原生接口、观察与认证快照。** 当前原生调用指标上的分离必须击败此组合。中央ACL、单Raft、每消息上链或只检查静态保管的方案仅作组件对照，不作为容易取胜的弱基线。

检索截至2026-11-17，使用公开题名/问题词，在官方会议/标准/作者及机构页面定向核验；公开预印本按预印本引用。未进行全球穷尽查重，检索未见不能排除先例。全文缺口、DOI/官方URL、威胁/结构/保证、通信/存储与恢复成本见[RELATED_WORK_CORPUS.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-Research-Bottleneck-Breakthrough/RELATED_WORK_CORPUS.json)；未知成本保留null或明确未读，未从摘要虚构渐近界。检索记录：[WEB_RETRIEVAL_LOG.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-Research-Bottleneck-Breakthrough/evidence/WEB_RETRIEVAL_LOG.json)。

|来源|作者/年份/渠道|本轮实际读取范围|对创新主张的作用|
|---|---|---|---|
|[B01 OAuth 2.0 Token Revocation](https://www.rfc-editor.org/rfc/rfc7009)|T. Lodderstedt, S. Dronia, M. Scurtescu；2013；IETF RFC7009|standard text §2.1/2.2|covers token revocation component;complete distributed lineage outside scope|
|[B02 OAuth 2.0 Token Introspection](https://www.rfc-editor.org/rfc/rfc7662)|Justin Richer；2015；IETF RFC7662|standard text §2/4|covers current status;not effect-frontier stop|
|[B03 OAuth 2.0 Demonstrating Proof of Possession (DPoP)](https://www.rfc-editor.org/rfc/rfc9449)|Daniel Fett, Brian Campbell, John Bradley, Torsten Lodderstedt, Michael Jones, David Waite；2023；IETF RFC9449|abstract/intro verified;no full security-proof audit|covers sender binding;extra complete mediation not free|
|[B04 Practical Byzantine Fault Tolerance](https://static.usenix.org/events/osdi99/full_papers/castro/castro_html/node4.html)|Miguel Castro, Barbara Liskov；1999；OSDI|§4 deterministic SMR and normal-case text|covers replicated authority;RHO semantics need application state|
|[B05 In Search of an Understandable Consensus Algorithm (Extended Version)](https://raft.github.io/raft.pdf)|Diego Ongaro, John Ousterhout；2014；USENIX ATC/extended report|official PDF first page,model/membership scope|crash-only comparison;BFT needed for DCL f adversarial nodes|
|[B06 Zanzibar: Google’s Consistent, Global Authorization System](https://www.usenix.org/conference/atc19/presentation/pang)|Ruoming Pang, Ramon Caceres, Mike Burrows, Zhifeng Chen, Pratik Dave, Nathan Germer, Alexander Golynski, Kevin Graney, Nina Kang, Lea Kissner, Jeffrey L. Korn, Abhishek Parmar, Christina D. Richards, Mengzhi Wang；2019；USENIX ATC|publisher abstract/metadata;full-paper complexity not re-audited|strong ACL baseline;native in-flight effects need separate profile|
|[B07 Macaroons: Cookies with Contextual Caveats for Decentralized Authorization in the Cloud](https://www.ndss-symposium.org/ndss2014/ndss-2014-programme/macaroons-cookies-contextual-caveats-decentralized-authorization-cloud/)|Arnar Birgisson, Joe Gibbs Politz, Ulfar Erlingsson, Ankur Taly, Michael Vrable, Mark Lentczner；2014；NDSS|official abstract/metadata only|delegation alone is mature;no inference about complete unknown native work|
|[B08 WAVE: A Decentralized Authorization Framework with Transitive Delegation](https://www.usenix.org/conference/usenixsecurity19/presentation/andersen)|Michael P Andersen, Sam Kumar, Moustafa AbdelBaky, Gabe Fierro, John Kolb, Hyung-Sin Kim, David E. Culler, Raluca Ada Popa；2019；USENIX Security|publisher abstract/metadata only|direct decentralized authorization comparator;native effects remain separate|
|[B09 Foundations of Dynamic BFT](https://www.ieee-security.org/TC/SP2022/program.html)|Sisi Duan, Haibin Zhang；2022；IEEE S&P|official venue+author metadata;https://eprint.iacr.org/2022/597.pdf returned403|Tsinghua-affiliated direct domestic/international prior;do not claim D1 first dynamicBFT|
|[B10 Asynchronous Reconfiguration with Byzantine Failures](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.DISC.2020.27)|Petr Kuznetsov, Andrei Tonkikh；2020；DISC;2022 Distributed Computing extension|publisher abstract/bib;proof body not read|strong alternate construction;no false disjoint-quorum shortcut|
|[B11 Certificate Transparency Version 2.0](https://www.rfc-editor.org/rfc/rfc9162.html)|B. Laurie, E. Messeri, R. Stradling；2021；IETF RFC9162 Experimental|official text intro/structures|audit hash/log does not replace missing raw or external-state completeness|
|[B12 Bitstring Status List v1.0](https://www.w3.org/TR/2025/REC-vc-bitstring-status-list-20250515/)|Manu Sporny, Dave Longley, Mike Prorock, Mahmoud Alkhraishi；2025；W3C Recommendation|recommendation status/intro|mature VC status baseline;not same as old bearer/effect closure|
|[B13 AID-Guard: Stateful Authorization for Delegated Agent Effects](https://arxiv.org/html/2608.21159v1)|Yingzhe Tong, Leyu Dai, Songhui Guo；2026；arXiv preprint|abstract,§III-E/F,§IV assumptions and proof sketches|direct overlap with D1 UNKNOWN/quota/evidence;not all-native unconditional guarantee|
|[B14 Authorization Revocation for Long-Running AI Agents: Root-Scoped Quiescence under Delegation and Asynchronous Execution](https://arxiv.org/html/2609.21284v1)|Genliang Zhu, Chu Wang；2026；arXiv preprint|abstract,formal-model/assurance sections located;partial text review|direct overlap with independent-B support and transferred obligations|
|[B15 When Does Authorization End? Effect Closure at Provider Boundaries](https://arxiv.org/html/2609.02866v1)|Igor Santos-Grueiro；2026；arXiv preprint|abstract/§I–III/appended contract TOC;partial text review|direct overlap with D2 native boundary/realisability;no new global priority claim|
|[B16 SC-A2A Gateway: A Blockchain-Powered Gateway for Session Grants and Audit in Agent-to-Agent Collaboration](https://pure.korea.ac.kr/en/publications/sc-a2a-gateway-a-blockchain-powered-gateway-for-session-grants-an/)|Hyunwoo Kim, Mpyana Mwamba Merlec, Inseong Jeon, H. P. In；2026；IEEE Access14:163751–163772|publisher/affiliation metadata+abstract;IEEEfulltext inaccessible|stronger than per-message-chain strawman;do not infer exact RHO coverage|
|[B17 AccuRevoke: Enhancing Certificate Revocation with Distributed Cryptographic Accumulators](https://thanghoang.github.io/publication/25_sp_accurevoke/)|Munshi Rejwan Ala Muid, Taejoong Chung, Thang Hoang；2025；IEEE S&P|author abstract/metadata;full proof not read|mature optimized revocation comparator;certificate status vs arbitrary derived effects separated|
|[B18 Do You Need a Receipt? Anonymous Credential Revocation at Continental Scale via Private Record Certification](https://www.usenix.org/conference/usenixsecurity26/presentation/edalatnejad)|Kasra Edalatnejad, Sebastian Faust, Jonas Hofmann, Philipp-Florens Lehwalder, Thomas Schneider；2026；USENIX Security3179–3198|official abstract/metadata;full protocol proof not read|new2026 comparator included;privacy/function contract differs from native closure|


PBFT底座支持确定性复制状态和认证checkpoint；新增应用字段不会自动形成比SMR更强的新共识。Raft只匹配崩溃范围，Byzantine场景用G*的BFT变体。阈值签名/受保护使用可同等给双方，签名聚合不会恢复未知原生事实。CT/区块链能绑定已登记日志，缺失raw或未登记外部事件依然需要额外证据。

AID-Guard、Root-Scoped Quiescence、EffectBound是非常直接的2026近邻：分别涉及带费UNKNOWN/终态恢复、来源支持与在途责任、原生边界可实现性。它们的实验结果属于作者报告，当前项目没有复现实验，也未借其结果给DCL授予通过。SC-A2A已可核正式DOI10.1109/ACCESS.2026.3742942及机构摘要，全文仍不可访问，复杂度/未知责任细节继续未决。Dyno已核官方S&P2022与作者来源，PDF403；其具体定理未被导入DCL证明。

PRC与AccuRevoke提示撤销通信已有强密码学优化；匿名性、状态证明和原生效果关闭的功能目标不同，无法直接横比吞吐。OAuth撤销传播/内省缓存窗口与DPoP持钥假设同样保留，完整G允许使用这些成熟优化。

G*是功能与假设可比较的强构造，全球最优算法/真实Provider最少调用数仍BASELINE_LOWER_BOUND_UNPROVEN。后续CPU/通信/字节差距需另外证明，C_N等值只裁决其自己的主指标。

FO-P1=USER_APPROVED_SCOPE_ONLY；FO-P2=BLOCKED_NOT_EFFECTIVE；FO-P3=PREPARED_NOT_SUBMITTABLE；FORMAL_ONLY_RESOURCE_GATE=NOT_OBTAINED；FORMAL_ONLY_STATUS=UNRUN_PERMISSION；F1/F4=UNRUN_RESOURCE_GATE；RESOURCE_GATE_PASS=NOT_OBTAINED；PASS_FORMAL_ONLY=[]；PASS_BOUNDED=[]；P2-7/P2-9/P2-12=UNDECIDED，四批准/生效标志false；STRICT_SEPARATION_INSTANCES=0；IMPLEMENTATION_GATE=CLOSED。
