# 物理provider资格与路线B

## Material Passport

DCL-R6-TCBQ-READ-1；READ1/review-1；2026-11-16，Asia/Shanghai。READ_ONLY_HOST＋READ_ONLY_GUEST_OBSERVED。目标Ubuntu-24.04启动一次、单Linux查询会话；boot_id=a12376c0-ed20-4bb0-ab51-54dfb244c59c。DCL业务、故障注入与F1/F4执行0。

**PROVIDER_NOT_QUALIFIED；合格物理provider0。唯一路线B：TCB_REQUIRES_ADDITIONAL_PROVIDER。** [PROVIDER_QUALIFICATION.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-TCBQ-READ-1/evidence/PROVIDER_QUALIFICATION.json)

|资格要求|状态|证据与缺口|
|---|---|---|
|real components and owner|PROVED|ext4 kernel/root0 and NTFS/D: mapping real|
|protected physical capacity|UNRESOLVED|dynamic VHD and shared host volume; no dedicated commitment|
|data floor|PARTIAL|existing allocated extents and generic reserved ext4 blocks, no B1 exclusion|
|close inode/equivalent objects|BLOCKED|no dedicated object used by RootIPC106|
|close metadata floor|UNRESOLVED|directory/journal/COW/flush requirement uninstantiated|
|temporary object supply|BLOCKED|current publisher creates fresh inode|
|ordinary writer exclusion|BLOCKED|root reserve is shared by other Root writers|
|durability order|CONDITIONAL_PROVED|existing full write/fsync/rename/barriers source unchanged; fault validation unrun|
|ENOSPC responsibility|PARTIAL|source handles errors/UNKNOWN; no guarantee of saving all facts|
|fault domain map|PROVED|guest batch ext4; host witness drvfs, both backing on D: disk0 partition2|
|independent raw evidence|PROVED|current raw queries/hash records|
|new resource costs|UNRESOLVED|provider delta still null|


本次真实ext4、通用root reserve、现存allocated对象和宿主动态VHDX已取得证据；普通Root日志与其他D:消费者的排除、close inode/metadata/暂存峰值及宿主backing承诺尚缺。因此STOP_REQUEST首次新inode反例仍未被排除，未将只读查询当成ENOSPC保障验证。

最小新增职责为：保护实际data/inode/目录/journal/COW/temp供给，并排除普通writer；由独立存活主体绑定Receiver真实退出并持久留存。可审复用Root、systemd和host，新增常驻主体尚未选定；本轮无部署。

B_reserve/B_B1-close继续null，缺定量wire/witness/index、实际排他底线与metadata成本。当前用户仍允许新TCB合同审议，未选择拒绝新责任，因此本轮保持路线B，不擅自宣告整个B1项目终止。[B1_TCB_REVIEW_DRAFT.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-TCBQ-READ-1/proposals/B1_TCB_REVIEW_DRAFT.json)

成熟G的预分配WAL/受保护区域/外部observer和持久收据继续覆盖候选，严格分离实例0，机制实现门关闭。

B1_BLOCKED_BY_CLOSE_RESERVE；B_reserve=null；B_B1-close=null；MR_CROSS_INSTANCE_ADMISSION=PROPOSED_NOT_EFFECTIVE；RESOURCE_GATE_PASS=NOT_OBTAINED；F1/F4=UNRUN_RESOURCE_GATE；PASS_BOUNDED=[]；FORMAL_ONLY_RESOURCE_GATE=NOT_OBTAINED；FORMAL_ONLY_STATUS=UNRUN_PERMISSION；PASS_FORMAL_ONLY=[]；STRICT_SEPARATION_INSTANCES=0；IMPLEMENTATION_GATE=CLOSED。
