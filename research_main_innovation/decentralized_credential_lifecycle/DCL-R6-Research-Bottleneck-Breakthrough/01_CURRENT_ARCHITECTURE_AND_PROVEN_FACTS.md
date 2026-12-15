# 当前架构、事实与条件证明

## 范围与证据标签

DCL-R6-Research-Bottleneck-Breakthrough，2026-11-17，Asia/Shanghai。ANALYZED：本会话只读源级/文献/数学审查；外部独立复核与动态实验均0。PROVED仅标静态字节核验或所声明数学模型中的证明；CONDITIONALLY_PROVED列明前提，COUNTEREXAMPLE_FOUND区分纸面执行与真实运行，HYPOTHESIS/UNPROVEN/NOT_AUTHORIZED保持各自含义。本轮没有候选实现、原工程修改、模型/参考导入运行、WSL/容器/服务、动态计量、预算或T0。

**当前可确认的是条件架构和静态论证；完整分布式部署、有限模型结果及严格原创性仍待证。** 事实台账[FACT_LEDGER.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-Research-Bottleneck-Breakthrough/FACT_LEDGER.json)，源/假设锁[SOURCE_AND_ASSUMPTION_LOCK.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-Research-Bottleneck-Breakthrough/SOURCE_AND_ASSUMPTION_LOCK.json)。本轮核验82份架构/合同来源、9份正式源码、64冻结运行对象及原92输入241025bytes；没有把字节可核验当作系统正确性证明。历史目录以清单追溯，重复打包副本和行政迭代未充任新增技术证据。

架构真实边界：用户U签可读批准；Agent可恶意；多域Q排序授权/预算/责任；E协调执行；V/Gate按具体保密和完整中介profile保护使用；Provider按原生合同接受/派生/排空；验证者/关闭者需要真实来源/范围/因果证据。现存单机SQLite/M6历史不等于跨管理域PBFT部署。角色、I/O、攻击者、网络、状态、安全目标与费用完整展开于[ARCHITECTURE_CANDIDATES.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-Research-Bottleneck-Breakthrough/ARCHITECTURE_CANDIDATES.json)。

|候选|真实设计来源|解决对象|分类/验证程度|
|---|---|---|---|
|C1 当前用户批准、intent/origin/quota与UNKNOWN接续|D1/PROTOCOL_SPEC.md|阻止重试/迁移重复消耗、来源重标|ARCHITECTURAL_COMBINATION；纸面规格/静态审计|
|C2 RHO+PBFT-SEAL1.1完整状态迁移|D1/BFT_RECONFIGURATION_PROTOCOL.md;DCL-R4/R4_PROTOCOL_REFINEMENT_DELTA.md|跨成员保留旧义务/预算/去重并防双child|ARCHITECTURAL_COMBINATION；纸面规格/静态审计|
|C3 历史能力闭包与原生截止分层|D2/CONFIGURATION_MODEL.md;NATIVE_SEMANTICS_REFINEMENT.md|避免删除本地字段被误认为全部原生关闭|ARCHITECTURAL_COMBINATION；纸面规格/静态审计|
|C4 累计费用观测一致阈值博弈|D2/COST_SEMANTICS_R3.md|修正跨隐藏世界逐段max造成费用假最优|MATURE_ENGINEERING；纸面规格/静态审计|
|C5 保真原件、首次失败阶段与四轴结果|DCL-R6-FO-P2-Principles-Approval/P2_PRINCIPLES_DECISION_RECORD.json|防止部分证据/退出未证被报告完整通过|MATURE_ENGINEERING；纸面规格/静态审计|
|C6 固定Casdoor并发入口与关闭边界审计|R3_NATIVE_ENTRY_CUT_AUDIT.md;DCL-R5/R5_FINAL_DECISION.md|检测refresh/revoke/handler创建竞态与共享B支持冲突|ARCHITECTURAL_COMBINATION；纸面规格/静态审计|


D1保留intent/origin/generation、reserved/charged、attempt/native key、Obl、Hist/MaySeen、CreatorCaps与旧claims。PBFT-SEAL的旧/新委员会可无交集，连接依旧Seal唯一child、认证完整状态和新固定genesis，成员数单独不足以证明。R4进一步分ReadyState与ReadyUse；状态可用和实际秘密使用资格分别验收。

**可核的纸面条件结论**：固定签名生命周期f界、稳定恢复、确定性执行和完整快照下，已有P1–P5论证支持逻辑历史/责任/来源/预算接续；有限精确Post/控制/观察模型下，D2累计费用阈值递推有归纳可靠性和完备性；真实系统的精化、数据/secret/Gate、PBFT实现、原生入口和活性前提仍各自待证。原证明来源：[D1/PROOF_OBLIGATIONS_R3.md](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/D1/PROOF_OBLIGATIONS_R3.md)、[D2/COST_SEMANTICS_R3.md](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/D2/COST_SEMANTICS_R3.md)、[JOINT/R3_COMPOSITION_CONTRACT.md](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/JOINT/R3_COMPOSITION_CONTRACT.md)、[DCL-R5/R5_FINAL_DECISION.md](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R5/R5_FINAL_DECISION.md)。

**已知反例的准确范围**：COST1两个不可区分世界费用(10,0)/(0,10)，同路径总费max10，逐段max误成20并可能选择费用15的策略；这是数学反例。NC1/NC2属于固定源码与事务条件下SOURCE_FEASIBLE调度，当前部署实测仍0。旧quorum钥累计泄露、Release后才Revoke再发送、单Gate B路径在Seal空窗断开，都限定更强主张的适用边界。

P0 legacy bearer下Q可停新Release并保留未知责任；C_native/C_effect需要真实接受/创建/效果前沿控制。历史明文曝光、未登记handler或迟到效果不会被更多Q签名消除。论文应把“已登记责任完整”与“外部全部行为完整”分开。

本轮新增可检查结果：代价保持模拟反驳、带数据下界的紧存储小例、证据宽度查询下界、typed journal表示存在性、原子grant安全归纳与异步停止反例。它们均按限定模型标注，当前原则与任何资源额度都保持原状态。

FO-P1=USER_APPROVED_SCOPE_ONLY；FO-P2=BLOCKED_NOT_EFFECTIVE；FO-P3=PREPARED_NOT_SUBMITTABLE；FORMAL_ONLY_RESOURCE_GATE=NOT_OBTAINED；FORMAL_ONLY_STATUS=UNRUN_PERMISSION；F1/F4=UNRUN_RESOURCE_GATE；RESOURCE_GATE_PASS=NOT_OBTAINED；PASS_FORMAL_ONLY=[]；PASS_BOUNDED=[]；P2-7/P2-9/P2-12=UNDECIDED，四批准/生效标志false；STRICT_SEPARATION_INSTANCES=0；IMPLEMENTATION_GATE=CLOSED。
