# FO-P2十二条独立审批决策

## Material Passport

DCL-R6-FO-P2-Closure；FO-P2-Closure/review-1；2026-11-17，Asia/Shanghai。ANALYZED：冻结源码/92输入只读核验、数学包络及合同决策。本轮模型/参考/变异/重放/WSL/平台查询0，92输入复制或重新物化0，新机制/基础设施代码0。

**FO-P2=BLOCKED_NOT_EFFECTIVE。** 条款只形成可审议对象，批准/生效字段全部false，user_decision=null。[FO_P2_CLAUSE_APPROVAL_DRAFT.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-P2-Closure/proposals/FO_P2_CLAUSE_APPROVAL_DRAFT.json)

|条款|当前证据与数值|有效前提|可直接生效 / 原则审议|剩余/代码/测试|
|---|---|---|---|---|
|P2-1 访问计量与预算|INPUT_REFERENCE_LOCK/FO_VISIT_PARTITION/F1_EXHAUSTIVE_BOUND_REVIEW；{"total_visits_proposed":1000000,"qualification_subset_proposed":100000,"old_cut_bound":840833,"complete_N_FO_max":null}|exact debit unit, no duplicate REF/replay/mutant terms and no restart/refund|False / False|M1 select bounded-attempt vs guaranteed-completion and verifier mode; qualify actual admission debit ceiling. Tight full-domain bound is required for guaranteed completion, not by itself for a resource-safe attempt.；实现=True；独立动态资格=True|
|P2-2 CPU和墙钟|READ1 proposal + selected mature kernel manager plan；{"CPU_rate_cores_proposed":1,"worker_CPU_soft_hard_proposed":[1199,1200],"wall_proposed":1800,"work_stop_proposed":1740,"parent_and_host_CPU_max":null,"stop_delay":null}|all roles and deadline through final reap|False / False|M5 resource envelopes/readback/scheduling and stop timing proof；实现=True；独立动态资格=True|
|P2-3 内存和进程|old native memory4GiB differs; complete FO provider0；{"per_process_AS_proposed":1073741824,"tree_charged_memory_proposed":1073741824,"swap_proposed":0,"tasks_proposed":4,"selected_parent_worker_min_processes":2,"parent_buffer_and_thread_bound":null}|limits before parent/worker and all helper creation|False / False|exact namespace/UID/worker no-escape, entire role overhead and kernel proof；实现=True；独立动态资格=True|
|P2-4 FD|proposed64 only；{"per_process_proposed":64,"parent_collector_FD_peak":null,"outer_FD_envelope":null}|all inherited pipes/pidfds/files and manager handles count|False / False|M5 exact descriptor/writer inventory plus readback/overflow tests；实现=True；独立动态资格=True|
|P2-5 输出文件数量|OUTPUT_OBJECT_INVENTORY/FILE_COUNT_BOUND；{"core_stable_known":199,"cap_proposed":256,"full_count_max":null}|count aliases once, every new writer and failed stage counted|False / False|M1/M3/M4 exact archive/receipt/temp/source file catalogue；实现=True；独立动态资格=True|
|P2-6 输出总字节|CAPACITY_DECISION=C；{"cap_unchanged":222298112,"known_min":82305250,"old_cut_J_upper_conditional":401077818,"complete_B_max":null}|lossless original bytes and exact codec/profile per producer|False / False|M1-M4 including byte streams/paths/errors/framing/temp plus complete N；实现=True；独立动态资格=True|
|P2-7 lossless证据范围|LOSSLESS_EVIDENCE_CONTRACT L01-L06/D01-D03；{"raw_timestamps_order_fields":"PRESERVE","failed_transactions":"PRESERVE","hash_only_replacement":"FORBIDDEN"}|raw-byte recovery exactly preserves selected original contract; derived views bounded|False / True|select exact capture/reconstruction format and bind all original roots；实现=True；独立动态资格=True|
|P2-8 父级与collector监督|SELECTED_SUPERVISION_CONTRACT；{"selected_scheme":"systemd+trusted parent combining collector+single worker","qualified_provider_count":0,"own_resources":null,"collector_takeover_delay":null}|parent alive stops; parent failed => PID1 control-group cleanup, outer observer retains result or UNKNOWN|False / False|M5 exact own limits and failure/reap/retention qualification；实现=True；独立动态资格=True|
|P2-9 首次失败停止|FIRST_FAILURE_STOP_CONTRACT/DRIVER_BOUNDARY_POSITIONS；{"phase_sequence":"precheck/qualification/F1/F1review/F4/F4review/seal","max_inflight_grants":null,"postfailure_fresh_grants":0}|latched failure blocks new grants and phase token; already-admitted work remains charged|False / True|implement exact stage barrier and qualify all10triggers/parent failure；实现=True；独立动态资格=True|
|P2-10 封存与独立复核|M1/O11 and F4 original evidence alias audit；{"new_oracle_visits":null,"certificate_count_bytes":null,"max_archive_read_work":null}|complete raw/source/hash/set/CRC/exit before accepted PASS|False / False|explicit verifier trust/semantic scope, then bound any actual new model/certificate/read work; no silent stronger-independence claim；实现=True；独立动态资格=True|
|P2-11 运行时及信任假设|immutable current locks; READ1 boot historical only；{"source_files_verified":9,"input_files_verified":92,"fresh_FO_runtime_identity":null,"actual_argv":null}|qualified current boot/PID/unit/generation and source set; surviving manager/outer TCB|False / False|exact new code/resource/namespace/identity/permission lock；实现=True；独立动态资格=True|
|P2-12 超额与UNKNOWN|FIRST_FAILURE_STOP_CONTRACT + lossless failure rules；{"resource_violation_PASS_eligible":false,"lost_originals_PASS_eligible":false,"instant_process_stop_assumed":false}|FAIL,INCONCLUSIVE and UNKNOWN axes explicit; partial prefix never complete|False / True|actual enforcer/collector failure implementation and independent qualification；实现=True；独立动态资格=True|


