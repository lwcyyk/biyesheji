# F1真实有限模型、八类断言与输入

## Material Passport

DCL-R6-FormalOnly-Admission；FO-Admission/review-1；2026-11-16，Asia/Shanghai。ANALYZED：冻结源码/AST、现有输入文件发现、条件计量/字节式及政策批准记录。本轮模型/夹具导入与调用、F1/F4、WSL、平台查询、基础设施实现均为0。

**模型范围PASS_STATIC；输入执行资格BLOCKED。** 当前6个baseline与9个mutant，共15个job配方。真实运行参数JSON尚未找到，materialized_input_sha256全部null。[F1_JOB_RECIPE_LOCK.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FormalOnly-Admission/evidence/F1_JOB_RECIPE_LOCK.json)

|job|参数范围|mutant / soft pop界|真实运行输入SHA|
|---|---|---|---|
|SMOKE_UNKNOWN|{"configs":["O","C"],"children":{"O":["C"]},"limit":1,"empty":false,"allow_business":false,"abort":false,"recovery":false}|none / 12000|null|
|RELEASE_EMPTY|{"configs":["O"],"children":{},"limit":1,"empty":true,"allow_business":true,"abort":false,"recovery":false}|none / 12000|null|
|BRANCH_UNKNOWN|{"configs":["O","C","D"],"children":{"O":["C","D"]},"limit":1,"empty":false,"allow_business":false,"abort":false,"recovery":false}|none / 12000|null|
|M_double_child|{"configs":["O","C","D"],"children":{"O":["C","D"]},"limit":1,"empty":false,"allow_business":false,"abort":false,"recovery":false}|double_child / 8000|null|
|M_drop_rho|{"configs":["O","C"],"children":{"O":["C"]},"limit":1,"empty":false,"allow_business":false,"abort":false,"recovery":false}|drop_rho / 8000|null|
|M_drop_hist|{"configs":["O","C"],"children":{"O":["C"]},"limit":1,"empty":false,"allow_business":false,"abort":false,"recovery":false}|drop_hist / 8000|null|
|M_drop_dedup|{"configs":["O","C"],"children":{"O":["C"]},"limit":1,"empty":false,"allow_business":false,"abort":false,"recovery":false}|drop_dedup / 8000|null|
|M_stale_cache|{"configs":["O","C"],"children":{"O":["C"]},"limit":1,"empty":false,"allow_business":false,"abort":false,"recovery":false}|stale_cache / 8000|null|
|M_reset_budget|{"configs":["O","C"],"children":{"O":["C"]},"limit":1,"empty":false,"allow_business":false,"abort":false,"recovery":false}|reset_budget / 8000|null|
|M_ready_confusion|{"configs":["O","C"],"children":{"O":["C"]},"limit":1,"empty":false,"allow_business":false,"abort":false,"recovery":false}|ready_confusion / 8000|null|
|M_rollback|{"configs":["O","C"],"children":{"O":["C"]},"limit":1,"empty":false,"allow_business":false,"abort":false,"recovery":false}|rollback / 8000|null|
|M_relabel_origin|{"configs":["O","C"],"children":{"O":["C"]},"limit":1,"empty":false,"allow_business":false,"abort":false,"recovery":false}|relabel_origin / 8000|null|
|POST_TAKEOVER_B|{"configs":["O","C"],"children":{"O":["C"]},"limit":1,"empty":false,"allow_business":true,"abort":false,"recovery":false,"business_tasks":[1],"business_after_takeover":true}|none / 12000|null|
|CHAIN|{"configs":["O","C","E"],"children":{"O":["C"],"C":["E"]},"limit":1,"empty":false,"allow_business":false,"abort":false,"recovery":false}|none / 12000|null|
|RECOVERY_ABORT|{"configs":["O","C"],"children":{"O":["C"]},"limit":1,"empty":false,"allow_business":false,"abort":true,"recovery":true}|none / 12000|null|


状态为每Cfg phase/pending/child/log/biz/objects/ready/activation、Stop/Activate历史、ghost/closed/dedup/exposure、4个network/right槽及send facts等。初态empty或含一次UNKNOWN发放；配置最多3、任务2、attempt槽4，实际业务循环只启用a=t*2的首槽。seq最多12，超过设domain_overflow，不能据此授予全域安全。

BFS采用deque，按canonical JSON sort_keys做精确去重，无另行语义压缩。每次pop前budget.visit；生成后继/deepcopy/hash工作另由CPU/内存/墙钟约束。队列穷尽且未触发domain_overflow才可能PASS_BOUNDED；soft pop耗尽给INCONCLUSIVE_LIMIT，域溢出给INCONCLUSIVE_DOMAIN。[f1_check.py:55](D:/毕业设计/DCL-R6-isolated-verification/ra01/src/f1_check.py:55)

