# 原生只读核验最终裁决

## Material Passport

DCL-R6-TCBQ-READ-1；READ1/review-1；2026-11-16，Asia/Shanghai。READ_ONLY_HOST＋READ_ONLY_GUEST_OBSERVED。目标Ubuntu-24.04启动一次、单Linux查询会话；boot_id=a12376c0-ed20-4bb0-ab51-54dfb244c59c。DCL业务、故障注入与F1/F4执行0。

**主路线B：TCB_REQUIRES_ADDITIONAL_PROVIDER。物理和持久见证provider均为PROVIDER_NOT_QUALIFIED，B1阻断保持。** **独立路线D：FORMAL_ONLY_CONTRACT_READY_FOR_APPROVAL，仅限合同/资格方案审议，执行门未通过。** [FINAL_MACHINE_DECISION.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-TCBQ-READ-1/evidence/FINAL_MACHINE_DECISION.json)

本轮成功完成一次Ubuntu-24.04启动、同boot内21条只读命令及host/离线取证。当前ext4根/dev/sdd、RootIPC/BC/out共device2096；root保留54975578112字节，现存账本有块分配；动态VHDX虚拟1TiB，启动前宿主已分配82377179136字节。root reserve共享、close inode/metadata/排他和宿主增长floor仍无充分保证。

STOP单位当前not-found，默认零ExecMain不构成Receiver退出0。当前没有启动Receiver或新DCL业务；父waitpid、单位状态、pidfd、组空及durability保持独立事实。B_reserve/B_B1-close与独立留存provider继续null。

|序号|验收问题|状态|答复|
|---|---|---|---|
|1|正确发行版启动|PROVED|已在身份及启动副作用预检后启动Ubuntu-24.04一次；单会话boot_id=a12376c0-ed20-4bb0-ab51-54dfb244c59c。|
|2|根FS类型|PROVED|当前根挂载为/dev/sdd上的ext4；动态设备名只绑定本次boot。|
|3|关键路径FS|PROVED|RootIPC private、BC.Store boot、batch14/out与ra01均为device2096的根ext4；host_control为device71的9p/DrvFS。|
|4|可用block/inode|PROVED|statvfs f_bfree=237899493、f_bavail=224473625，block4096；f_ffree/f_favail=66617324。df/SB时点另列。|
|5|用户/组/项目quota|PARTIAL|当前挂载未见usrquota/grpquota/prjquota，superblock未见quota/project feature；quota工具缺席，逐用户kernel报告未取得。|
|6|FS保留块|PROVED|ext4保留13421772个4096-byte块，uid0/gid0；共享Root可用，未取得B1专用inode/metadata/宿主底线。|
|7|预建关闭对象|PARTIAL|未找到冻结关闭路径可独立使用的受保护预建关闭对象；旧账、锁、CLOSED并非STOP新temp供给。|
|8|实际块分配|PROVED|已观察账本24字节分配4096、intent260分配4096、journal1364367分配1372160；空锁块0仍有inode。|
|9|VHDX类型|PROVED|现有7-Zip只读解析报告VHDX Method=dynamic、Fixed=-，虚拟1TiB。|
|10|宿主物理分配|PARTIAL|启动前FileStandardInfo显示宿主已分配82377179136字节，等于当时文件长度；未来增长/逐inode映射/保留未证明。|
|11|独立D:存储|PARTIAL|本轮相关路径中没有取得独立于D:的合格存储；ext4与host_control两种接口共宿主卷/分区。|
|12|systemd退出事实|CONDITIONAL_PROVED|PID1为systemd255.4，可提供单位/主PID/Code/Status等接口；当前单位属性快照仅证明其当前状态。|
|13|Receiver精确状态|UNRESOLVED|本次未启动Receiver，STOP unit not-found；零ExecMain默认值无法证明Receiver精确退出状态。|
|14|退出后持久责任|UNRESOLVED|可由正确存活的systemd/协调者观察，持久保存责任provider仍null，WITNESS_OBSERVATION_ONLY。|
|15|丢失waitpid的UNKNOWN|PROVED|父原始waitpid丢失时raw status、精确code及预期23/native就绪继续UNKNOWN；pidfd/组空不补造。|
|16|物理provider资格|BLOCKED|物理provider=PROVIDER_NOT_QUALIFIED，合格数0；generic reserved blocks仅候选能力。|
|17|见证provider资格|BLOCKED|独立持久退出provider=PROVIDER_NOT_QUALIFIED，合格数0。|
|18|B_reserve数值|UNRESOLVED|B_reserve/B_B1-close保持null，缺独立floor/exclusion、wire/witness/index及metadata成本。|
|19|新增TCB必要性|CONDITIONAL_PROVED|路线B：TCB_REQUIRES_ADDITIONAL_PROVIDER，需新增两项保障责任；可审复用既有主体，新增daemon尚未选定。|
|20|独立形式化合同|CONDITIONAL_PROVED|FORMAL_ONLY_CONTRACT_READY_FOR_APPROVAL限合同/资格方案审议；实际资源门、适配/输入实例锁及执行许可仍缺，F1/F4运行0。|


13份必需报告、20答复、命令/raw/boot/身份/FS/object/systemd/host卷资料、精确模型recipe锁与两个待批合同已形成。所有执行授权与合同生效标志分开；原MR14、容量合同和256/257守卫保持。

11063份旧文件（用户指定10898＋上阶段165，含9867历史＋1196交付）及64冻结源/输入纳入最终逐件摘要核验；原4导航字节后缀完整保留。guest10运行时原件与42源码摘要匹配。源码、软件包、loader、系统配置、DCL服务动作、分配测试、故障注入、F1/F4、新T0/预算账均为0。[DELIVERY_CHECK.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-TCBQ-READ-1/evidence/DELIVERY_CHECK.json)

收尾宿主观察Stopped，本轮主动关闭/重启WSL0。授权的正常OS启动可能写入其运行状态，未将整个VHDX宣称为逐字节不变。后续停止重复平台/源码审计，等待实际provider保证或明确的TCB/独立形式化合同决定；不会自动部署或运行模型。

B1_BLOCKED_BY_CLOSE_RESERVE；B_reserve=null；B_B1-close=null；MR_CROSS_INSTANCE_ADMISSION=PROPOSED_NOT_EFFECTIVE；RESOURCE_GATE_PASS=NOT_OBTAINED；F1/F4=UNRUN_RESOURCE_GATE；PASS_BOUNDED=[]；FORMAL_ONLY_RESOURCE_GATE=NOT_OBTAINED；FORMAL_ONLY_STATUS=UNRUN_PERMISSION；PASS_FORMAL_ONLY=[]；STRICT_SEPARATION_INSTANCES=0；IMPLEMENTATION_GATE=CLOSED。
