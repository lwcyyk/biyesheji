# 可证伪主张与代价保持模拟

## 范围与证据标签

DCL-R6-Research-Bottleneck-Breakthrough，2026-11-17，Asia/Shanghai。ANALYZED：本会话只读源级/文献/数学审查；外部独立复核与动态实验均0。PROVED仅标静态字节核验或所声明数学模型中的证明；CONDITIONALLY_PROVED列明前提，COUNTEREXAMPLE_FOUND区分纸面执行与真实运行，HYPOTHESIS/UNPROVEN/NOT_AUTHORIZED保持各自含义。本轮没有候选实现、原工程修改、模型/参考导入运行、WSL/容器/服务、动态计量、预算或T0。

**裁决：SEPARATION_NOT_ESTABLISHED；NO_SEPARATION_FOUND。** [SEPARATION_CLAIM.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-Research-Bottleneck-Breakthrough/SEPARATION_CLAIM.json)。

候选取实际D1责任保全接管＋D2部署资格证书。输入族I(n,f,h,b,tau)：n≥1个A已放行但结果未知attempt，另有独立当前批准B；旧/新各3f+1节点，签名生命周期失陷≤f，h有限，tau为任意允许分区/延迟，b为一次原生查询最多证实的独立lineage数。全部请求、原生接受/效果、授权来源、旧秘密披露、B前缀支持与清理义务相同。完整定义和可推翻条件在机器主张中。

主指标沿冻结SEPARATION_GATE的C_N：实际原生API尝试，包含失败、重试、查询、配置、验证、B完成和清理。C_communication、C_storage与字节×时间、C_coordination、C_recovery、C_trusted均作为约束/次指标报告。模型资源visit数量N_FO是另一计量，不能与C_N混算。

待反驳预测H：候选携带RHO能省去至少n次G的额外重发/枚举。允许G采用完整状态表、缓存、差分、阈值、持久outbox、同等native cutoff和相同求解优化。若G无需额外重发或枚举，H即被推翻。

## T-SIM：既有转换类的构造性反驳

关系Rel把DCL的Grants/Intents/Quota/Req/Obl/Hist/CreatorCaps/Claims分别映射到标准可串行化的状态行、唯一索引、持久outbox及append-only lineage；成员/Seal/Ready链映射到相同BFT底座上的有序状态和完整快照。初态逐字段相同。

对有限trace长度归纳：Q命令在同一BFT服务上按同顺序作相同守卫与状态更新；native/env步骤用相同接口和故障/观察耦合；state transfer搬同一已登记对象集，缓存双方同开；grant/来源/预算/UNKNOWN保持。每个native尝试在两侧一一对应且同单位费用，故C_N(G,trace)=C_N(DCL,trace)。纯复制/签名步骤费用单列，并可选相同实现。

所以“通用复制需要额外native调用才能携带登记责任”的必要代价主张被一个可行等费G反驳。这个结论限定已有转换及主指标；通用SMR表达能力无法单独排除未来专用求解算法的CPU/字节改进。实际DCL没有提供此类新算法的必要下界和优势上界。

外部隐藏历史也有相同观察界：w0无私下子材料，w1有失陷E1直接派生但Q/已取证观察一致；任何只读这些观察的算法在两世界作相同决定。要同时安全声明全部原生关闭，需增加真实截止/完整证据或保留UNKNOWN；给候选的额外能力同样给G。

主动反驳项：普通复制补全RHO、缓存/差分传输、阈值聚合、可信日志、成熟动态BFT、外层监督、精确原生截止均对双方开放。仅增加候选信任或减少其覆盖/清理的比较被判无效。潜在新问题留给“原生证据宽度与选择性关闭查询下界”，目前HYPOTHESIS且有EffectBound/RQ直接先例。

FO-P1=USER_APPROVED_SCOPE_ONLY；FO-P2=BLOCKED_NOT_EFFECTIVE；FO-P3=PREPARED_NOT_SUBMITTABLE；FORMAL_ONLY_RESOURCE_GATE=NOT_OBTAINED；FORMAL_ONLY_STATUS=UNRUN_PERMISSION；F1/F4=UNRUN_RESOURCE_GATE；RESOURCE_GATE_PASS=NOT_OBTAINED；PASS_FORMAL_ONLY=[]；PASS_BOUNDED=[]；P2-7/P2-9/P2-12=UNDECIDED，四批准/生效标志false；STRICT_SEPARATION_INSTANCES=0；IMPLEMENTATION_GATE=CLOSED。
