# inode、配额与保留块

## Material Passport

DCL-R6-TCBQ-READ-1；READ1/review-1；2026-11-16，Asia/Shanghai。READ_ONLY_HOST＋READ_ONLY_GUEST_OBSERVED。目标Ubuntu-24.04启动一次、单Linux查询会话；boot_id=a12376c0-ed20-4bb0-ab51-54dfb244c59c。DCL业务、故障注入与F1/F4执行0。

**PROVED：ext4当前有大量空闲inode及root保留块。关闭专用供给继续UNRESOLVED。**

|指标|原始采样|
|---|---|
|API inode total/free/favail|67108864 / 66617324 / 66617324|
|df inode total/used/free|67108864 / 491539 / 66617325|
|SB reserved blocks|13421772|
|block size|4096|
|reserved bytes|54975578112|
|reserved uid/gid|0 (user root) / 0 (group root)|
|quota mount flags|[]|
|quota/project SB feature|False|
|quota命令|未安装；未安装新工具|


dumpe2fs -h只读输出记录Reserved block count、owner、inode、journal与FS features。当前挂载未见usrquota/grpquota/prjquota，superblock未见quota/project feature；逐用户kernel quota报告未取得，保持PARTIAL。guest查询没有权限绕过；宿主配额读取被拒绝单独保留。[FILESYSTEM_AND_QUOTA_FINDINGS.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-TCBQ-READ-1/evidence/FILESYSTEM_AND_QUOTA_FINDINGS.json)

13421772个保留块合54975578112字节，它们由uid0/gid0使用。其他Root记录及同Root主日志可以与关闭争用该通用供给；该计数未提供B1排他底线，也没有为STOP新inode或目录/journal操作预留专用对象。

ext4的内部保留inode/journal对象与应用可分配的新inode是不同职责。当前未取得专门的B1 inode/metadata供给凭据。动态VHDX的guest块计数还依赖宿主真实分配，不能由root reserved counter推导未来D:空间保证。

B1_BLOCKED_BY_CLOSE_RESERVE；B_reserve=null；B_B1-close=null；MR_CROSS_INSTANCE_ADMISSION=PROPOSED_NOT_EFFECTIVE；RESOURCE_GATE_PASS=NOT_OBTAINED；F1/F4=UNRUN_RESOURCE_GATE；PASS_BOUNDED=[]；FORMAL_ONLY_RESOURCE_GATE=NOT_OBTAINED；FORMAL_ONLY_STATUS=UNRUN_PERMISSION；PASS_FORMAL_ONLY=[]；STRICT_SEPARATION_INSTANCES=0；IMPLEMENTATION_GATE=CLOSED。
