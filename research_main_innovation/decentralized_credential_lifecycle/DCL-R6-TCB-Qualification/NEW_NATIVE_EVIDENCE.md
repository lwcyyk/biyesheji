# 新增平台证据与严格只读边界

## Material Passport

DCL-R6-TCB-Qualification；TCBQ/review-1；2026-11-16，Asia/Shanghai。ANALYZED＋READ_ONLY_HOST_OBSERVED。新增证据来自8条完整只读采集命令、注册KEY_READ和宿主卷API，另保存1次引导查询观察。本轮Linux exec/发行版启动/DCL业务/故障注入/F1/F4执行均为0。

**新增真实宿主平台证据已取得；新增provider资格证据为NO_NEW_PROVIDER_EVIDENCE。** 本报告文件名沿用交付要求，实际观察层级明确为Windows宿主，Linux boot_id=null。[NEW_PLATFORM_FACTS.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-TCB-Qualification/evidence/NEW_PLATFORM_FACTS.json)

当前身份为小豆子\a1887，SID以原始采集记录为准，IsElevated=false。Windows启动时间由CIM取得。引导查询发现无运行WSL发行版，完整采集再次确认Ubuntu-24.04为Stopped。本轮避免执行会自动启动它的WSL --exec；也未挂载VHDX或进行空间/创建inode探测。

|ID|目标 / 退出码|时间与原始输出|
|---|---|---|
|H01_IDENTITY|Windows current token；exit=0|2026-11-16T11:30:29.836859+00:00 → 2026-11-16T11:30:29.930511+00:00；[stdout](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-TCB-Qualification/evidence/PLATFORM_RAW/H01_IDENTITY.stdout.raw) / [stderr](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-TCB-Qualification/evidence/PLATFORM_RAW/H01_IDENTITY.stderr.raw)|
|H02_HOST_BOOT|Windows token/OS boot metadata；exit=0|2026-11-16T11:30:29.930645+00:00 → 2026-11-16T11:30:31.498849+00:00；[stdout](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-TCB-Qualification/evidence/PLATFORM_RAW/H02_HOST_BOOT.stdout.raw) / [stderr](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-TCB-Qualification/evidence/PLATFORM_RAW/H02_HOST_BOOT.stderr.raw)|
|H03_WSL_RUNNING|already-running WSL distributions；exit=0|2026-11-16T11:30:31.498960+00:00 → 2026-11-16T11:30:31.655685+00:00；[stdout](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-TCB-Qualification/evidence/PLATFORM_RAW/H03_WSL_RUNNING.stdout.raw) / [stderr](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-TCB-Qualification/evidence/PLATFORM_RAW/H03_WSL_RUNNING.stderr.raw)|
|H04_WSL_REGISTERED|registered distributions/state/version；exit=0|2026-11-16T11:30:31.655726+00:00 → 2026-11-16T11:30:31.814558+00:00；[stdout](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-TCB-Qualification/evidence/PLATFORM_RAW/H04_WSL_REGISTERED.stdout.raw) / [stderr](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-TCB-Qualification/evidence/PLATFORM_RAW/H04_WSL_REGISTERED.stderr.raw)|
|H05_WSL_VERSION|installed WSL interface version；exit=0|2026-11-16T11:30:31.817261+00:00 → 2026-11-16T11:30:31.951609+00:00；[stdout](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-TCB-Qualification/evidence/PLATFORM_RAW/H05_WSL_VERSION.stdout.raw) / [stderr](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-TCB-Qualification/evidence/PLATFORM_RAW/H05_WSL_VERSION.stderr.raw)|
|H06_WSL_STATUS|WSL default configuration；exit=0|2026-11-16T11:30:31.951659+00:00 → 2026-11-16T11:30:32.116239+00:00；[stdout](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-TCB-Qualification/evidence/PLATFORM_RAW/H06_WSL_STATUS.stdout.raw) / [stderr](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-TCB-Qualification/evidence/PLATFORM_RAW/H06_WSL_STATUS.stderr.raw)|
|H_QUOTA_D|Windows D: existing quota settings only；exit=1|2026-11-16T11:30:32.123652+00:00 → 2026-11-16T11:30:32.216168+00:00；[stdout](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-TCB-Qualification/evidence/PLATFORM_RAW/H_QUOTA_D.stdout.raw) / [stderr](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-TCB-Qualification/evidence/PLATFORM_RAW/H_QUOTA_D.stderr.raw)|
|H07_HOST_DISK_MAPPING|target host-control/VHD drive physical disk association；exit=0|2026-11-16T11:30:32.217713+00:00 → 2026-11-16T11:30:33.458559+00:00；[stdout](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-TCB-Qualification/evidence/PLATFORM_RAW/H07_HOST_DISK_MAPPING.stdout.raw) / [stderr](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-TCB-Qualification/evidence/PLATFORM_RAW/H07_HOST_DISK_MAPPING.stderr.raw)|