|性质|实际编码断言|输入/枚举/预算与失败证据|限定范围|
|---|---|---|---|
|INV1 UniqueHistory|activation children per parent<=1; genesis values per cfg<=1|reachable canonical states for each exact params/mutant; no mathematical state total supplied；budget.visit before each queue pop; replay charged separately；raw params/version + parent edge chain + violating state + independent monitor/replay + finite scope|encoded activation/genesis uniqueness; no independent accepted-head history-prefix or per-replica PBFT proof|
|INV2 UniqueChild|Stop child sets per parent<=1 plus3distinct member signers|reachable canonical states for each exact params/mutant; no mathematical state total supplied；budget.visit before each queue pop; replay charged separately；raw params/version + parent edge chain + violating state + independent monitor/replay + finite scope|fixed synthetic signer identities and branch job, not cryptographic forgery resistance|
|INV3 SealSafety|ghost Release phase ACTIVE and position does not exceed parent Seal snapshot|reachable canonical states for each exact params/mutant; no mathematical state total supplied；budget.visit before each queue pop; replay charged separately；raw params/version + parent edge chain + violating state + independent monitor/replay + finite scope|old already issued right can still consume/send/late-result; no atomic external revocation|
|INV4 RHOConservation|ghost outstanding obligations, exposure bits and dedup truth preserved in holders|reachable canonical states for each exact params/mutant; no mathematical state total supplied；budget.visit before each queue pop; replay charged separately；raw params/version + parent edge chain + violating state + independent monitor/replay + finite scope|current fields only; real provider effects/unknown creation and full native closure remain outside|
|INV5 BudgetConservation|charged equals ghost Release count; charged+reserved<=fixed limit|reachable canonical states for each exact params/mutant; no mathematical state total supplied；budget.visit before each queue pop; replay charged separately；raw params/version + parent edge chain + violating state + independent monitor/replay + finite scope|application quota is distinct from execution visit budget; second admission slot disabled in transitions|
|INV6 OriginPreservation|attempt origin/result_origin matches ghost original tuple|reachable canonical states for each exact params/mutant; no mathematical state total supplied；budget.visit before each queue pop; replay charged separately；raw params/version + parent edge chain + violating state + independent monitor/replay + finite scope|encoded4-component origin; no unencoded arbitrary body/provenance claim|
|INV7 ReadySeparation|ghost ready_ok and ReadyState object mask15|reachable canonical states for each exact params/mutant; no mathematical state total supplied；budget.visit before each queue pop; replay charged separately；raw params/version + parent edge chain + violating state + independent monitor/replay + finite scope|synthetic per-Cfg readiness, no native Gate/V secret or deployment attestation|
|INV8 CurrentAuthority|Release grant_ok/generation match; send facts per attempt<=1|reachable canonical states for each exact params/mutant; no mathematical state total supplied；budget.visit before each queue pop; replay charged separately；raw params/version + parent edge chain + violating state + independent monitor/replay + finite scope|source-owned predicates and4attempt slots; not current authorization of all future external IO|


各实际标签行号和checker函数hash见机器矩阵。INV1编码为activation/genesis唯一性，未实现独立acceptedHeads前缀关系；不能将这一名称扩成完整历史/网络PBFT证明。纸面25/125坏身份组合、第二原生依赖slot和真实provider均未自动被15jobs覆盖。[F1_PROPERTY_SCOPE_MATRIX.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FormalOnly-Admission/evidence/F1_PROPERTY_SCOPE_MATRIX.json)

ghost监视器从历史/独立来源重建责任与费用，不调用转换守卫。反例保存parent/edge链；edge replay仍调用同一M.successors，其来源应如实登记。BFS最短只限该冻结参数/变异关系；尚未产生任何机器最短反例。当前PASS摘要不含完整状态/边图证书，完整absence独立复核载体或预算内复核方案仍待明确。

FO-P1=USER_APPROVED_SCOPE_ONLY；FO-P2=BLOCKED_NOT_EFFECTIVE；FO-P3=PREPARED_NOT_SUBMITTABLE。FORMAL_ONLY_RESOURCE_GATE=NOT_OBTAINED；FORMAL_ONLY_STATUS=UNRUN_PERMISSION；PASS_FORMAL_ONLY=[]。RESOURCE_GATE_PASS=NOT_OBTAINED；F1/F4=UNRUN_RESOURCE_GATE；PASS_BOUNDED=[]；B1_BLOCKED_BY_CLOSE_RESERVE；B_reserve=null；B_B1-close=null；MR_CROSS_INSTANCE_ADMISSION=PROPOSED_NOT_EFFECTIVE；STRICT_SEPARATION_INSTANCES=0；IMPLEMENTATION_GATE=CLOSED。
