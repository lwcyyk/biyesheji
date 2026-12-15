# 有限存储与退出见证合同审批稿

## Material Passport

DCL-R6-B1-StorageWitness-Decision；B1-StorageWitness-Decision/review-1；2026-11-16，Asia/Shanghai。ANALYZED：冻结源码、已保存执行原件、条件代数及合同裁决。本轮目标模块导入、WSL、动态故障、F1/F4执行均为0。历史观测与当前条件推论分别标注。

**有限原则可审议，数值生效与实施仍为BLOCKED。** 当前四类实际批准均未授予。本轮对象仅为新物理保障/退出留存职责、故障模型和独立资源要求的待批合同。

合同版本`B1-StorageWitness-Decision/review-1`，SHA-256：`c11d2eabdfa46160686c489237b7efd7428b0a9a310644b1b399438d0c418cba`。[B1_STORAGE_WITNESS_CONTRACT_DRAFT.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-B1-StorageWitness-Decision/proposals/B1_STORAGE_WITNESS_CONTRACT_DRAFT.json)

|条款|字段|当前值/责任|
|---|---|---|
|SW-01|scope|one declared E incident plus separately stated normal branch; other B1 faults keep full frozen obligations|
|SW-02|physical_obligation|protect exact required data/inode/metadata/staging from approved ordinary/concurrent writers before first observation|
|SW-03|provider_identity|null|
|SW-04|backend_domain_certificate|null|
|SW-05|mandatory_wire_profile|null|
|SW-06|physical_reserve_bytes|null|
|SW-07|metadata_and_inode_floor|null|
|SW-08|exclusion_and_reclaim|no hole-punch/truncate/reflink/COW/reclaim/ordinary spending that invalidates the protected floor; selected backend certificate required|
|SW-09|current_interface|RootIPC same-st_dev and actual original schemas retained until a separately authorized exact change|
|SW-10|logical_quota|256/263/345148 remain pending; logical reserve and physical guarantee are independent|
|SW-11|observer_roles|reuse existing actors only after exact binding; dedicated guardian needs independent trust/resource scope|
|SW-12|identity|batch/source/boot, PID/start_ticks, pre-held pidfd or unit InvocationID/main identity, receipt generation|
|SW-13|exit_fact_types|separate exit, exact status, identity, unit outcome, group empty and durable receipt; native exact waitpid remains original prerequisite|
|SW-14|Receiver_postmortem|named surviving observer captures actual Receiver exit and commits before release; provider currently null|
|SW-15|retained_originals|identity/main/cursor/budget/native inputs pinned once; no replacement of missing raw proof with index|
|SW-16|ordering|qualify floor+observer, reserve once, last raw/cursor sync, H unwind, finite close, independent exit capture, commit, then optional later archive|
|SW-17|fault_model|ordinary shared-space pressure covered only by provider certificate; arbitrary EIO/provider+observer loss preserves UNKNOWN|
|SW-18|budget_and_time|no refund/regrant/reset/new T0; inherited caps retained; extra TCB envelope quantitative and nonzero unless proved|
|SW-19|resource_deltas|null|
|SW-20|retention_lifetime|null|
|SW-21|normal_branch|successful handoff retains its actual four carriers and raw parent status; no automatic terminal batch close|
|SW-22|independent_validation|future separately authorized normal/ENOSPC/EIO/death/GC/identity-reuse/receipt-torn tests and raw oracle; execution0 now|
|SW-23|approvals|capacity/TCB assumptions, MR, source implementation, full dynamic each separate; no permissions granted by this draft|
|SW-24|originality|COVERED_BY_G; strict separation0; no candidate implementation|
|SW-25|version|RuntimeAdapt-static-1/r1 source lock and new draft exact hash binding; live provider receipt/approval null|

建议明确审议scope、18事实归属、物理底线/排他、观察与保留职责、UNKNOWN降级及独立TCB资源义务。provider身份、实际后端/故障域、B_reserve、inode/metadata、wire/witness/index和Δ资源保持待定。含null的合同条款保持inactive；任何工程配置都须先有准确版本、owner与批准记录。

原四类决定独立：CAPACITY_CONTRACT_APPROVAL可审主quota逻辑及新增TCB职责假设；MR_CROSS_INSTANCE_APPROVAL只对应原14条；NATIVE_IMPLEMENTATION_AUTHORIZATION另行绑定精确实现范围；FULLCHAIN_DYNAMIC_AUTHORIZATION另行绑定具体当批运行。当前主256/263/345148、MR和新增合同均未生效，行政256与native257守卫保持原值。[FOUR_PERMISSION_DECISIONS_DRAFT.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-B1-StorageWitness-Decision/proposals/FOUR_PERMISSION_DECISIONS_DRAFT.json)

原最小关闭合同SHA-256 `e6dbcffab36b55fdf14b3df7531cb6a14e6f1b54dac91c6968c7383b8e681963`与旧MR规则SHA-256 `9c7524d7af3530b27f4c35d4fef92d9f2f3e431633967b555483b0b58085d069`继续精确绑定。所有approved/user_approved/effective/runtime_enabled=false，user_decision=null。本轮审批材料准备与用户实际作出批准是两个独立事实。

后续验收义务只形成规格：普通writer耗尽data/inode/metadata、预分配后COW/回收、Root死亡、Receiver死亡、单位GC/identity reuse、short write/fsync EIO、收据torn、provider失效和预算不重发。独立oracle应从原raw/内核或manager身份与provider凭据重算；测试执行0，oracle/harness机制实现0。

RESOURCE_GATE_PASS=NOT_OBTAINED；F1=UNRUN_RESOURCE_GATE；F4=UNRUN_RESOURCE_GATE；MR_CROSS_INSTANCE_ADMISSION=PROPOSED_NOT_EFFECTIVE；STRICT_SEPARATION_INSTANCES=0；PASS_BOUNDED=[]；IMPLEMENTATION_GATE=CLOSED。