P2-7保真范围、P2-9停止规范和P2-12超额/UNKNOWN可单独作原则审议；当前没有任何条款具备直接生效批准条件。数量/actor/kill delay/stream/profile等null均保留。

需要特别明确目标模式：资源安全的有限尝试可以因任何cut以INCONCLUSIVE结束，仍保留全92输入域；保证全域完成则需更紧的完整N/B/time界。无论选哪种，PASS只对应实际完整要求和真实原件。两种模式及额外verifier模式当前均未选择/批准。[EXECUTION_AND_VERIFIER_MODE_OPTIONS.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-P2-Closure/evidence/EXECUTION_AND_VERIFIER_MODE_OPTIONS.json)

V1可保留当前内部独立monitor/REF，用外层做provenance/resource/原件集合检查；它不提供额外第二模型/完整图独立证明。V2证书或V3重算需要新profile和已计量成本。若要求更强语义复核，V1不足。当前新oracle预算仍null，未擅自填0。

FO-P1=USER_APPROVED_SCOPE_ONLY；FO-P2=BLOCKED_NOT_EFFECTIVE；FO-P3=PREPARED_NOT_SUBMITTABLE；FORMAL_ONLY_RESOURCE_GATE=NOT_OBTAINED；FORMAL_ONLY_STATUS=UNRUN_PERMISSION；PASS_FORMAL_ONLY=[]；RESOURCE_GATE_PASS=NOT_OBTAINED；F1/F4=UNRUN_RESOURCE_GATE；B1_BLOCKED_BY_CLOSE_RESERVE；B_reserve/B_B1-close=null；MR_CROSS_INSTANCE_ADMISSION=PROPOSED_NOT_EFFECTIVE；STRICT_SEPARATION_INSTANCES=0；IMPLEMENTATION_GATE=CLOSED。
