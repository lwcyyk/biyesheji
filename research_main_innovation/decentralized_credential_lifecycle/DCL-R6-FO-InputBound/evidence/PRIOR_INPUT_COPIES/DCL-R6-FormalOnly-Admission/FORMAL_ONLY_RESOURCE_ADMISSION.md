# FO-P2资源合同静态准入

## Material Passport

DCL-R6-FormalOnly-Admission；FO-Admission/review-1；2026-11-16，Asia/Shanghai。ANALYZED：冻结源码/AST、现有输入文件发现、条件计量/字节式及政策批准记录。本轮模型/夹具导入与调用、F1/F4、WSL、平台查询、基础设施实现均为0。

**BLOCKED；FO-P2未批准生效，FORMAL_ONLY_RESOURCE_GATE=NOT_OBTAINED。** READ1数值只是已冻结的待批政策；本轮未根据政策范围批准推导资源批准。[FO_P2_RESOURCE_CONTRACT_REVIEW.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FormalOnly-Admission/proposals/FO_P2_RESOURCE_CONTRACT_REVIEW.json)

|资源项目|冻结提案值|必要执行保障|当前资格|
|---|---|---|---|
|CPU|worker rate1core and1199/1200CPU seconds proposed|supervisor/collector/host aggregate CPU envelope and pre-start enforcement|BLOCKED|
|wall|1800|independent clock, work1740, kill/reap/close within total; actual bounded termination delay absent|BLOCKED|
|AS|1073741824|per-process AS; no inferred tree RSS|BLOCKED|
|memory_tree|1073741824|cgroup aggregate charged memory/swap0 before all child execution|BLOCKED|
|tasks_threads|4|worker1/thread1 plus parents/collectors counted; lifetime restart denied|BLOCKED|
|FD|64|per-process inherited/enforced readback plus supervisor FD envelope absent|BLOCKED|
|visits|1000000|predebit trusted meter; qualification100000 included; no reset across failure/replay|BLOCKED|
|timeout_stop|1740|actual identity-bound kill/reap and bounded lock/systemcall/scheduling assumptions|BLOCKED|
|parent_supervisor|required independent trusted parent|parent failure and no-restart persistent state; own cost unknown|BLOCKED|
|real_exit|required waitpid/pidfd/group facts|exit of entire intended tree and identity, not child exit code alone|BLOCKED|
|files|256|all raw/source/input/runtime/metadata/archive/failed staging included|BLOCKED|
|result_bytes|67108864|lossless mandatory payloads and prewrite aggregate limiter unimplemented|BLOCKED|
|stdout_bytes|null|explicit stream cap/aggregate pool assignment required|BLOCKED|
|stderr_bytes|null|explicit stream cap including tracebacks/OS errors required|BLOCKED|
|temporary_bytes|67108864|actual staging/temp namespace and writer coverage required|BLOCKED|
|evidence_integrity|required complete SHA/size/set/CRC|independent bounded reader, failure output and supervisor cost/profile unknown|BLOCKED|


现有Linux原服务采用4GiB cgroup charged memory，与FO提案1GiB完整树不同；AS1GiB是单进程地址空间。TasksMax4不能独自给出CPU、FD或完整输出界。CPU worker1199/1200与1核速率不能自动覆盖parent/collector/host总成本。

单进程FD64、输出64MiB和总窗口1800虽有提案数字，实际执行点、所有后继/辅助进程与收尾需先绑定。实际kill/reap时延、父/collector CPU/AS/FD、stdout/stderr明确限额、single record profile和aggregate output provider仍为null。

访问定义与预算扣费位置已源审，N+1须在语义工作前拒绝；损坏或模糊计数烧掉已扣前缀，关闭后不重置、不退款、不重发。未来资格、baseline、参考、变异、输入验证、缓存访问、重放及失败均共享同一总预算。[VISIT_ACCOUNTING_REVIEW.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FormalOnly-Admission/evidence/VISIT_ACCOUNTING_REVIEW.json)

生成后继、JSON/hash、证据拷贝、锁/manager等待等不由visit数字自动计费成相同操作，应由独立CPU/内存/墙钟与I/O边界覆盖。本轮未创建计量器、资源组或账。[RESOURCE_REQUIREMENT_MATRIX.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FormalOnly-Admission/evidence/RESOURCE_REQUIREMENT_MATRIX.json)

FO-P1=USER_APPROVED_SCOPE_ONLY；FO-P2=BLOCKED_NOT_EFFECTIVE；FO-P3=PREPARED_NOT_SUBMITTABLE。FORMAL_ONLY_RESOURCE_GATE=NOT_OBTAINED；FORMAL_ONLY_STATUS=UNRUN_PERMISSION；PASS_FORMAL_ONLY=[]。RESOURCE_GATE_PASS=NOT_OBTAINED；F1/F4=UNRUN_RESOURCE_GATE；PASS_BOUNDED=[]；B1_BLOCKED_BY_CLOSE_RESERVE；B_reserve=null；B_B1-close=null；MR_CROSS_INSTANCE_ADMISSION=PROPOSED_NOT_EFFECTIVE；STRICT_SEPARATION_INSTANCES=0；IMPLEMENTATION_GATE=CLOSED。
