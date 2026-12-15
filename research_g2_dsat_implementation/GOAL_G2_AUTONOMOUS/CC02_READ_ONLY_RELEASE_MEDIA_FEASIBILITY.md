# CC02 只读发布介质的现机与资源裁决

**当前未找到可直接承接两个阶段的已挂载只读运行包根。** 本机的只读枚举返回一个在线 NVMe 磁盘，磁盘及 C、D 分区的 `IsReadOnly` 均为 false。已列卷为 C、D 及一个无盘符的固定 NTFS 卷。活动准备包仍在可写 D 盘。这组枚举只说明当前可见的卷和磁盘，未遍历隐藏卷内容，也没有查询外部发布服务。 [现有运行包实际权限](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RUNTIME_SOURCE_ACL_CONTINUITY.md)

本轮查了本机 Storage 命令及当前账户权限。 `Mount-DiskImage`、`Get-DiskImage`、`Get-Volume` 对应本机 Storage 模块。当前账户的 `whoami /priv` 列表中无 `SeManageVolumePrivilege`。命令可发现并不等于当前令牌可执行挂载。没有创建、挂载、卸载或更改任何卷，也没有运行工程目标。

## 已有平台能力与正面限制

| 路线 | 实际能力及证据 | 当前应用条件 |
|---|---|---|
| 固定 NTFS 只读版本根 | 能保留 NTFS ACL、受限角色执行权限及已用的逐物身份语义。原准备包的现状仍授普通所有者更改权。 | 需要被认可的发布主体和祖先保护，关闭旧写端，证明版本持续到保管端和 P 各自真实消耗完成。 |
| ISO 只读挂载 | Microsoft 的 Storage 文档规定 ISO 始终只读挂载。其不需管理员的明确说明针对 Windows 8。现机的具体 Windows 版本和实际执行方式的身份资格未做挂载验证。 | 只读挂载覆盖挂载介质上的写入能力。还要独立保护底层映像文件、挂载实例、卷标识和路径，核定两个实际 AppContainer 的读取与执行。 |
| 只读 VHD/VHDX | Storage 文档要求挂载 VHD 的管理员权限，并提供只读模式。原生 `AttachVirtualDisk` 又列出 `SeManageVolumePrivilege` 前提。 | 当前普通取证账户无这个原生前提，也无已核的可用既存只读挂载。需要实际具备资格的发布者。 |

只读存储适合承载运行包，正式 NTFS custody 仍需写入、同步、物理身份和 DACL。若候选释放介质使用 ISO/Joliet/UDF，必须先证明实际文件名、读取、执行、身份和底层对象来源，且明确如何承担当前逐物 NTFS DACL 的语义。微软提供 `FILE_PERSISTENT_ACLS` 等文件系统能力标志，可用于核定某个实际挂载。标准只读承诺本身不提供旧逐物 NTFS DACL 的证书。 [Storage 挂载规则](https://learn.microsoft.com/en-us/powershell/module/storage/mount-diskimage) · [AttachVirtualDisk 权限](https://learn.microsoft.com/en-us/windows/win32/api/virtdisk/nf-virtdisk-attachvirtualdisk) · [卷能力标志](https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-getvolumeinformationw) · [AppContainer 文件边界](https://learn.microsoft.com/en-us/windows/win32/secauthz/appcontainer-isolation)

## 同案 32 MiB 算式

冻结准备清单的 184 个文件正文共 **10,234,157 字节**。旧逐物正文核验含 184 个哨兵，共 **10,234,341**，已计在旧逐案合计 **33,134,657** 中，名义余 **419,775**。以下对同一套原文件的未压缩、逐文件独占数据区的镜像模型核算，保留其余旧费用。

- 若整映像读取加在原全文盘点之外，光读取映像包含的正文就至少再付 **10,234,157 字节**，超余量 **9,814,382 字节**。此处还没有计挂载、文件系统结构或新来源证据。
- 若经正式验收证明一次整映像读取能承担原逐物内容认证，且原读 `10,234,341` 确实不再发生，可将其从同一账扣除一次。对额外带一个哨兵的单次整映像读取，可允许的映像物理长度至多 **10,654,115 字节**。以 2,048 字节整扇区计，最大整映像为 **10,653,696 字节**。
- 在每文件的数据区单独对齐 2,048 字节且完全保留原文的模型中，仅已知文件数据区为 **10,409,984 字节**。容许的其余扇区空间为 **243,712 字节**，即 119 个扇区。ECMA-119 另有系统区、卷描述符及目录数据等组织要求，这个差额由真实格式、实际制品和全部剩余读项共同消耗。它不是已造文件的大小上界。现有目录名及文件名最大组件 22 字符、相对文件路径最长 36，不能仅靠文件名长度证明映像呈现的名称与 Windows 加载一致。 [准备清单](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_EARLY_PREPARATION_RESULT.json) · [原逐案读账](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_PER_ATTEMPT_RESOURCE_LEDGER.md) · [ECMA-119 介质结构](https://ecma-international.org/wp-content/uploads/ECMA-119_6th_edition_december_2025.pdf) · [Windows 映像格式及命名](https://learn.microsoft.com/en-us/windows-hardware/manufacture/desktop/oscdimg-command-line-options?view=windows-11)

一次凭证要绑定真实映像原件、同一持续挂载实例、卷标识、目录到映像字节的映射、两个阶段各自的真正加载路径，以及外部 DLL、编译和实际读取的独立计费。盘符会因挂载变化而变动，单独记录盘符不能把 P 的加载绑定到上述证书。还需核查持有底层映像只读保护与实际挂载是否兼容，以及 S 自己的证据写入是否留在合适的 NTFS 根。 [Windows 卷名与卷 GUID](https://learn.microsoft.com/en-us/windows/win32/fileio/naming-a-volume) · [既有包外映像与编译读](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_R2_SCOPE_AND_SOURCE_ACCOUNT.md)

## 与当前工程范围的结论

两案的预 Writer 预期拒绝早于 R62 的 C 盘解释器及脚本路径准入。即使另行审定一处 ISO 来源，也须修改该候选早拒绝派生源的解释器范围，验明真实 P 及保管端的读取与启动。完整 Native 的原 C 盘路径准入及设备／UNC 路径拒绝仍有效，卷 GUID 路径不能直接进入原合同。现有 ISO 路线因此仅作为**两案部署备选**。正式恢复、后续 Native 及定向回归的各级合同继续独立。 [原拒绝点](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:182) · [原完整路径准入](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:225) · [原设备路径守卫](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:76)

下一项优先沿已冻结的角色审签确定实际受信发布者及目录保护，明确是否能提供一个符合现有 NTFS 约束的只读版本根。此路线具备真实保护回证后再确定一次核验的合法复用。若该根不可取得，ISO 仍需首个获准的真实受限读／执行与挂载身份资格，之后才能进入实施计费。本轮只做卷元数据读取、公开合同核读与算式复核，没有挂载、准备新介质、改 ACL 或读取正式原件。 [现有角色审签](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FORMAL_ROLE_BINDING_REQUEST_V1.md)
