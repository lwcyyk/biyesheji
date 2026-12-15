# 源码、逐测试配方与输入执行锁

## Material Passport

DCL-R6-FormalOnly-Admission；FO-Admission/review-1；2026-11-16，Asia/Shanghai。ANALYZED：冻结源码/AST、现有输入文件发现、条件计量/字节式及政策批准记录。本轮模型/夹具导入与调用、F1/F4、WSL、平台查询、基础设施实现均为0。

**源码锁已精确核验；实际输入执行锁BLOCKED。** [FORMAL_SOURCE_LOCK.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FormalOnly-Admission/evidence/FORMAL_SOURCE_LOCK.json)

|实际文件|字节|SHA-256|
|---|---|---|
|f1_model.py|13612|5669c8486d00f56085ef1a69ad7b40c3fc328bd41ae1a8424f1cd68018911d35|
|f1_check.py|5789|1ed89b7da8a03593d49cd91c409e161eb8a118584d8e066423feefbaf6e21645|
|f4_dp.py|4025|a07194f1dbec98efc2932186777f5bdb084012e3d8b5784d9b3c27b6ecbb50c5|
|f4_reference.py|4779|9d1fcbc5752bfe7c6cd0308fb06a838174834dfe0b2f23a75c352418c3047e2b|
|compare.py|8924|3848301c699b5a25a284e5747bb37d38d61ddb144cf49e0506e3ea82a5b7244f|
|run_batch.py|6132|c88fc3b07e6feddf5d2aa96adf3b3b63fc3f6f9897d585f42d6882a5279a63e7|
|guard.py|76584|30a8443ded71e02325362f16eb2cc3547153f34426a7975dd9e9762b42fbc099|
|batch_identity.py|1584|f50840edabe7650255482d214295782352565da18f705ffee51f17fe4af167cc|
|range_core.py|13420|2070eea62da7bf778fa5d359e22f01ab4e466acdf2b466cd66c9b816f902f096|


F1的15个params JSON与F4的77个game JSON，共92份实际运行输入未找到。搜索真实生成文件名、现有research/isolated历史树及READ1证据manifest，结果0。KEY72元组目前由源码隐式生成，未来仍需绑定其准确输入表示。[INPUT_FILE_DISCOVERY.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FormalOnly-Admission/evidence/INPUT_FILE_DISCOVERY.json)

每个测试都有真实source SHA、函数体SHA、参数范围和review descriptor SHA；后者是当前评审配方身份。materialized_input_sha256全部null，避免把新评审JSON的摘要当成旧运行输入摘要。当前未调用fixtures/generated/initial/successors/DP/REF，亦未生成运行输入。[F1_JOB_RECIPE_LOCK.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FormalOnly-Admission/evidence/F1_JOB_RECIPE_LOCK.json) [F4_INPUT_RECIPE_LOCK.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FormalOnly-Admission/evidence/F4_INPUT_RECIPE_LOCK.json)

语义源保持RuntimeAdapt-static-1/r1；当前执行锁中的adapter/launcher/meter/output/oracle hashes、真实argv、实例输入锁和资源生效凭据均缺。历史READ1运行时证据只作为其原boot的来源，当前没有通过新平台查询取得新执行身份。[EXECUTION_LOCK_DRAFT.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FormalOnly-Admission/evidence/EXECUTION_LOCK_DRAFT.json)

下一步获准物化后应保留原配方所有字段和次序，实际编码schema/bytes逐件核对，再保存每个真实输入hash。不得缩小域、跳过变异或补充新业务假设后沿用原名称授予完整通过。

FO-P1=USER_APPROVED_SCOPE_ONLY；FO-P2=BLOCKED_NOT_EFFECTIVE；FO-P3=PREPARED_NOT_SUBMITTABLE。FORMAL_ONLY_RESOURCE_GATE=NOT_OBTAINED；FORMAL_ONLY_STATUS=UNRUN_PERMISSION；PASS_FORMAL_ONLY=[]。RESOURCE_GATE_PASS=NOT_OBTAINED；F1/F4=UNRUN_RESOURCE_GATE；PASS_BOUNDED=[]；B1_BLOCKED_BY_CLOSE_RESERVE；B_reserve=null；B_B1-close=null；MR_CROSS_INSTANCE_ADMISSION=PROPOSED_NOT_EFFECTIVE；STRICT_SEPARATION_INSTANCES=0；IMPLEMENTATION_GATE=CLOSED。
