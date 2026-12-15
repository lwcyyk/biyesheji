# 无损记录方案、最强G与严格分离

## Material Passport

DCL-R6-FO-InputBound；FO-InputBound/review-1；2026-11-17，Asia/Shanghai。STATIC_DATA＋SOURCE_BOUND_ANALYSIS。92份实际JSON已物化；模型、夹具、参考、变异函数调用0，新生成器/adapter/meter/collector/supervisor/journal机制代码0，WSL0。

**COVERED_BY_G；STRICT_SEPARATION_INSTANCES=0。** [RESOURCE_OPTIONS_DECISION.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/evidence/RESOURCE_OPTIONS_DECISION.json) [GENERAL_G_SEPARATION.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/evidence/GENERAL_G_SEPARATION.json)

|方案|保持/修改政策|保证与成熟技术|实现/TCB/状态|
|---|---|---|---|
|A retain scalar JSONL|not proved unnecessary; journal upper and full output exceed/straddle policy envelope|raw old journal preserved|isolated compatible context/stage/collector still absent；None；BLOCKED_BY_FULL_UPPER_AND_QUALIFICATION|
|B1 standard lossless compression of identical raw journal|only after exact format/bounds approved|can preserve byte-identical decoded raw if framed/hashed correctly|current crash-safe bounded integration/reader not qualified; no implementation now；codec/version/reader/durability resource duty；COVERED_BY_G_CONTRACT_OPTION|
|B2 standard typed/framed WAL retaining every required scalar fact|yes, explicit evidence/codec/schema/canonical reconstruction review|lossless raw recovery must be proved field by field, including both timestamps and exact canonical representation|selected exact tool/provider and integration absent; no code now；schema/encoder/decoder/commit/reader duty；COVERED_BY_G_UNQUALIFIED|
|B3 prepaid credit blocks without old per-visit rows|evidence semantics must change; current same-raw requirement not met|complete charged credit can be recorded; dropped per-visit timestamps are not recoverable old raw|independent approved meter/provider still absent；None；NOT_ACCEPTED_AS_LOSSLESS_OLD_JOURNAL_REPLACEMENT|
|C revise FO-P2 output envelope|True|["J_max conditional plus all disjoint lossless output maxima","complete file/staging count","storage/CPU/AS/FD/IO/archive/reader/time bounds","independent stop and failure persistence contract"]|None；None；DRAFT_NOT_NUMERICALLY_READY|


A保留scalar原件，但完整上界与资源未闭合。B1对同一raw做lossless压缩可保留字节恢复，但平均压缩率不能提供最坏容量；B2 typed/framed WAL须逐字段保留两个timestamp等原值与canonical恢复，具体codec/工具/崩溃/reader资格均缺。

B3只保留预付range而去掉逐访问时间戳，无法恢复旧raw，不作为同证据无损替代批准。若要改变证据契约，必须公开差异并单独审FO-P2，不能以计量等价冒充raw相同。

C提高限额只是一项待批差异：需完整J和其他输出max、file/staging、实际存储、CPU/AS/FD/IO、archive/reader/time和故障停止。具体新limit=null，212MiB与256未调整。

|候选|具体输入族与度量|最强G / 预测差距 / 分离实例|
|---|---|---|
|lossless framed codec|locked15F1+77F4 and scalar N prefixes, crashes/partial writes and resource-limit boundaries；["retained raw recoverability","durable bytes/syscalls","peak memory/FD","trusted role count","recovery/stop cost"]|same-capability mature bounded WAL/codec, pre-start kernel controls and trusted monotonic accounting/reader；0；None|
|standard prepaid accounting|locked15F1+77F4 and scalar N prefixes, crashes/partial writes and resource-limit boundaries；["retained raw recoverability","durable bytes/syscalls","peak memory/FD","trusted role count","recovery/stop cost"]|same-capability mature bounded WAL/codec, pre-start kernel controls and trusted monotonic accounting/reader；0；None|
|bounded collector/parent supervision|locked15F1+77F4 and scalar N prefixes, crashes/partial writes and resource-limit boundaries；["retained raw recoverability","durable bytes/syscalls","peak memory/FD","trusted role count","recovery/stop cost"]|same-capability mature bounded WAL/codec, pre-start kernel controls and trusted monotonic accounting/reader；0；None|


最强G在同能力、证据完整性和故障假设下可选择相同codec/provider/预算/监督方法，当前没有迫使G支付更高必要代价的实例。367N仅揭示旧实现兼容性，未被包装成架构原创性。所有方案停留在设计与审批，未生成记录机制实现。

FO-P1=USER_APPROVED_SCOPE_ONLY；FO-P2=BLOCKED_NOT_EFFECTIVE；FO-P3=PREPARED_NOT_SUBMITTABLE；FORMAL_ONLY_RESOURCE_GATE=NOT_OBTAINED；FORMAL_ONLY_STATUS=UNRUN_PERMISSION；PASS_FORMAL_ONLY=[]；RESOURCE_GATE_PASS=NOT_OBTAINED；F1/F4=UNRUN_RESOURCE_GATE；B1_BLOCKED_BY_CLOSE_RESERVE；B_reserve/B_B1-close=null；MR_CROSS_INSTANCE_ADMISSION=PROPOSED_NOT_EFFECTIVE；STRICT_SEPARATION_INSTANCES=0；IMPLEMENTATION_GATE=CLOSED。
