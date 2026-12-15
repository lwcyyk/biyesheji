# 查询成本与新TCB成本边界

## Material Passport

DCL-R6-TCBQ-READ-1；READ1/review-1；2026-11-16，Asia/Shanghai。READ_ONLY_HOST＋READ_ONLY_GUEST_OBSERVED。目标Ubuntu-24.04启动一次、单Linux查询会话；boot_id=a12376c0-ed20-4bb0-ab51-54dfb244c59c。DCL业务、故障注入与F1/F4执行0。

**本轮成本为只读查询，不属于DCL模型访问或正式资格实验。** [QUERY_RESOURCE_COST.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-TCBQ-READ-1/evidence/QUERY_RESOURCE_COST.json)

|计量|实际值 / 口径|
|---|---|
|启动/客体会话|1 / 1；guest external命令21|
|WSL客户端墙钟|10.94583660000012|
|guest collector自身墙钟|0.176572246000001|
|collector峰值RSS KiB|32924|
|最大单child RSS KiB|32924|
|完整进程树聚合RSS|null；未测得|
|结束FD数|4|
|查询进程自身AS/CPU限额|256MiB / 40 CPU秒；每进程口径，非完整模型资源资格|
|新DCL预算/访问|未创建 / 0|
|新provider资源增量|null|


27条完整宿主只读命令（包括离线工具和后观察）、1个WSL外层会话及21条内层命令共49次登记调用。各命令和API有独立时间与raw摘要；离线H09的输出上限终止只针对本任务的查询进程，未对DCL注入故障。

既有全批1000000访问、校准100000、1800秒、软300秒、启动前TCB120秒、单进程AS1GiB及payload父slice TasksMax4保持。本次临时查询限制不授予FORMAL_ONLY_RESOURCE_GATE，也不代表完整树硬界已验证。

新TCB供给和见证主体的CPU/内存/任务/FD/inode/metadata/IO/fsync/停止时间仍需独立量化，外部主体不按零成本处理。

B1_BLOCKED_BY_CLOSE_RESERVE；B_reserve=null；B_B1-close=null；MR_CROSS_INSTANCE_ADMISSION=PROPOSED_NOT_EFFECTIVE；RESOURCE_GATE_PASS=NOT_OBTAINED；F1/F4=UNRUN_RESOURCE_GATE；PASS_BOUNDED=[]；FORMAL_ONLY_RESOURCE_GATE=NOT_OBTAINED；FORMAL_ONLY_STATUS=UNRUN_PERMISSION；PASS_FORMAL_ONLY=[]；STRICT_SEPARATION_INSTANCES=0；IMPLEMENTATION_GATE=CLOSED。
