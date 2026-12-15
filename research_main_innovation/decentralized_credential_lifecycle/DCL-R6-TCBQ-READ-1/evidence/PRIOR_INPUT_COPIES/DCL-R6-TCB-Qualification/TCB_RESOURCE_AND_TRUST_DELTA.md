# 资源、容量与信任增量

## Material Passport

DCL-R6-TCB-Qualification；TCBQ/review-1；2026-11-16，Asia/Shanghai。ANALYZED＋READ_ONLY_HOST_OBSERVED。新增证据来自8条完整只读采集命令、注册KEY_READ和宿主卷API，另保存1次引导查询观察。本轮Linux exec/发行版启动/DCL业务/故障注入/F1/F4执行均为0。

**新增机制实际成本尚未实例化；外部TCB成本不按零计。** [RESOURCE_AND_CAPACITY_DELTA.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-TCB-Qualification/evidence/RESOURCE_AND_CAPACITY_DELTA.json)

|原资源合同|原值|
|---|---|
|total_visits|1000000|
|calibration_visits|100000|
|total_wall_seconds|1800|
|calibration_soft_seconds|300|
|pre_TCB_seconds|120|
|per_process_RLIMIT_AS|1073741824|
|payload_parent_TasksMax|4|


本轮实际工作为8条完整只读命令，另有1次引导查询、注册读取和宿主卷API。8条命令记录墙钟合计3.609756秒、stdout/stderr原始字节合计1189；该计量未包含全部行政工作或全部API时长。CPU/内存/FD峰值未采集，保持null。

|待选TCB成本|当前值 / 责任|
|---|---|
|新权限、进程/服务数量及生命周期|null；可复用既有主体但扩责仍需审批|
|CPU/内存/FD/IO/fsync/syscall/停止时延|null；需全流程和外部监督开销包络|
|持久对象/inode/data/metadata/temp/witness/index|null；现有条件路径/编码式不足以实例化物理pool|
|故障域|已证VHD与host_control共D:分区；新独立域证书null|
|实际机制部署/新增服务|0 / 0；原资源合同与现有账保持|


新增主体位于payload slice内时，应把线程、helper及子进程计入TasksMax4；放在外部时需给出独立CPU/AS/任务/FD/I/O/时延包络。原AS4-PAYLOAD/1条件不自动覆盖外层provider或host。

物理存储责任要求保护data/inode/metadata/暂存并排除普通写入侵占；退出责任要求观察者在目标死亡后仍存活并持久提交。这两项扩责可审议复用Root、systemd和host，当前尚未给出可生效的具体实现/部署。新增TCB所有null继续保留，未用猜测数字填充。

RESOURCE_GATE_PASS=NOT_OBTAINED；F1/F4=UNRUN_RESOURCE_GATE；MR_CROSS_INSTANCE_ADMISSION=PROPOSED_NOT_EFFECTIVE；PASS_BOUNDED=[]；FORMAL_ONLY_RESOURCE_GATE=NOT_OBTAINED；FORMAL_ONLY_STATUS=UNRUN_PERMISSION；PASS_FORMAL_ONLY=[]；STRICT_SEPARATION_INSTANCES=0；IMPLEMENTATION_GATE=CLOSED。
