# 逐字节保真与允许派生的证据合同

## Material Passport

DCL-R6-FO-P2-Closure；FO-P2-Closure/review-1；2026-11-17，Asia/Shanghai。ANALYZED：冻结源码/92输入只读核验、数学包络及合同决策。本轮模型/参考/变异/重放/WSL/平台查询0，92输入复制或重新物化0，新机制/基础设施代码0。

**保真范围保持；新scope批准0。** [LOSSLESS_EVIDENCE_CONTRACT.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-P2-Closure/evidence/LOSSLESS_EVIDENCE_CONTRACT.json)

|证据|类别|保留/恢复要求|
|---|---|---|
|L01 92input JSON, model/source/runtime/approval/argv originals|BYTE_EXACT_OR_IMMUTABLE_AVAILABLE_RAW_REFERENCE|existing sources can be referenced by verified raw retained availability, not hash-only replacement|
|L02 ordered scalar journal and failed partial bytes|BYTE_EXACT|preserve both stamps, order,identity,schema,status,before/after,amount,cap; counter/intent ambiguity cannot be repaired away|
|L03 F1 raw returned result/trace/replay fields|BYTE_EXACT|keep actual visited/generated/distinct,domain/limit status,all original states and event order emitted by selected API|
|L04 F4 raw returned reports including policy_records,first_failure,witness and candidate/replays|BYTE_EXACT|source-defined policy_records hashes remain actual fields; transient unreturned per-policy full traces are not silently relabeled as retained raw|
|L05 new oracle/absence certificate if selected|BYTE_EXACT_SELECTED_SCHEMA|schema/count/profile must be approved before relying on it; cannot replace missing declared original graph with hash|
|L06 stdout/stderr, OS/codec/collector exceptions and supervisor/exit/peak samples|BYTE_EXACT|capture binary before decode; dynamic measured time/peak/status cannot be recovered from final state|
|D01 SHA,size,set,CRC validation views|DERIVABLE_FROM_RETAINED_RAW|can deterministically recompute, retain source raw and exact algorithm/version; archive field itself may still be required original|
|D02 tables/minima/coverage displays|DERIVED_VIEW_ONLY|only from already retained original scalar/result data under charged bounded verification; never a replacement of missing raw|
|D03 normal JSON reformatting/decode/compression|FORMAT_TRANSFORM_REQUIRES_PROOF|exact original-byte recovery with framing/schema/version/order/failed-prefix proof; average compression or deleting timestamps insufficient|


journal保留事务身份、顺序、两个时间戳、预留/计费及失败部分；counter/intent损坏字节不被修复后内容覆盖。F1原事件/状态顺序、F4原报告、原始stderr和资源/退出动态观察逐字节保存。hash不能替代缺失的已声明raw。

当前REF API的policy_records本就含每policy结果hash，并另返回first_failure与best witness。其他逐policy transient全trace未被该API返回；不能声称这些hash保存了那些trace。若新独立复核选择额外trace/状态图，应新增O11字段、成本和原件合同。

文件SHA/大小/set/CRC、排版/表格和已保留结果的算术视图可确定性重算。重新运行模型/REF属于新的计量与权限工作，不能伪装成免费格式重建。任何lossless压缩都须证明完全恢复原bytes、顺序、失败前缀、编码和版本，平均压缩率不能提供硬界。

原始流按binary保存，UTF-8/UTF-16解码仅为视图。generic JSON ASCII转义对单codepoint可能6/12 bytes，当前typed模型state为ASCII；char限额不能代替encoded byte限额。若同时保存raw和base64嵌入，两份物理carrier都计量，base64长度4ceil(B/3)。

原先声明的时间/peak/status无法由最终counter或hash恢复。范围缺失、截断或collector故障可留下已核验raw prefix，但完整证据和PASS资格不成立。

FO-P1=USER_APPROVED_SCOPE_ONLY；FO-P2=BLOCKED_NOT_EFFECTIVE；FO-P3=PREPARED_NOT_SUBMITTABLE；FORMAL_ONLY_RESOURCE_GATE=NOT_OBTAINED；FORMAL_ONLY_STATUS=UNRUN_PERMISSION；PASS_FORMAL_ONLY=[]；RESOURCE_GATE_PASS=NOT_OBTAINED；F1/F4=UNRUN_RESOURCE_GATE；B1_BLOCKED_BY_CLOSE_RESERVE；B_reserve/B_B1-close=null；MR_CROSS_INSTANCE_ADMISSION=PROPOSED_NOT_EFFECTIVE；STRICT_SEPARATION_INSTANCES=0；IMPLEMENTATION_GATE=CLOSED。
