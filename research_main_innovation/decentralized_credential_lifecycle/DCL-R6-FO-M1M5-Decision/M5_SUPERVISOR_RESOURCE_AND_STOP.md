# M5：TCB资源归属及停止期限

## Material Passport

DCL-R6-FO-M1M5-Decision；M1M5/review-1；2026-11-17，Asia/Shanghai。ANALYZED：只读源级/数学/合同审查；当前会话自检，无外部独立审稿或动态资格证据。92原输入、9相关源码、64冻结材料已作一次摘要核验；旧输入内容与业务源码保持。模型/REF/变异/重放/WSL/平台查询0，新增运行机制代码0。旧11,731历史摘要核验继承前序已完成审计，本阶段锁定上一交付154文件，保护基线共11,885文件；本阶段执行写范围仅为新研究目录及导航前缀。

**成熟方案选型保持；合格提供者0，STOP_LATENCY_UNRESOLVED。** 15项原监督责任逐条映射到既有五组：[SUPERVISION_15_RESPONSIBILITY_MAP.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-M1M5-Decision/evidence/SUPERVISION_15_RESPONSIBILITY_MAP.json)。 [M5_RESOURCE_AND_STOP_CONTRACT.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-M1M5-Decision/evidence/M5_RESOURCE_AND_STOP_CONTRACT.json)

|主体|真实职责|成本/故障责任|
|---|---|---|
|kernel|首指令前资源/权限/cgroup/RLIMIT|在合并parent外实施限制；kernel自身CPU/内存/IO与调度成本待定|
|PID1|unit身份、Restart=no、死亡/OOM/生命周期及watchdog接管|独立于parent；实际配置/响应时延及manager日志成本待资格|
|parent|phase token、meter、collector、唯一application writer|同一可信进程，成本合计；任意Byzantine parent超出本合同假设|
|collector|binary raw、采集观察序、预写配额|组件失效由存活parent锁存；共享进程失效走外层接管|
|meter|prospective debit、WAL、已发/inflight账|保留失败预留与歧义；worker无修改账/limit权限|
|worker|单线程、原输入/原业务函数、阶段化运行|一个worker、无fork/restart；OOM/限额命中保留INCONCLUSIVE|
|outer observer|parent失效后的unit/group/exit与raw观察|实际host/provider及CPU/AS/FD/读写界仍null；共同host故障保留UNKNOWN|

parent建议AS128MiB、CPU soft/hard119/120s、FD64、1线程、固定raw buffer64KiB；均为待批限制。FD计划18：stdio3、worker流2、grant/ack2、ledger3、active sink1、source reader1、pidfd1、manager1、timer2、directory2。实际FD峰值须资格；parent自身stderr由外层采集，采集链的writer也计M3/M4。

worker保留AS1GiB/CPU1199–1200s/FD64，整树charged memory1GiB、swap0、任务4和1core rate按原政策；parent AS与worker AS总量1.125GiB描述虚拟空间，整树charged memory1GiB另由内核约束。两者同时峰值可能触发OOM，并无存活/顺利收尾保证。两进程CPU请求合1320s，RLIMIT时间粒度/信号生效超调、manager与outer成本缺界，实际总CPU上界仍null；rate配置也不能替代累计CPU证明。

建议最大已发grant=1；可信failure latch后新grant=0，在途继续计费。此限制约束新增语义准入，当前值尚待批准/实现。parent兼collector/meter的自监督盲区由kernel的外部限制、PID1死亡检测、独立watchdog/lifetime及outer exit观察承担；parent挂起仍活着时需外部检测。具体watchdog/RuntimeMax配置仅为检测和停止请求机制。

统一动作failure_latch→revoke_grants→stop_worker→reap→preserve_evidence→terminal_verdict；raw/ledger保留贯穿过程。10类触发的检测、停止、退出见证、账状态与UNKNOWN逐条表见[FIRST_FAILURE_CONTRACT.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-M1M5-Decision/evidence/FIRST_FAILURE_CONTRACT.json)，原合同阶段/生命周期保持。旧driver的F1 limit/domain、mutation gap和finally缺口位置继承[DRIVER_BOUNDARY_POSITIONS.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-P2-Closure/evidence/DRIVER_BOUNDARY_POSITIONS.json)，本轮代码改动0。

停止总时延=检测＋dispatch＋manager调度＋signal＋不可中断IO/内核等待＋reap＋flush/核验。1740至1800仅留下60秒，保证需证明这些项合计≤60；当前各项null。任意故障时点tfail的剩余窗为1800−(tfail−T0)，封存末段的窗口可小于60秒，须逐阶段计费和保留余量。固定sleep、单次测试最大值、SIGKILL请求或unit超时都不能给出普遍硬上界。若manager/host失效或exit/raw证据缺失，执行错误与证据/退出UNKNOWN分轴保留；B1物理关闭/独立硬件退出见证继续独立。

FO-P1=USER_APPROVED_SCOPE_ONLY；FO-P2=BLOCKED_NOT_EFFECTIVE；FO-P3=PREPARED_NOT_SUBMITTABLE；FORMAL_ONLY_RESOURCE_GATE=NOT_OBTAINED；FORMAL_ONLY_STATUS=UNRUN_PERMISSION；PASS_FORMAL_ONLY=[]；RESOURCE_GATE_PASS=NOT_OBTAINED；F1/F4=UNRUN_RESOURCE_GATE；PASS_BOUNDED=[]；B1_BLOCKED_BY_CLOSE_RESERVE；B_reserve/B_B1-close=null；MR_CROSS_INSTANCE_ADMISSION=PROPOSED_NOT_EFFECTIVE；STRICT_SEPARATION_INSTANCES=0；IMPLEMENTATION_GATE=CLOSED。
