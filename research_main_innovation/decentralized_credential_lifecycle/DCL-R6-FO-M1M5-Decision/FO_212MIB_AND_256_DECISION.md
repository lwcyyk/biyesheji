# 212MiB与256文件最终合同裁决

## Material Passport

DCL-R6-FO-M1M5-Decision；M1M5/review-1；2026-11-17，Asia/Shanghai。ANALYZED：只读源级/数学/合同审查；当前会话自检，无外部独立审稿或动态资格证据。92原输入、9相关源码、64冻结材料已作一次摘要核验；旧输入内容与业务源码保持。模型/REF/变异/重放/WSL/平台查询0，新增运行机制代码0。旧11,731历史摘要核验继承前序已完成审计，本阶段锁定上一交付154文件，保护基线共11,885文件；本阶段执行写范围仅为新研究目录及导航前缀。

**主裁决：CAPACITY_REQUIRES_NEW_CONTRACT。** 对应上轮C/FO_OUTPUT_BOUND_UNRESOLVED_EXACT；完整实际字节、文件、访问上界仍null。[CAPACITY_DECISION.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-M1M5-Decision/evidence/CAPACITY_DECISION.json)

|量|值|证据意义|
|---|---:|---|
|完整声明工作N_min|223607|前序条件下界；失败提前退出的尝试可低于它|
|旧scalar J_min=367N|82063769|完整成功标量事务两行保留时间/身份等原字段|
|B_min|82305250|原92输入及其他已知最低原件一并计入|
|212MiB政策|222298112|原值保持；已知下界留139992862bytes|
|旧cut J条件上界|401077818|477N+477覆盖一个失败事务尾；超过cap仍不足以证明实际超额|
|完整B_max/F_max/N_max|null|新实际全量工作/profile未闭合|
|拟议CAT222|222|实施/格式/封闭writer全部成立的条件数，当前实现max继续null|

三项条件矛盾必须限定范围：

1. 全部223607声明访问＋旧原始journal归raw64MiB时，82063769>67108864，差14954905bytes；即使允许raw64＋metadata4，仍差10760601。ceil(J_min/MiB)=79仅为journal下界的整数MiB需求，其他结果/流/临时/ZIP仍另计。
2. 若合同要求完整保存百万次旧scalar成功前缀，最低367000000，超过212MiB 144701888bytes。实际冻结模型是否走到百万没有本轮见证。
3. CAT222若选择全原件ZIP_STORED，64MiB的payload空间最多66978306；完整journal单独已超。压缩编码、分包或留存方式须显式审议，平均压缩率不提供硬保证。

这些均为明确归属/格式/完成义务下的合同冲突。冻结输入族实际聚合212MiB或256必超反例仍null；当前宽上界超过cap也保持其上界含义。

最小必要决定：先审A+V1与P2-7/9/12原则；明确journal原件归属及codec，逐字节恢复原字段/时间/失败尾；若调整子池需给新的精确分配，212MiB总cap继续保持；选择M2/M3命名/原始流允许环境和超额UNKNOWN规则；审CAT222及metadata/writer目录；绑定M5外层成本及停止义务。

所有提出的数字都有proposal/conditional标记：metadata2221594和capture466944给出可审profile，二者无法填充完整B_max。安全尝试允许因输出限额失败，但硬cap不会证明全部声明工作完成或任意故障下raw全量留存。全故障留存要求需发射/在途/物理可用性保证或新的适用条件审批。

实施前验证必须覆盖实际writer/格式、counter/intent损坏原件、子池/总池双重边界、ZIP及archive.part同存、stream在途、parent故障和真实reap；当前没有有效资格、T0或预算账。

FO-P1=USER_APPROVED_SCOPE_ONLY；FO-P2=BLOCKED_NOT_EFFECTIVE；FO-P3=PREPARED_NOT_SUBMITTABLE；FORMAL_ONLY_RESOURCE_GATE=NOT_OBTAINED；FORMAL_ONLY_STATUS=UNRUN_PERMISSION；PASS_FORMAL_ONLY=[]；RESOURCE_GATE_PASS=NOT_OBTAINED；F1/F4=UNRUN_RESOURCE_GATE；PASS_BOUNDED=[]；B1_BLOCKED_BY_CLOSE_RESERVE；B_reserve/B_B1-close=null；MR_CROSS_INSTANCE_ADMISSION=PROPOSED_NOT_EFFECTIVE；STRICT_SEPARATION_INSTANCES=0；IMPLEMENTATION_GATE=CLOSED。
