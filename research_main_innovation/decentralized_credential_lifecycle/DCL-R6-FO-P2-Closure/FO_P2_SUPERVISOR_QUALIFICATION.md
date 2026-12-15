# 最小成熟监督方案及十五责任

## Material Passport

DCL-R6-FO-P2-Closure；FO-P2-Closure/review-1；2026-11-17，Asia/Shanghai。ANALYZED：冻结源码/92输入只读核验、数学包络及合同决策。本轮模型/参考/变异/重放/WSL/平台查询0，92输入复制或重新物化0，新机制/基础设施代码0。

**选定合同方案：systemd/内核＋可信parent兼collector/meter＋单worker。合格监督器仍0。** [SELECTED_SUPERVISION_CONTRACT.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-P2-Closure/evidence/SELECTED_SUPERVISION_CONTRACT.json)

这一方案复用成熟pre-start cgroup/RLIMIT、PID1服务生命周期和真实waitpid/pidfd。两个候选Linux执行进程承担parent与worker，module文件数不等于process数。PID1、kernel和明确的外层host verifier为ambient TCB，成本与存活假设仍须显式，不按零计。

|职责|原语 / trusted_owner|enforcement point|failure behavior / evidence|
|---|---|---|---|
|trusted parent launch|systemd pre-start cgroup/RLIMIT + identity-bound parent；PID1/privileged authorized launcher|before parent/worker entry|no execution before readback/lock agreement；exact pre-entry readback,identity,raw ledger/stream and external exit receipts required; absent today|
|batch identity|immutable source/input/argv/boot/process/unit binding；trusted parent and outer verifier|before first grant|identity mismatch stops, no fresh namespace replacement；exact pre-entry readback,identity,raw ledger/stream and external exit receipts required; absent today|
|visit allowance|prospective trusted debit and outstanding grant registry；parent meter|before semantic unit|reject N+1; ambiguous already charged credit burned；exact pre-entry readback,identity,raw ledger/stream and external exit receipts required; absent today|
|persistent reservation|durable monotonic credits/WAL；parent meter/store owner|before credit delivery|no automatic refund/reset/restart; raw lossless scope unchanged；exact pre-entry readback,identity,raw ledger/stream and external exit receipts required; absent today|
|total wall|independent systemd monotonic lifetime and outer observation；PID1 and authorized outer controller|before process creation through final reap|deadline stops whole intended group; actual delay still requires qualification；exact pre-entry readback,identity,raw ledger/stream and external exit receipts required; absent today|
|CPU|kernel group rate and RLIMIT_CPU；kernel, launcher, parent|pre-entry/readback|cap violation fails run; parent/collector/host own CPU envelope must be explicit；exact pre-entry readback,identity,raw ledger/stream and external exit receipts required; absent today|
|RLIMIT_AS|per-process AS and group charged-memory/swap limits；kernel and launcher|pre-entry full tree|OOM group/abnormal exit no PASS; no RSS inference from AS；exact pre-entry readback,identity,raw ledger/stream and external exit receipts required; absent today|
|process/thread|cgroup pids/immutable worker tree + no restart；PID1/parent|pre-entry and lifetime|deny fork/escape/reset; all helpers included；exact pre-entry readback,identity,raw ledger/stream and external exit receipts required; absent today|
|FD|RLIMIT_NOFILE/readback；kernel and parent|pre-entry for parent/worker|EMFILE or capture failure latches fail, do not restart；exact pre-entry readback,identity,raw ledger/stream and external exit receipts required; absent today|
|stream limits|bounded binary pipes and prewrite pool；parent combines collector role|each frame before write|raw prefix preserved with incomplete flag at overflow; worker revoked/stopped；exact pre-entry readback,identity,raw ledger/stream and external exit receipts required; absent today|
|disk/file/temp|closed writer set and aggregate prewrite byte/file reservations；parent IO/store owner|before every artifact and staging create|no after-the-fact size-only acceptance；exact pre-entry readback,identity,raw ledger/stream and external exit receipts required; absent today|
|first failure|atomic failure/grant/phase latch；parent; PID1 if parent fails|first observed unexpected failure|no fresh grants or F4 advancement; admitted inflight work remains charged；exact pre-entry readback,identity,raw ledger/stream and external exit receipts required; absent today|
|collector failure|collector failure latch; manager control-group cleanup；parent if alive, otherwise PID1; outer controller records outcome|immediate component failure then bounded stop|lost bytes remain UNKNOWN; no success inferred from model exit；exact pre-entry readback,identity,raw ledger/stream and external exit receipts required; absent today|
|child exit|waitpid/pidfd/unit invocation and exact group scope；parent, then PID1/outer observer|after stop and before seal|survivor or missing identity/status prevents accepted PASS；exact pre-entry readback,identity,raw ledger/stream and external exit receipts required; absent today|
|independent evidence review|bounded verifier, retained raw model/REF/input/resource records；parent verifier plus outer final check|phase barriers and terminal seal|no complete receipt without matching raw/counters/size/set/CRC；exact pre-entry readback,identity,raw ledger/stream and external exit receipts required; absent today|


新FO私有unit/namespace的UID、worker只读源和ledger隔离、Restart=no、group OOM/stop/parent-death处理、所有role限制都需独立部署/实施和负向资格。parent/collector自身CPU/AS/FD/buffer、outer开销、实际kill/reap时延、最大在途grant仍null。

现有Linux完整native入口不直接复用为FO资格；Windows v3继续其关闭/未认证结论。仅AS、主PID、返回码、事后output检查或直接文件重定向均无完整资格效力。

最小后续资格只允许另批的隔离synthetic owned worker：pre-entry readback、N+1/损坏/no-restart、memory/tasks/FD、双流/byte/temp、parent/collector失效、超时存活与阶段屏障。当前candidate hash、argv、资源profile都缺，尚不可提交执行。[MINIMAL_QUALIFICATION_REQUEST.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-P2-Closure/evidence/MINIMAL_QUALIFICATION_REQUEST.json)

FO-P1=USER_APPROVED_SCOPE_ONLY；FO-P2=BLOCKED_NOT_EFFECTIVE；FO-P3=PREPARED_NOT_SUBMITTABLE；FORMAL_ONLY_RESOURCE_GATE=NOT_OBTAINED；FORMAL_ONLY_STATUS=UNRUN_PERMISSION；PASS_FORMAL_ONLY=[]；RESOURCE_GATE_PASS=NOT_OBTAINED；F1/F4=UNRUN_RESOURCE_GATE；B1_BLOCKED_BY_CLOSE_RESERVE；B_reserve/B_B1-close=null；MR_CROSS_INSTANCE_ADMISSION=PROPOSED_NOT_EFFECTIVE；STRICT_SEPARATION_INSTANCES=0；IMPLEMENTATION_GATE=CLOSED。
