# 标准存储与见证方案及TCB成本

## Material Passport

DCL-R6-B1-StorageWitness-Decision；B1-StorageWitness-Decision/review-1；2026-11-16，Asia/Shanghai。ANALYZED：冻结源码、已保存执行原件、条件代数及合同裁决。本轮目标模块导入、WSL、动态故障、F1/F4执行均为0。历史观测与当前条件推论分别标注。

**仅形成工程合同选项；实际backend、provider和新增进程数量保持未选定。** [STORAGE_AND_TCB_OPTIONS.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-B1-StorageWitness-Decision/evidence/STORAGE_AND_TCB_OPTIONS.json)

|选项|新增TCB责任|能力/兼容边界|当前状态|
|---|---|---|---|
|K0 retain present RootIPC/BC and rely on later admin|none; current obligation unmet|zero-inode counterexample and no guaranteed Receiver self-exit retention；|REJECT_FOR_DIRECT_ADMISSION|
|K1 bounded preallocated WAL/slots with reuse of existing observer components|new storage/exclusion and durable witness responsibilities; new processes can be0 only after exact mapping|precreated allocated data/metadata, bounded field formats, immutable originals/projection and independent final receipt；current RootIPC always creates temp; current native parser requires original waitpid and paths. Adapter/source/collector changes exceed original two-file assumption and need new exact scope|CONTRACT_OPTION_ONLY|
|K2 dedicated protected capacity preserving existing publication interface|provider enforces data+inode+metadata floor and ordinary/external writer exclusion; observer retention added|all target/staging domains mapped; RootIPC same-st_dev preserved; backend and VHD/host capacity proof; ordinary workload ceilings；quota upper bound or separate directory alone is insufficient; deployment/device/mount authority and new contract required|CONTRACT_OPTION_ONLY|
|K3 independent guardian/store for postmortem receipt|explicit added observer/retention principal or extended existing manager/host duty|bounded target list, pidfd or instance-bound manager evidence; exact parent status only where legitimately sourced; protected durable receipt；new receipt does not replace existing waitpid/native policy without separately reviewed semantic change|CONTRACT_OPTION_ONLY|

最小新增的是两项可信责任：物理可用性及排他保留；独立退出事实的可信观察与持久留存。现有systemd/host可以承担其中部分责任，因此新增常驻进程数量的工程下界可为0；新增职责的CPU、内存、FD、I/O、barrier、持久字节和故障依赖仍需实际核算。当前没有新增daemon或权限。

K1采用成熟有界WAL/预建槽位，需真实分配、禁止释放/打洞及审查COW/薄置备与宿主容量；其就地槽位协议与现有随机tmp发布格式存在接口差异。K2尝试保持原发布器，provider必须额外保证每次新inode、目录/rename和同步所需资源，并隔离普通消费者。目录配额最大值只给使用上限，能否形成可用底线依赖更强的供给/排他合同。

K3覆盖Receiver和Root自身死亡后的见证留存，须在实际观察对象失效前绑定身份，并在记录提交前保持观察者生命周期。它可用既有manager/host，也可另选guardian；新增组件/权限/服务均需新信任范围、精确文件diff和独立授权。物理保障与观察职责可以由同一实体承载，但其共因故障须写入模型。

当前B1原两文件维护范围无法自动覆盖新allocator、RootIPC接口、部署/mount、observer协议及native原件替代。若后续需要这些改动，必须重新给出具体范围与来源绑定；本轮RootIPC、C09、Guard、预算和seal/finalizer保持原字节。

原资源合同继续：全批访问≤1000000、校准≤100000、墙钟≤1800秒、校准软300秒、启动前TCB120秒、单进程RLIMIT_AS≤1GiB、payload父slice TasksMax=4。原coordinator父子及STOP服务在payload slice之外；它们的既有/新增资源都需各自包络，TasksMax4只覆盖该slice。新增主体放入slice时应计线程、helper和子进程；放在外部时应显式增加独立包络，原AS4-PAYLOAD/1条件保持。[RESOURCE_IMPACT_MODEL.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-B1-StorageWitness-Decision/evidence/RESOURCE_IMPACT_MODEL.json)

当前Δprocess/memory/FD/IO/fsync/syscall/time及storage wait界均为null。31次helper fsync只适用既有健康Receiver示例，2304次只适用既有预付事务；两者均未包含新provider的全部成本。

RESOURCE_GATE_PASS=NOT_OBTAINED；F1=UNRUN_RESOURCE_GATE；F4=UNRUN_RESOURCE_GATE；MR_CROSS_INSTANCE_ADMISSION=PROPOSED_NOT_EFFECTIVE；STRICT_SEPARATION_INSTANCES=0；PASS_BOUNDED=[]；IMPLEMENTATION_GATE=CLOSED。
