# 强通用基线与可证伪分离审查

## Material Passport

DCL-R6-B1-StorageWitness-Decision；B1-StorageWitness-Decision/review-1；2026-11-16，Asia/Shanghai。ANALYZED：冻结源码、已保存执行原件、条件代数及合同裁决。本轮目标模块导入、WSL、动态故障、F1/F4执行均为0。历史观测与当前条件推论分别标注。

**COVERED_BY_G；预测严格差距0；STRICT_SEPARATION_INSTANCES=0。** [BASELINE_G_AND_SEPARATION.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-B1-StorageWitness-Decision/evidence/BASELINE_G_AND_SEPARATION.json)

输入族I(n,a,r)：主日志达上限，main/cursor已耐久，外部允许写者消耗共享FS剩余可分配资源，C09进入异常，Root owner在waitpid保存前失效，Receiver随后退出；要求存活observer/provider保存其合法取得的最低事实。具体实例取n=256、可用inode初值1，外部写者消耗该1个inode，STOP此前缺席。该实例复现现有物理缺口；Root在waitpid前失效时，精确子进程code可保持UNKNOWN，任何候选都需尊重来源边界。

共同故障模型明确保留一个正确且存活、获调度的可信观察与存储路径。度量向量为：可保证原始必要字节、保护物理容量、可信主体/职责、新常驻进程数、持久提交/屏障次数、独立故障域和最坏关闭工作。物理字节与代码复杂度等指标分别比较，避免通过额外TCB换取可用性后遗漏信任成本。

最强通用G允许成熟方法的标准组合：有界预分配WAL/固定槽、受保护独立物理区、受信独立日志存储、身份绑定的父级waitpid/pidfd/manager观察、幂等关闭和标准持久化收据。比较双方使用相同backend、权限、故障假设、原件完整性与生存TCB要求。

|候选|具体G构造|预测严格差距|迫使G更贵的具体实例|
|---|---|---|---|
|K1|instantiate G with the identical provider, allocation/exclusion, observer identity/lifecycle, receipt fields and barriers; same captured bytes/space/principals/domains/work|0|null|
|K2|instantiate G with the identical provider, allocation/exclusion, observer identity/lifecycle, receipt fields and barriers; same captured bytes/space/principals/domains/work|0|null|
|K3|instantiate G with the identical provider, allocation/exclusion, observer identity/lifecycle, receipt fields and barriers; same captured bytes/space/principals/domains/work|0|null|

构造理由：把候选选用的同一provider、分配/exclusion、observer、字段和barrier交给G，即得同保证、同物理容量、同可信主体和同提交次数的一个标准实例。该匹配构造足以反驳当前的严格优势主张；它没有声称最优实现或实测性能。K0的失败只能说明未配置保障的现有组合有缺口，无法证明成熟G必须付更高代价。

未来可证伪门：先指定单一或明确偏序指标，再给出同保证、同假设、同完整原件要求下，任意允许的最强G都付更高必要代价的具体实例及证据。当前这一实例缺席。工程合同草案可以继续审议，候选机制实现门维持CLOSED；本轮实现代码0。

RESOURCE_GATE_PASS=NOT_OBTAINED；F1=UNRUN_RESOURCE_GATE；F4=UNRUN_RESOURCE_GATE；MR_CROSS_INSTANCE_ADMISSION=PROPOSED_NOT_EFFECTIVE；STRICT_SEPARATION_INSTANCES=0；PASS_BOUNDED=[]；IMPLEMENTATION_GATE=CLOSED。
