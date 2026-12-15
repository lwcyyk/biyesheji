# 既有对象与实际块分配

## Material Passport

DCL-R6-TCBQ-READ-1；READ1/review-1；2026-11-16，Asia/Shanghai。READ_ONLY_HOST＋READ_ONLY_GUEST_OBSERVED。目标Ubuntu-24.04启动一次、单Linux查询会话；boot_id=a12376c0-ed20-4bb0-ab51-54dfb244c59c。DCL业务、故障注入与F1/F4执行0。

**PREALLOCATED_CLOSE_OBJECT_NOT_FOUND。** 该结论限定为冻结关闭实现会使用的路径及当前相关reservation/quota/staging/lock对象，未扫描无关全系统。[PRECREATED_OBJECT_ASSESSMENT.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-TCBQ-READ-1/evidence/PRECREATED_OBJECT_ASSESSMENT.json)

|对象|存在|size / allocated bytes|inode|
|---|---|---|---|
|/var/lib/dcl-r6/batch14/out/visits.bin|True|24 / 4096|283616|
|/var/lib/dcl-r6/batch14/out/visits.bin.intent.json|True|260 / 4096|2509|
|/var/lib/dcl-r6/batch14/out/visits.bin.journal.jsonl|True|1364367 / 1372160|283617|
|/var/lib/dcl-r6/batch14/out/STOP_REQUEST.json|False|None / None|null|
|/var/lib/dcl-r6/batch14/inputs/CLOSED.json|True|171 / 4096|328729|
|/var/lib/dcl-r6/batch14/inputs/STOP_ARMED.json|True|304 / 4096|283620|
|/var/lib/dcl-r6/batch14/inputs/c09_lifecycle.lock|True|0 / 0|328728|
|/var/lib/dcl-r6/batch14/inputs/root_private/c09_events.jsonl|False|None / None|null|
|/var/lib/dcl-r6/batch14/inputs/root_private/boot/activation.lock|True|0 / 0|283598|
|/var/lib/dcl-r6/batch14/inputs/root_private/boot/activation.json|True|1207 / 4096|283604|
|/var/lib/dcl-r6/batch14/inputs/root_private/boot/mr_close.lock|False|None / None|null|
|/var/lib/dcl-r6/batch14/inputs/root_private/boot/mr_close_state.json|False|None / None|null|


原budget、CLOSED、STOP_ARMED和activation有实际块分配迹象；它们需要保留原职责和字节。c09_lifecycle.lock与activation.lock数据块0，但已经占有inode。它们无法按现有RootIPC106逻辑充当新的.publish对象。STOP_REQUEST和当前C09事件文件缺席；未发现被冻结publisher消费的专用关闭预分配池。

Python暴露posix_fallocate接口，但本轮未调用它，也未执行truncate、dd或任何分配测试。当前guest st_blocks和VHDX AllocationSize分别证明其各层已分配情况；两者之间的特定extent映射、排他保持、COW/回收与持久化保障仍待provider合同。

通用ext4保留块登记为PHYSICAL_RESERVE_CANDIDATE_ONLY。累计预付266752 bytes仍按原计量解释，未转换为关闭保留容量。

B1_BLOCKED_BY_CLOSE_RESERVE；B_reserve=null；B_B1-close=null；MR_CROSS_INSTANCE_ADMISSION=PROPOSED_NOT_EFFECTIVE；RESOURCE_GATE_PASS=NOT_OBTAINED；F1/F4=UNRUN_RESOURCE_GATE；PASS_BOUNDED=[]；FORMAL_ONLY_RESOURCE_GATE=NOT_OBTAINED；FORMAL_ONLY_STATUS=UNRUN_PERMISSION；PASS_FORMAL_ONLY=[]；STRICT_SEPARATION_INSTANCES=0；IMPLEMENTATION_GATE=CLOSED。
