# 持久化故障域矩阵

## Material Passport

DCL-R6-TCBQ-READ-1；READ1/review-1；2026-11-16，Asia/Shanghai。READ_ONLY_HOST＋READ_ONLY_GUEST_OBSERVED。目标Ubuntu-24.04启动一次、单Linux查询会话；boot_id=a12376c0-ed20-4bb0-ab51-54dfb244c59c。DCL业务、故障注入与F1/F4执行0。

|失败场景|已知事实|保留边界|
|---|---|---|
|main logical allowance exhausted|no ordinary new observation under future quota; current quota not activated|requires provider floor; current no guarantee|
|ext4 allocatable inode exhausted|RootIPC106 new staging may fail|reserved block count does not supply inode|
|root reserved blocks depleted by ordinary Root writers|same Root access class can consume generic reserve|no exclusive close pool|
|D: allocation pressure|dynamic VHD growth and host_control share host volume|guest virtual free bytes exceed current host backing availability|
|guest EIO/readonly remount|stop actions and durable evidence independent|affected receipts UNKNOWN|
|Root/Receiver dies|surviving manager/pidfd/real parent may observe their legitimate fact|current independent receipt source absent; exact lost waitpid UNKNOWN|
|unit GC/reboot/power loss|volatile manager state may be lost|must prebind and durably commit before loss; current channel unqualified|


只读观察支持“当前可用资源/当前allocated字节”；对未来ENOSPC/EIO、Root死亡、GC或宿主断电仍采用显式故障模型。新工作拒绝、实际停止、退出确认、关闭记录持久化、native seal、行政封存分别裁决。

本轮未执行这些故障。源代码中在RootIPC/BC持久失败后仍可尝试停止，但跨进程共享STOP与完整证据能否保存继续依实际结果，缺失轴保持UNKNOWN。宿主D:的共同供给风险未由不同guest st_dev排除。

B1_BLOCKED_BY_CLOSE_RESERVE；B_reserve=null；B_B1-close=null；MR_CROSS_INSTANCE_ADMISSION=PROPOSED_NOT_EFFECTIVE；RESOURCE_GATE_PASS=NOT_OBTAINED；F1/F4=UNRUN_RESOURCE_GATE；PASS_BOUNDED=[]；FORMAL_ONLY_RESOURCE_GATE=NOT_OBTAINED；FORMAL_ONLY_STATUS=UNRUN_PERMISSION；PASS_FORMAL_ONLY=[]；STRICT_SEPARATION_INSTANCES=0；IMPLEMENTATION_GATE=CLOSED。
