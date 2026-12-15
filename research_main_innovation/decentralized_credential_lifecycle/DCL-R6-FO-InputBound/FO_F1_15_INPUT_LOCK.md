# F1十五输入真实SHA与有限域锁

## Material Passport

DCL-R6-FO-InputBound；FO-InputBound/review-1；2026-11-17，Asia/Shanghai。STATIC_DATA＋SOURCE_BOUND_ANALYSIS。92份实际JSON已物化；模型、夹具、参考、变异函数调用0，新生成器/adapter/meter/collector/supervisor/journal机制代码0，WSL0。

**15/15 PASS_STATIC。** 输入为原冻结driver期望的params/mutant对象。初态配置和实际INV1…INV8子断言来源均逐项绑定清单，未运行initial。

|recipe|真实文件|bytes|SHA-256|
|---|---|---|---|
|SMOKE_UNKNOWN|[SMOKE_UNKNOWN.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/inputs/F1/SMOKE_UNKNOWN.json)|252|6a3e2477c1ef971c3a5be12f97c0a222dd2f9abf1527d19a6bade27bb4809181|
|RELEASE_EMPTY|[RELEASE_EMPTY.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/inputs/F1/RELEASE_EMPTY.json)|201|3e5964e07c858dcb0f344c9d3c3fd711a7fcd4b9428baa5656165f340f6df58e|
|BRANCH_UNKNOWN|[BRANCH_UNKNOWN.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/inputs/F1/BRANCH_UNKNOWN.json)|276|1ab5c78dd283348632bb0b3ca57744f1c09884b195a456820c3a05f0f1aea85c|
|M_double_child|[M_double_child.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/inputs/F1/M_double_child.json)|284|c10e21975e51731d9f7769fd4e6b4298600cd68aeca378be7765bab6256786f6|
|M_drop_rho|[M_drop_rho.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/inputs/F1/M_drop_rho.json)|256|2f1506ba2adcd750916e1afcb8a68e9236ed38139b60f49751f7218b2fee5efb|
|M_drop_hist|[M_drop_hist.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/inputs/F1/M_drop_hist.json)|257|a600a0fdb7b9dcbce0bf183486175c8f791ddab70b778a0d6c4485dc8af9f7d3|
|M_drop_dedup|[M_drop_dedup.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/inputs/F1/M_drop_dedup.json)|258|558a48a1c6ccaaa9044065da29e4c9db347aa538df707287a2b8641eae6415db|
|M_stale_cache|[M_stale_cache.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/inputs/F1/M_stale_cache.json)|259|cf864a91e9ddb18dda3fcde6afa05886f10b8ec5a7034c6624cb87e0d9ec4731|
|M_reset_budget|[M_reset_budget.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/inputs/F1/M_reset_budget.json)|260|af51911160fb6bfe50c632cd8f5ec26eec671eddc193c9ede089f68e561447e8|
|M_ready_confusion|[M_ready_confusion.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/inputs/F1/M_ready_confusion.json)|263|23e3a421fba080a0b091e811b00026c5657af5cf007fd483d398e4081692a8e2|
|M_rollback|[M_rollback.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/inputs/F1/M_rollback.json)|256|b9a14766d8793bc545db6dbd05e49c03795fc8d4a0098d0dbff7f345dfa7c748|
|M_relabel_origin|[M_relabel_origin.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/inputs/F1/M_relabel_origin.json)|262|d380baf3ea470fdd5b6860855a6abeed3513b9bf3adf0ee22e2cc950dfd2ec5c|
|POST_TAKEOVER_B|[POST_TAKEOVER_B.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/inputs/F1/POST_TAKEOVER_B.json)|327|c259e586be1a1a85e0ca777518787d4e8de59f56b0265d7a9173193ffeb4eac5|
|CHAIN|[CHAIN.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/inputs/F1/CHAIN.json)|297|5f49cf23c0b23c65824b13076e060a79ad13f3034a2ff1bd22c9bccc4e64c5dc|
|RECOVERY_ABORT|[RECOVERY_ABORT.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/inputs/F1/RECOVERY_ABORT.json)|250|1999d08a3075b2a1226dca851a1e494b485c535e40fe4b7f103da81f24b429b0|


各配置O/C/D/E组合、limit=1、empty/allow_business/abort/recovery及business_tasks等类型和值与冻结descriptor一致。每job只有一个模型初态构造入口，具体可达状态数尚未测得。原baseline soft pop12000、mutant8000未降低。

编码状态包含2任务、4attempt槽，实际业务admit只启用t*2首槽，seq界12。INV1实际为activation/genesis唯一性等编码断言；旧论文的全部坏身份/原生PBFT/外部效果域保持原ABSTRACTION_GAP。[F1_FINITE_MODEL_SCOPE.md](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FormalOnly-Admission/F1_FINITE_MODEL_SCOPE.md)

每份清单含对应源码及函数hash、原params、类型树、初态empty或A released/UNKNOWN seed、monitor来源。当前只授予静态输入一致，不授予任何不变量机器通过。[FO_INPUT_92_MANIFEST.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/FO_INPUT_92_MANIFEST.json)

FO-P1=USER_APPROVED_SCOPE_ONLY；FO-P2=BLOCKED_NOT_EFFECTIVE；FO-P3=PREPARED_NOT_SUBMITTABLE；FORMAL_ONLY_RESOURCE_GATE=NOT_OBTAINED；FORMAL_ONLY_STATUS=UNRUN_PERMISSION；PASS_FORMAL_ONLY=[]；RESOURCE_GATE_PASS=NOT_OBTAINED；F1/F4=UNRUN_RESOURCE_GATE；B1_BLOCKED_BY_CLOSE_RESERVE；B_reserve/B_B1-close=null；MR_CROSS_INSTANCE_ADMISSION=PROPOSED_NOT_EFFECTIVE；STRICT_SEPARATION_INSTANCES=0；IMPLEMENTATION_GATE=CLOSED。
