# 互斥输出对象、原件与生产者

## Material Passport

DCL-R6-FO-P2-Closure；FO-P2-Closure/review-1；2026-11-17，Asia/Shanghai。ANALYZED：冻结源码/92输入只读核验、数学包络及合同决策。本轮模型/参考/变异/重放/WSL/平台查询0，92输入复制或重新物化0，新机制/基础设施代码0。

**源级稳定核心199路径；完整目录仍未闭合。** 对象和语义别名按物理carrier分开，92输入继续引用原字节。[OUTPUT_OBJECT_INVENTORY.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-P2-Closure/evidence/OUTPUT_OBJECT_INVENTORY.json)

|对象|生产/次数|最大文件数|已证encoded字节 / 条件|归属与raw读取|
|---|---|---|---|---|
|O01 F1 inputs|15immutable original payloads|15|3958|source input lock; no new copy；exact UTF-8 JSON bytes|
|O02 F4 inputs|77immutable original payloads|77|237067|source input lock; no new copy；exact UTF-8 JSON bytes|
|O03 F1 result reports|per-job returned report|15|null|inside199；indent2 JSON; trace/replay embedded|
|O04 KEY_AUTH_TABLE|one72-row predicate output|1|null|inside199；indent2 JSON|
|O05 F4 baseline reports|77source compare reports|77|null|inside199；reference/threshold/strategy replay embedded|
|O06 F4 mutant reports|10declared pair outputs|10|null|inside199；candidate/reference/first mismatch embedded|
|O07 MODEL_SUMMARY|one stable path, up to206source replacements|1|null|inside199；contains session, exception, traceback, program_hashes, memory/time|
|O08 scalar journal|one ordered append JSONL original|1|null|inside199；183/184 lower and238/239 conditional upper lines; failed tail preserved|
|O09 counter|one24-byte file|1|null|inside199；raw binary incl corruption|
|O10 intent|one latest scalar intent|1|null|inside199；indent2 JSON conditional source ABI; valid fixed schema|
|A01 F1 counterexample trace|semantic alias of O03|0|null|already O03；no separate-file duplicate unless explicitly emitted|
|A02 existing REF/oracle and replay fields|semantic aliases O03/O05/O06|0|null|already original result carriers；hash-only policy_records are source-defined; do not substitute for declared raw traces|
|O11 new independent oracle certificate/graph/recheck log|new external verification producer|null|null|not inside199；certificate schema/count or bounded recheck mode undecided|
|O12 worker stdout and stderr|two logical raw streams; physical framing mode undecided|null|null|not inside199；binary original bytes, Unicode decode only as view|
|O13 parent/collector/outer transport streams|additional execution-owned streams|null|null|not inside199；own byte ownership/mux frames must be explicit|
|O14 source/runtime/actual argv/approval/lock originals|immutable objects or certified available raw references|null|null|not inside199；hash alone cannot replace unavailable bytes|
|O15 resource/exit/first-failure/close records|trusted parent and manager/outer observations|null|null|not inside199；profile/cadence/owner costs uninstantiated|
|O16 manifest and SHA listings|one-per-selected-format; independent raw record|null|null|not inside199；path/member set and codec require binding|
|O17 archive|selected ZIP/other lossless packaging layer|null|null|not inside199；actual compressed bytes count once; does not erase original obligations|
|O18 staging/temp/orphan/sidecar objects|all actual writers and failure-created objects|null|null|not inside stable199；peak live+failed versions; no unbounded cleanup retries|


199=92输入＋104结果＋journal/counter/intent3。F1 trace/replay嵌于其result，既有F4 REF/policy/strategy replay嵌于F4结果，均不再次发放路径。新增独立oracle原件、streams、资源/退出/失败、锁、manifest、archive和临时对象另计。

counter24、intent279只描述合法固定schema；异常长度/损坏raw与故障读取profile另需约束，未冒称该数字覆盖任意损坏文件。合法预期记录与失败部分原件都必须保持其真实身份。

并发writer、原始多流物理布局、source/runtime引用或复制、oracle证书块、目录深度、raw framing与失败staging上限都尚需明确。未将原件清单扩大为旧系统36生产者/204调用点重审。

FO-P1=USER_APPROVED_SCOPE_ONLY；FO-P2=BLOCKED_NOT_EFFECTIVE；FO-P3=PREPARED_NOT_SUBMITTABLE；FORMAL_ONLY_RESOURCE_GATE=NOT_OBTAINED；FORMAL_ONLY_STATUS=UNRUN_PERMISSION；PASS_FORMAL_ONLY=[]；RESOURCE_GATE_PASS=NOT_OBTAINED；F1/F4=UNRUN_RESOURCE_GATE；B1_BLOCKED_BY_CLOSE_RESERVE；B_reserve/B_B1-close=null；MR_CROSS_INSTANCE_ADMISSION=PROPOSED_NOT_EFFECTIVE；STRICT_SEPARATION_INSTANCES=0；IMPLEMENTATION_GATE=CLOSED。
