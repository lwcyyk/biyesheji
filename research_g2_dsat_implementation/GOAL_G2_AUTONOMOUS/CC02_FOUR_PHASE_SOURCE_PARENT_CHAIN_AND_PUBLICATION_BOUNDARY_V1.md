# CC02 四阶段实际父链与保护发布边界

本轮用当前普通令牌对三条固定父链进行原生只读观察，区分了可固定的保护工具路径、不可沿用的研究目录写边界和 PowerShell 7 包祖先的真实访问拒绝。原 R2 两稿修订申请仍待定。四阶段的启动数为零。 [R2 冻结源码申请](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_R2_SOURCE_REVISION_REQUEST_V1.md) · [持有者隔离要求](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_RECEIPT_PROCESS_THREAD_AND_TOKEN_BOUNDARY_V1.md)

## 实际 C/D 父链

在锁定解释器中，用 `OPEN_EXISTING`、`0x20080` 只读元数据掩码、共享读写及 `OPEN_REPARSE_POINT | BACKUP_SEMANTICS` 打开固定目录。原柄上核属性、完整 File ID、绝对规范名和 OWNER/GROUP/DACL。以本次实际非提升令牌的模拟读副本调用一次 `AccessCheck(MAXIMUM_ALLOWED)`，只分类七个新增、删除或改权权限位。首轮 14 个不同路径、15 个打开请求，13 个成功及 13 个真实关闭，取得 39 项名称／身份／类型观测和 13 份描述符。未读目录中其他文件、未变更 ACL。实际同时持有 13 个诊断目录柄，结束全部释放。 [CreateFileW 原文件访问与共享合同](https://learn.microsoft.com/en-us/windows/desktop/api/fileapi/nf-fileapi-createfilew)

| 固定路径组 | 观察结果 | 对实际引导的影响 |
|---|---|---|
| PowerShell 7，从 C 根到安装包下 `dependencies\native\powershell` | 六级成功，规范名、目录及非重解析通过。从 `Program Files` 到可读包子目录均未发现所查的普通改动权限。`WindowsApps` 本身用 `0x20080`、`0x80`、后续仅一次 `0` 打开，均返回 Win32 5 | 已核映像叶或已核下层目录无法填入 `WindowsApps` 本身的实际对象身份及授权缺项。普通前置不能独自提供该逐级保护证书 |
| D 根、毕业设计、研究记录、目标账本目录 | 四级都能打开且为正常目录。前三个从毕业设计开始的非卷根实际均允许新增文件、子目录、`DELETE`、`WRITE_ATTRIBUTES` 和 `WRITE_DAC`。在 D 卷根的模型中也允许若干请求位，实际卷根操作另受对象语义限制 | 维持研究原稿和审批历史作为可核来源。此父链的普通旁支仍有改动能力，需要走受信发布或独立已证的装载保全路径 |
| C 根、ProgramData、合成根及 tool | 四级当前对象均能打开且无重解析。C 根和 ProgramData 描述符原生摘要与固定表一致。固定合成根及 tool 的七项普通改动权限全未授出 | 已有保护区可作为源码发布候选。`ProgramData` 有新增文件、子目录及写属性权限，未授出父删、删除和改 DACL。继续验证真实父链，固定合成根这一个已存在的受保护子项不能由单纯新增同名权限接管 |

保护路径四个原生完整标识按序为 `b15eeaec8deaec5e05000000000005000000000000000000`、`b15eeaec8deaec5eda010000000001000000000000000000`、`b15eeaec8deaec5e69361a000000fc000000000000000000`、`b15eeaec8deaec5eb5792100000088000000000000000000`。PowerShell 7 路线中，`Program Files` 是 `b15eeaec8deaec5e26000000000001000000000000000000`，包根是 `b15eeaec8deaec5e1244050000004f000000000000000000`，包内目录描述符为 324 字节，`Program Files` 为 424。`WindowsApps` 本次没有取得 File ID、DACL、修改者或重解析标志，各项为 UNKNOWN。零访问尝试只运行一次，退出后无持有对象。 [固定合成四路径的过去源码核验](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_PROBE_V5_PROTECTED_PUBLICATION_SCOPE_V1.md:14)

本次为日期点和实际查询内容的证据。父链打开仅有元数据请求与声明的共享位，不能据此宣称任意重解析、覆盖性替换、已存写引用与所有后续对象变更均被排除。对于 ProgramData 的写属性，保持实际边界判断。重解析控制操作有独立权限及非空目录规则，不把写属性一位当作已发生的路径改向。原 Windows 代码配置、目录和文件均未修改。 [Windows 重解析控制条件](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-fsa/4aeefef8-92c3-4abc-af7a-a610caf8a165)

## 放到运行门前的账和职责

在确认运行源码实际发布为 C 盘既有受保护 tool 的前提下，受信发布的脚本路径与 PowerShell 7 映像路径共 10 个不同的目录节点。D 盘在发布时只承担读取和核验源文件，不作为提升运行的装载地址。四个 ProgramData 路线节点已在 Runner 原八目录列表计入，但 Runner 是在被启动后才打开这些对象。要用它们同时证明启动前连续性，需要在前面由已核权源拥有，并证明相同对象从校验跨到真启动。若后续 Runner 另开同一目录，按两笔计。 [Runner 原目录获得位置](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_RUNNER_V9.ps1:1343)

以此前条件正常调用 **857／896** 为基数，39 次须覆盖实际额外入口。即使能复用原四个 C 盘锚，另一条路线仍有六个额外祖先。每个只算打开、属性、完整 ID、规范名、描述符、最后关闭就需六次，即 **36 次**，只剩三次用于权源、对等检查和交接。这已假定未知父链可打开，并将持有到已确认加载后的例行关闭成功留在正常段。若四个原节点在启动前再独立查一遍，单这些节点及六个新增祖先即需 60 次，比 39 多 21。额外实际 `AccessCheck`、持有者保护和失败关闭会继续占额。使用聚合信息仅在已核安全卷映射且保留等价证据时可再省，避免为了次数让进程启动后回溯批准。 [三源合并条件](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_R2_DESCRIPTOR_READ_QUALIFICATION_V1.md:44)

对上述 10 个节点中实际能读的九个，用已有 metadata-only 掩码、512 字节 `FileAllInformation` 再做同柄对照，分别取 `FileAttributeTagInfo`、`FileStandardInfo` 和完整 File ID。九个合并结果的属性、标准信息和 C 卷相对名全部相等。按 C 根、Program Files、包根、dependencies、native、powershell 目录、ProgramData、合成根、tool，实际返回为 `102, 128, 306, 332, 346, 368, 124, 182, 192`。初次诊断把 ctypes 单字符字节直接转成布尔值，误报删除挂起。已按无符号字段解码，并用独立分项回读纠正。九个目录的 `DeletePending, Directory` 均为 `0, 1`。这与 `WindowsApps` 缺级无关，后者仍未取得有效柄。 [FILE_STANDARD_INFORMATION 字段定义](https://learn.microsoft.com/en-us/windows-hardware/drivers/ddi/wdm/ns-wdm-_file_standard_information)

若六个新增节点之后均能按已证明的固定本地卷和受信根使用聚合查询，且四个原锚在启动前连续复用，公开同柄替代可将祖先项从 36 降到 **30 次**，余 **9 次**。用前一轮 22,017 字节余量，暂按五个已读祖先各 `512+24+512` 及 `WindowsApps` 以 `512+24+4096` 请求，即另预留 **9,872 字节**，余 **12,145**。`WindowsApps` 描述符的上界、受信调用身份、映射及正式 `AccessCheck` 均未验证。若仍保留单独的规范名查询，继续使用前述 36 次。即便聚合方案成立，9 次余量仍须另结授权、句柄交接与回执隔离费用，不能据此冻结运行。

因此当前可冻结的是最小发布拓扑与入口应补责任，运行命令尚待。同一 Windows 管理方可在新源码哈希实际生成后，以原已验的 `CREATE_NEW`＋保护 DACL＋同柄写入、同步、回读流程独立审签。候选根为 `C:\ProgramData\G2-CC02-SlotQualification-V1\tool`。后继稿名称、实际字节数、SHA、受权程序源码和最终叶真实 File ID 作为新回证，老 Probe V5 发布档不代发新稿。同次准入仍需已受信的管理上下文给出 `WindowsApps` 缺级的实际约束及全程拥有者，或提供能等价验证真正装载来源的系统权威证据。仅读取安装包开关、复制文件到保护路径或获取提升令牌，不能单独成为该证书。 [已通过的单件管理员发布模式](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_PROBE_V5_PROTECTED_PUBLICATION_SCOPE_V1.md) · [原包完整性与直启缺口](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_FAILURE_JOURNAL_AND_BOOT_SOURCE_V1.md)

## 三独立源码副本须与四阶段分账

对同时发布独立的 Probe、Runner、Supervisor 三个保护副本的候选，成功四阶段至少会生成七个独立物件。暂存和发布名应对应同一物理 `SYN_A.raw`，另有一件 claim 及五件 verifier 记录。独立受保护回执再占一件，总计八。把上述三个副本也置入同一 R6 文件个数账，最少为 **11 个不同物理文件**，已经超过 10；如果按有写入的不同名字计费，暂存和发布再多一个名。B 的合成 `SYN_B.claim` 验证缺席且不创建，不计入。该下界只针对三份独立副本的明确布置，不否决所有成熟源码组合形式。沿用已有分开审签的发布阶段可避免在真实四阶段窗口再新建这三份保护副本，真实运行时的全量源验与只读原柄成本仍各自计入，不能从历史发票扣除。 [固定文件名及现有 after 归属](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_RUNNER_V9.ps1:86) · [R6/R7 上限](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_WINDOWS_HOST_QUALIFICATION_DECISION_BUNDLE_V2.md:44)

本轮实际查清了启动权限缺级和三副本同次写入的文件数冲突。研究者尚未决定 R2 两稿，实际受信入口、回执持有者和抽象保护拓扑仍须分别达标。无源码、ACL、文件发布、服务、凭据或四阶段动作。
