# 实际物理存储提供者盘点

## Material Passport

DCL-R6-B1-StorageWitness-Decision；B1-StorageWitness-Decision/review-1；2026-11-16，Asia/Shanghai。ANALYZED：冻结源码、已保存执行原件、条件代数及合同裁决。本轮目标模块导入、WSL、动态故障、F1/F4执行均为0。历史观测与当前条件推论分别标注。

**本轮审查集合内合格provider为0。** 这是冻结部署及已保存证据的结论；当前Linux活动挂载状态保持未查询。[PHYSICAL_PROVIDER_INVENTORY.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-B1-StorageWitness-Decision/evidence/PHYSICAL_PROVIDER_INVENTORY.json)

|ID / provider|owner / write authority|故障域 / 隔离|capacity / reservation / metadata|持久与失败|
|---|---|---|---|---|
|P01 RootIPC/1|Root publisher; STOP destination999:989/0600；Root-only helper; out later writable by payload owner|private/out same st_dev; actual mount/device map unqueried；no certified close floor/exclusion|均null；NOT_OBTAINED/NOT_OBTAINED|full write, file fsync, rename, directory fsync conditional on success；ENOSPC/EIO may leave private temp or changed but durability-unconfirmed destination|
|P02 BC.Store|Root0:0/0600 under boot0700；Root only|boot under same RootIPC private filesystem；no certified close floor/exclusion|均null；NOT_OBTAINED/NOT_OBTAINED|exclusive/create or new .bc; file and directory sync if completed；mkdir/lock/create/write/rename/fsync can fail; no independent backend|
|P03 existing ledger/lock/identity files and sealed memfd|existing authorized owners；budget/capability semantics prohibit repurposing|batch filesystem for files; volatile memory for memfd；no certified close floor/exclusion|均null；only actual retained bytes; reusable close floor NOT_OBTAINED/NOT_OBTAINED|historical complete prefix only; sealed memfd is not crash-persistent；truncate/overwrite can destroy budget/identity; current close still needs new temp|
|P04 dedicated bounded physical region|unassigned；unassigned|unassigned device/FS/host domain；no certified close floor/exclusion|均null；NOT_OBTAINED/NOT_OBTAINED|conditional engineering option only；directory creation or quota maximum supplies no minimum; backend/COW/host overcommit remains a dependency|
|P05 systemd manager and logging subsystem|system manager; logger retention owner unbound；existing privileged manager query; retention writer unbound|manager RAM; persistent journal storage/mount/quota unbound；no certified close floor/exclusion|均null；NOT_OBTAINED/NOT_OBTAINED|manager observation is not a committed durable receipt；unit GC/reboot/restart/reset or shared ENOSPC can lose state; journal receipt not guaranteed|
|P06 Windows host control evidence|existing host process/operator；existing host process|host_control on D:; relation to WSL backing disk unproven；no certified close floor/exclusion|均null；NOT_OBTAINED/NOT_OBTAINED|current write_text/streams/archive; physical floor and fsync contract unbound；host death/full disk or WSL audit failure; client exit cannot certify each Linux role|
|P07 other approved storage provider|unassigned；unassigned|unassigned；no certified close floor/exclusion|均null；NOT_OBTAINED/NOT_OBTAINED|not evidenced；actual existence, permission and protected capacity require new evidence; no global absence claim|

四项能力分别核验：逻辑close额度尚未建立；某些历史文件已有长度和字节；覆盖所有后续关闭操作的物理数据底线尚缺；新增inode、rename和持久metadata底线也尚缺。已有文件长度或一个空锁文件只证明该对象当时存在。

RootIPC保证private/out同st_dev，Root安全目录、owner/mode/no-link/ACL及发布顺序。STOP最终owner为999:989/0600，out为999所有；发布者的Root权限与目标后续访问权限均按现有policy理解，独立容量排他仍需provider证明。BC.Store boot位于相同private命名空间，无法由目录私有性推得另一物理故障域。[src/root_ipc.py:30](D:/毕业设计/DCL-R6-isolated-verification/ra01/src/root_ipc.py:30) [src/root_ipc.py:80](D:/毕业设计/DCL-R6-isolated-verification/ra01/src/root_ipc.py:80) [src/boot_continuity.py:65](D:/毕业设计/DCL-R6-isolated-verification/ra01/src/boot_continuity.py:65)

冻结preparation_commands创建目录、安装slice并核验systemd配置，未包含关闭pool的分配或保留凭据。对五个相关模块的限定搜索未见fallocate/posix_fallocate/ftruncate/statvfs/disk_usage调用。这些局部结果支持“当前保障未取得”；它们没有构成对整台计算机全部存储的排他性调查。[DEPLOYMENT_AND_HISTORY_FACTS.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-B1-StorageWitness-Decision/evidence/DEPLOYMENT_AND_HISTORY_FACTS.json)

systemd有真实观察能力，但RAM单位状态与日志持久保留各有生命周期；Windows控制目录有真实写入路径，但D:与WSL后端的物理关联、保留及flush保证尚无证书。命名空间分开也可能共享底层盘、电源或宿主可分配容量。[PRIMARY_REFERENCE_NOTES.md](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-B1-StorageWitness-Decision/evidence/PRIMARY_REFERENCE_NOTES.md)

RESOURCE_GATE_PASS=NOT_OBTAINED；F1=UNRUN_RESOURCE_GATE；F4=UNRUN_RESOURCE_GATE；MR_CROSS_INSTANCE_ADMISSION=PROPOSED_NOT_EFFECTIVE；STRICT_SEPARATION_INSTANCES=0；PASS_BOUNDED=[]；IMPLEMENTATION_GATE=CLOSED。
