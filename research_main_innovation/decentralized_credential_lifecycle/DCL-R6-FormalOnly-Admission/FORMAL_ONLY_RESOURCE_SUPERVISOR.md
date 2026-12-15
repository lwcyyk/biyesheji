# 监督器复用能力与责任分配

## Material Passport

DCL-R6-FormalOnly-Admission；FO-Admission/review-1；2026-11-16，Asia/Shanghai。ANALYZED：冻结源码/AST、现有输入文件发现、条件计量/字节式及政策批准记录。本轮模型/夹具导入与调用、F1/F4、WSL、平台查询、基础设施实现均为0。

**当前合格完整FO监督器0。** 成熟内核机制可参考，旧运行/代码资格不自动传递。[SUPERVISOR_REUSE_AUDIT.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FormalOnly-Admission/evidence/SUPERVISOR_REUSE_AUDIT.json)

|候选|已有能力|实际限制|状态|
|---|---|---|---|
|Linux guard current|kernel cgroup/memory/swap/pids/AS, watchdog check, ledger|tied to native ticket/T0/ROOT/C09/MR; group memory4GiB, no FO CPU/NOFILE/output enforcement|REFERENCE_ONLY_NOT_REUSABLE_AS_IS|
|Windows batch01 v1/v2|Job and counter were exercised historically|memory qualification failed; wall/parent/tree tests unrun; commit and RSS distinct|FAILED_HISTORICAL_QUALIFICATION|
|Windows v3/static03|pre-resume assignment concept and fail-closed gates|require_strict_bound_adapter unconditionally rejects; static candidate, not run|CLOSED_NO_CERTIFIED_ADAPTER|
|mature kernel controls|cgroup v2,RLIMIT_AS/CPU/NOFILE,systemd stop/pidfd or real waitpid|need new exact FO binding/readback/parent/collector/resource evidence; no native execution here|CAPABILITY_REFERENCE_ONLY|


Windows v3/static03的require_strict_bound_adapter无条件抛出拒绝，main亦关闭；Job构造在该门之后。历史v1/v2内存校准失败，提交峰值与精确聚合RSS口径分开；墙钟/父失效/子树分支未因名字沿用而通过。[HISTORICAL_RESOURCE_LOCK.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FormalOnly-Admission/evidence/HISTORICAL_RESOURCE_LOCK.json)

Linux guard kernel_admission绑定旧ticket/授权/T0/namespace与cgroup，Budget构造也要求原上下文；run_batch语义import前强制旧C09/MR/资源门。其能力可作参考，当前原入口保持关闭。[guard.py:289](D:/毕业设计/DCL-R6-isolated-verification/ra01/src/guard.py:289) [guard.py:697](D:/毕业设计/DCL-R6-isolated-verification/ra01/src/guard.py:697)

|职责|未来必须具名的可信主体 / 原件|
|---|---|
|启动|独立launcher，预先限制并读回完整树，源/输入/资源锁一致后只启动一次|
|访问记录与N+1阻断|可信预扣meter，所有语义/参考/验证/重放路径覆盖，损坏拒绝|
|内存/任务/CPU/FD|成熟kernel限制在首语义指令前施加；parent/collector自身有包络|
|超时与真实退出|独立parent/manager，身份绑定kill、waitpid/pidfd及完整树终态，存活/不可回收保留UNKNOWN|
|禁止重启|同批唯一身份、单调关闭状态与消费记录，无自动重开|
|原始输出|限额collector/IO，stdout和stderr均先计量后落盘，所有tmp路径覆盖|
|独立复核|受限oracle按原始输入/哈希/完整范围/trace和资源原件重算，不信模型自报成功|


12项负向资源规格覆盖N+1、计数损坏、内存、子进程逃逸、FD、双流、写盘、模型崩溃、oracle错误、超时存活和关闭重启。任一强制违例撤销该次PASS资格；当前规格执行0。[RESOURCE_VIOLATION_SPEC.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FormalOnly-Admission/evidence/RESOURCE_VIOLATION_SPEC.json)

FO-P1=USER_APPROVED_SCOPE_ONLY；FO-P2=BLOCKED_NOT_EFFECTIVE；FO-P3=PREPARED_NOT_SUBMITTABLE。FORMAL_ONLY_RESOURCE_GATE=NOT_OBTAINED；FORMAL_ONLY_STATUS=UNRUN_PERMISSION；PASS_FORMAL_ONLY=[]。RESOURCE_GATE_PASS=NOT_OBTAINED；F1/F4=UNRUN_RESOURCE_GATE；PASS_BOUNDED=[]；B1_BLOCKED_BY_CLOSE_RESERVE；B_reserve=null；B_B1-close=null；MR_CROSS_INSTANCE_ADMISSION=PROPOSED_NOT_EFFECTIVE；STRICT_SEPARATION_INSTANCES=0；IMPLEMENTATION_GATE=CLOSED。
