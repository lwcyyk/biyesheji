# 独立有限模型资源合同待批稿

## Material Passport

DCL-R6-TCBQ-READ-1；READ1/review-1；2026-11-16，Asia/Shanghai。READ_ONLY_HOST＋READ_ONLY_GUEST_OBSERVED。目标Ubuntu-24.04启动一次、单Linux查询会话；boot_id=a12376c0-ed20-4bb0-ab51-54dfb244c59c。DCL业务、故障注入与F1/F4执行0。

**FORMAL_ONLY_CONTRACT_READY_FOR_APPROVAL，限合同政策与资格方案审议。实际执行准入继续BLOCKED。** SHA-256 `83b82a5b0af8089a2fed6f304172c2613df43ba728677ee9481c6af139c6404a`。所有批准/生效字段false。[FORMAL_ONLY_RESOURCE_CONTRACT_DRAFT.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-TCBQ-READ-1/proposals/FORMAL_ONLY_RESOURCE_CONTRACT_DRAFT.json)

核心F1应用/oracle模型与F4 DP/direct policy解释器可在独立类别中检查；真实C09/MR、物理关闭、密码学与PBFT实现、原生秘密流及完整部署精化不在其结论内。原run_batch/guard正式入口和资源门保持，新的适配和结果存储必须另审，不能修改原门或把新类别结果填入原PASS。

|拟政策上限|值|
|---|---|
|total_visits|1000000|
|qualification_visits_within_total|100000|
|wall_total_seconds|1800|
|qualification_soft_seconds|300|
|pre_TCB_seconds|120|
|work_stop_seconds|1740|
|per_process_RLIMIT_AS|1073741824|
|whole_tree_memory_max|1073741824|
|swap_max|0|
|whole_tree_tasks_max|4|
|worker_count|1|
|worker_threads|1|
|automatic_restarts|0|
|CPU_rate_cores|1|
|worker_RLIMIT_CPU_soft_seconds|1199|
|worker_RLIMIT_CPU_hard_seconds|1200|
|FD_per_process|64|
|max_retained_files|256|
|input_bytes_max|16777216|
|raw_result_bytes_max|67108864|
|metadata_bytes_max|4194304|
|ZIP_bytes_max|67108864|
|staging_bytes_max|67108864|
|combined_file_byte_policy_envelope|222298112|


这些数字是新合同的硬上限请求，未作为实测工作集或已配置事实。内核memory.max/swap/pids/CPU速率、单worker RLIMIT_AS/CPU/NOFILE须在语义代码首指令前施加并读回。一个worker单线程、不fork、不自动重启，避免重置CPU/访问预算；独立监督者的CPU/内存/FD和kill/reap最坏时延需独立资格验证。

总窗口1800秒，工作1740秒截止以留收尾；总1000000访问含资格、baseline、mutant、输入校验、DP缓存访问、参考和重放，资格100000属于其中。达到资源、seq或域界保留INCONCLUSIVE_LIMIT/INCONCLUSIVE_DOMAIN；不通过缩域、退款或重启得到PASS。

输入16MiB、原始结果64MiB、元数据4MiB、ZIP64MiB、暂存64MiB，总文件字节政策包络212MiB。这是编码/文件负载上限；实际FS allocation/metadata和物理保障另计，formal_physical_storage_guarantee=null。256文件上限属于新类别自身合同，原行政256/native257守卫原字节保持。

输出采用有界append/每job一次保存，反例保持完整raw/参数/trace/重放，不截断后报告通过。任何写、flush、hash、CRC或完整集合验证失败只给INCONCLUSIVE/UNKNOWN，成功结论以真实持久证据可验证为前提。该条件性结果留存语义未承诺任意故障下必能保存，B1的关闭可用性义务仍独立。

执行前仍需新adapter精确hash及函数体一致性审查、具体输入实例bytes/hash、完整树硬界、监督成本和收尾时延证据、受限输出/FD验证及专项执行许可。当前这些动态/实现项未取得，FORMAL_ONLY_RESOURCE_GATE=NOT_OBTAINED，F1/F4运行0。

B1_BLOCKED_BY_CLOSE_RESERVE；B_reserve=null；B_B1-close=null；MR_CROSS_INSTANCE_ADMISSION=PROPOSED_NOT_EFFECTIVE；RESOURCE_GATE_PASS=NOT_OBTAINED；F1/F4=UNRUN_RESOURCE_GATE；PASS_BOUNDED=[]；FORMAL_ONLY_RESOURCE_GATE=NOT_OBTAINED；FORMAL_ONLY_STATUS=UNRUN_PERMISSION；PASS_FORMAL_ONLY=[]；STRICT_SEPARATION_INSTANCES=0；IMPLEMENTATION_GATE=CLOSED。