每条完整采集记录包含准确argv、Windows身份、Linux boot_id=null、起止UTC、退出码、原始字节、长度及SHA-256。PowerShell只读CIM和原生WSL元数据接口均有原输出；宿主API/注册查询以调用身份、目标、观察时间和返回结构另行保存。引导查询只有工具观察与前置UTC，缺独立原始流及结束UTC，因此单独降级保存，不补造时间。[READ_ONLY_PLATFORM_RESULTS.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-TCB-Qualification/evidence/READ_ONLY_PLATFORM_RESULTS.json) [BOOTSTRAP_PLATFORM_OBSERVATION.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-TCB-Qualification/evidence/BOOTSTRAP_PLATFORM_OBSERVATION.json)

|新增事实|原始依据|资格边界|
|---|---|---|
|Ubuntu-24.04注册为WSL2；当前Stopped|H03/H04、HKCU Lxss KEY_READ|Linux当前boot/挂载/systemd未观测|
|VHDX实际路径D:\WSL\Ubuntu-24.04\ext4.vhdx，文件长度82377179136|注册BasePath/VhdFileName＋只读stat|名称ext4.vhdx与长度均未证明guest FS类型或未来物理容量|
|VHD文件sparse属性false；宿主NTFS支持sparse接口|宿主文件属性与卷API|未实例化VHD内部稀疏/动态增长/COW与可回收条件|
|host_control与VHD共用D:；disk0 partition2|宿主目标路径＋H07 CIM关联|当前没有取得独立物理故障域|
|D: NTFS分配单位4096；支持配额接口|GetVolumeInformationW/GetDiskFreeSpaceW|guest分配单位/配额及保留floor仍null|
|配额查询exit1，错误5拒绝访问|H_QUOTA_D原始输出|配额启用/项目排他/保留状态未知；未提升权限|


WSL --version报告2.7.14.0及已安装内核6.18.33.2-2；它们属于软件接口版本，当前Linux运行时身份仍缺席。可用clusters为一次容量快照，既有消费者仍可能使用它，保护floor尚未取得。[HOST_WSL_REGISTRATION.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-TCB-Qualification/evidence/HOST_WSL_REGISTRATION.json) [HOST_TARGET_PATHS.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-TCB-Qualification/evidence/HOST_TARGET_PATHS.json) [HOST_FILESYSTEM_METADATA.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-TCB-Qualification/evidence/HOST_FILESYSTEM_METADATA.json)

采集器在所有证据写入后，最终控制台打印遇到GBK编码错误；原始输出未受影响。已从原始字节校正展示解码，重执行平台命令0。[PLATFORM_COLLECTION_NOTES.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-TCB-Qualification/evidence/PLATFORM_COLLECTION_NOTES.json)

RESOURCE_GATE_PASS=NOT_OBTAINED；F1/F4=UNRUN_RESOURCE_GATE；MR_CROSS_INSTANCE_ADMISSION=PROPOSED_NOT_EFFECTIVE；PASS_BOUNDED=[]；FORMAL_ONLY_RESOURCE_GATE=NOT_OBTAINED；FORMAL_ONLY_STATUS=UNRUN_PERMISSION；PASS_FORMAL_ONLY=[]；STRICT_SEPARATION_INSTANCES=0；IMPLEMENTATION_GATE=CLOSED。
