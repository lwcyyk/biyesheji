# 一次受控原生资格验证的条件准备

## Material Passport

DCL-R6-TCB-Qualification；TCBQ/review-1；2026-11-16，Asia/Shanghai。ANALYZED＋READ_ONLY_HOST_OBSERVED。新增证据来自8条完整只读采集命令、注册KEY_READ和宿主卷API，另保存1次引导查询观察。本轮Linux exec/发行版启动/DCL业务/故障注入/F1/F4执行均为0。

**PREPARED_CONDITIONAL_NOT_SUBMITTED。** 本轮只形成申请准备。TCB合同尚未明确批准，provider未选定，隔离容量/时限/外部reaper和证据保留仍为null，因此尚无可执行原生故障实验。[CONTROLLED_NATIVE_PROBE_SPEC.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-TCB-Qualification/evidence/CONTROLLED_NATIVE_PROBE_SPEC.json)

|后续场景|必须取得的真实证据|
|---|---|
|正常与main额度耗尽|真实最后raw/cursor、固定异常吸收及普通新工作拒绝|
|STOP_REQUEST首次发布|新/预留对象的身份、data/inode/目录barrier和durability原件|
|零inode、data/metadata ENOSPC|仅在可销毁隔离后端施加有界压力，记录provider保护是否有效|
|受控EIO与Root死亡|停止执行、退出确认、持久结果和UNKNOWN各轴独立|
|Receiver实际退出|外部身份绑定观察、精确可取得状态及受保护收据|
|native/admin与清理|分轴裁决，不由部分文件或子进程返回推定完成|


任何故障实验都需新批准的可销毁环境、严格资源/磁盘/inode峰值、最大时长及外部停止/回收能力。真实用户数据、无关单位和当前旧batch14账均排除。当前故障命令、harness/oracle机制代码、新服务与实验实例创建均为0。

前提顺序为：TCB原则与真实provider/定量合同批准→确切源码/部署授权和版本锁→独立资源/清理准备→专项原生故障测试授权。达到这些前提后才可提交可执行的一次申请；其结果也分别用于provider资格与B1准入，不自动授予完整链。

下一项更小的可审议动作是TCBQ-READ-1：若发行版仍Stopped，明确授权受控启动Ubuntu-24.04后，只读取实际Linux能力。建议Linux查询总墙钟≤60秒、最多10条，每条≤5秒；这些是待批政策上限。[NEXT_READ_ONLY_QUERY_REQUEST.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-TCB-Qualification/evidence/NEXT_READ_ONLY_QUERY_REQUEST.json)

|只读命令提案|目标|
|---|---|
|["/usr/bin/id"]|已有目标元数据；不调用DCL入口|
|["/bin/cat","/proc/sys/kernel/random/boot_id"]|已有目标元数据；不调用DCL入口|
|["/usr/bin/findmnt","--json","--target","/var/lib/dcl-r6/batch14"]|已有目标元数据；不调用DCL入口|
|["/usr/bin/stat","-f","/var/lib/dcl-r6/batch14"]|已有目标元数据；不调用DCL入口|
|["/bin/cat","/proc/filesystems"]|已有目标元数据；不调用DCL入口|
|["/usr/bin/systemctl","list-units","--all","--no-pager","dclr6batch14*"]|已有目标元数据；不调用DCL入口|


该动作只补充mount/statfs/quota/inode/manager可观察性，无法单独证明任意未来ENOSPC/EIO下的成功。当前host配额查询权限不足可由操作者提供受信只读导出或另行授权相应查询；本轮无自动提权。

RESOURCE_GATE_PASS=NOT_OBTAINED；F1/F4=UNRUN_RESOURCE_GATE；MR_CROSS_INSTANCE_ADMISSION=PROPOSED_NOT_EFFECTIVE；PASS_BOUNDED=[]；FORMAL_ONLY_RESOURCE_GATE=NOT_OBTAINED；FORMAL_ONLY_STATUS=UNRUN_PERMISSION；PASS_FORMAL_ONLY=[]；STRICT_SEPARATION_INSTANCES=0；IMPLEMENTATION_GATE=CLOSED。
