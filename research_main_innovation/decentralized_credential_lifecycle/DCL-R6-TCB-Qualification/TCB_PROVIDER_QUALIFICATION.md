# TCB提供者资格裁决

## Material Passport

DCL-R6-TCB-Qualification；TCBQ/review-1；2026-11-16，Asia/Shanghai。ANALYZED＋READ_ONLY_HOST_OBSERVED。新增证据来自8条完整只读采集命令、注册KEY_READ和宿主卷API，另保存1次引导查询观察。本轮Linux exec/发行版启动/DCL业务/故障注入/F1/F4执行均为0。

**TCB_PROVIDER_NOT_IDENTIFIED。** 既有7类存储候选和6类观察主体直接复用；本轮仅引入宿主实测信息，未再次枚举36类生产者或204调用点。[PROVIDER_QUALIFICATION.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-TCB-Qualification/evidence/PROVIDER_QUALIFICATION.json)

|方案|既有能力|待证明责任|当前资格|
|---|---|---|---|
|P1 existing RootIPC/BC.Store|known frozen publication sequence; guest backend currently unqueried|pre-admission protected data+inode+directory+journal/COW/temp floor and exclusion certificate|UNQUALIFIED|
|P2 existing coordinator and systemd|frozen parent waitpid / pidfd / service main fields; current unit not queried|prebound Receiver InvocationID/main identity and durable commit before GC/reboot on protected storage|UNQUALIFIED|
|P3 existing Windows host entry/finalizer|actual control path plus WSL client wait; current WSL stopped|precise Receiver outcome source and protected durable channel; same D: partition shares capacity/device failure|UNQUALIFIED|
|P4 new independent duty bearer if reuse cannot qualify|not deployed or selected|exact actor/permission/process lifecycle/resource/domain contract and approval|UNSELECTED|


当前真实组件包括注册发行版及VHDX、NTFS宿主卷、冻结RootIPC/BC、systemd接口调用者和host entry。能够承诺必要关闭data/inode/metadata底线的实际provider尚未选定；独立Receiver退出持久保留provider也为null。组件存在、接口支持、配额最大值与物理最小供给各有独立证明责任。

本轮主裁决沿用路线B合同责任，B1_BLOCKED_BY_CLOSE_RESERVE保持。当前缺少实际provider证书和可执行隔离实验条件，因此尚未取得TCB_PROVIDER_CANDIDATE_ONLY或TCB_CONTRACT_READY_FOR_APPROVAL。有限原则稿可审议，生效条件仍未满足。

同一冻结源码的重复审查到此停止。最少新输入为：受控启动后Linux只读元数据、真实保留/排他提供者凭据、身份绑定退出收据的留存责任，以及新增TCB资源与权限选择。[NEXT_READ_ONLY_QUERY_REQUEST.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-TCB-Qualification/evidence/NEXT_READ_ONLY_QUERY_REQUEST.json)

RESOURCE_GATE_PASS=NOT_OBTAINED；F1/F4=UNRUN_RESOURCE_GATE；MR_CROSS_INSTANCE_ADMISSION=PROPOSED_NOT_EFFECTIVE；PASS_BOUNDED=[]；FORMAL_ONLY_RESOURCE_GATE=NOT_OBTAINED；FORMAL_ONLY_STATUS=UNRUN_PERMISSION；PASS_FORMAL_ONLY=[]；STRICT_SEPARATION_INSTANCES=0；IMPLEMENTATION_GATE=CLOSED。
