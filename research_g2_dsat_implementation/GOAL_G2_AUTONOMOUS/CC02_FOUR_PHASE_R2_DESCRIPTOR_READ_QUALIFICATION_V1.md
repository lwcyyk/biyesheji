# CC02 四阶段定长描述符读取资格与 R2 差额

本次用 Runner V9 已冻结的原 `GetKernelObjectSecurity` 绑定，在同一个普通只读目录句柄上对照 4,096 字节和 512 字节请求。八个返回原文都逐字节摘要匹配，物理 File ID 和原生摘要也与冻结表吻合。无需删减原文件权限检查，也可为全量读引导映像留出条件预算。只读对照与原四阶段的实际准入分开登记。 [冻结原 API、同柄 Facts 和计费](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_RUNNER_V9.ps1:245) · [上一轮四阶段账](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_BOOTSTRAP_AND_WRITE_BUDGET_REVIEW_V1.md)

## 现机原生请求

从已核 SHA 的 Runner V9 原 AST 提取其不变的内嵌互操作声明。用已有 `Open` 打开固定八个目录，访问 `0x20080`，共享 `3`，`OPEN_EXISTING`，拒绝重解析。已有 `Facts` 核路径、对象类型、File ID 和 4,096 字节请求所得的原描述符。再在同一柄发一个 512 字节请求，只比较真正返回区间，没有把补零或托管重序列化算入冻结摘要。八柄全按原 `Close` 明示回收。共 48 次正常调用、45,312 字节请求，8 次关闭。未运行脚本的 Admission 或 Run 入口。普通的 `Get-Acl` 重序列化有七个摘要不同，原生逐一匹配已排除把它们误认成七处目录漂移。 [冻结 DACL、File ID 表](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_RUNNER_V9.ps1:97) · [旧只读 AST 方法](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_WINCRED_FOLDER_INITIALIZER_READONLY_REGRESSION_V1.ps1)

| 冻结目录 | 原生两次实际返回字节 | 原 File ID、原生 SHA、512 请求摘要 |
|---|---:|---|
| 卷根 | 256 | 全部匹配 |
| ProgramData | 164 | 全部匹配 |
| 合成根 | 176 | 全部匹配 |
| tool | 268 | 全部匹配 |
| staging | 232 | 全部匹配 |
| published | 268 | 全部匹配 |
| authority | 268 | 全部匹配 |
| verifier | 268 | 全部匹配 |

在同一 `verifier` 只读柄上，容量 0 和 267 分别返回 FALSE、Win32 122、所需 268。容量 268 和 512 均一次成功，返回 268 字节和冻结 SHA `c84a705b33a658fb95e8db5aa7105c9725fbc4dcb3ac71e52c578a8d7235da23`。旧 WinCred V6 的候选暂存、发布后、claim 描述符分别为 184、220、220 字节。它们尚须实际 leaf 生成与同柄复验。冻结管理记录的显式 SDDL 在内存中为 176 字节，内含 124 字节 DACL 和四个 ACE。维持管理记录原来的 4,096 请求，避免把内存模板当作真实受保护记录的回证。九个固定案槽路径通过普通名字探查均未见对象。以后正式入口仍按原 Win32 缺席条件判定。 [既有候选三项](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/GOAL_STATE.json:19251) · [原管理记录资格检查](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_QUALIFICATION_PROBE_V5.ps1:479)

## 只收紧已锁对象的黑盒请求

保留 `GetKernelObjectSecurity` 原掩码 `7`、原对象句柄和原摘要。较小请求适用于八个已锁目录与三种候选叶描述符相关的 56 个调用点。每次请求仍需完整成功和实际长度、摘要、所有者、DACL 及现有有效访问判据。过长、摘要错或访问异常保留已知前缀并停止，禁止以宽缓冲补发或豁免 DACL。新派生稿按实际字节重新冻结。旧 V5 和 V9 的内部硬编码仍是 4,096，它们自身的计费保持旧值。 [Probe 文件与目录读取](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_QUALIFICATION_PROBE_V5.ps1:394) · [Runner 发布前后及同步](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_RUNNER_V9.ps1:497)

| 原位调用家族 | 次数上界 | 一个请求最多节省 | 可核节省 |
|---|---:|---:|---:|
| Probe 四阶段八个固定目录 | 32 | 3,584 | 114,688 |
| Runner 八个固定目录及三次同柄同步 | 11 | 3,584 | 39,424 |
| Probe 的 Writer、Recovery、ObserverAfter 候选叶 | 4 + 3 + 4 | 3,584 | 39,424 |
| Runner 单叶转换前后 | 2 | 3,584 | 7,168 |
| **总账，管理记录的 11 个调用保持原价** | **56** | | **200,704** |

用旧含引导三份全量正文的正常上界 `3,839,159`，逐项把对应上界换为 512，得到 **3,638,455／3,670,016** 字节，余 **31,561**。这仍含 301,360 字节的实际 PowerShell 7 映像和原 Runner、Supervisor 全文。两份新源及新增入口、实际批准输入、原位日志锚和容器链增量，仍须从 31,561 以内支付。若只用八目录和同柄同步而保留候选叶宽请求，节省 154,112，**仍欠 15,031 字节**，因此叶描述符的真实匹配也要作为前置。只缩工作区不改实际 `nLength` 和 `Charge/Use-Budget` 的请求量，不成立。失败路径系此全阶段-每调用的上界子集，超出界限拒绝后的额外读为零。实际接线尚未执行，整套上限不得标作已闭合。

## 分离对照与入口差额

指定输入为经盘点固定身份、原生描述符完全匹配且至多 512 字节的本机对象。度量为一份完整成功描述符须发的具名 API 次数及请求字节。最强通用的未知长度两步查询，在实际 verifier 样例发 `0,268` 两次，请求合计 268；现有固定宽请求一次 4,096；同一原生接口用 512 一次得到同字节。当一项须同时满足「最多一次调用」和「最多 512 字节」，第一个基线多付一调用，第二个多付 3,584 字节。对提前掌握可靠尺寸的通用单次 `GetKernelObjectSecurity`，请求 268 已实测达到同样调用数并少付 244 字节。没有对允许该预置知识的最强常规方法声称优势。本次只验证成熟原生行为并做容量评估，未编写待审机制。

调用次数与读取额度须独立证明。若用已认证的第一阶段句柄报到携带 `after.json` 的卷与 File ID，可以省掉独立 journal 报到的四个来回：原有的报到及 ACK 保持，先完成原对象确认再许可 ResumeThread。净新增仍至少为 Runner 文件 ID 一次、Supervisor 打开和 ID 各一次，共三次，原对象路径、受保护目录、失败关闭及实际协议单列。按此前条件核心 877、同柄普通令牌节省 4、原三输入全量逐项开闭和启动／创建 24 合并，`877−4+24+3=900`，至少超正常调用 896 四次，审批和真实路径另计。这是指定入口组合的算例。保护回执持有者和最终工作／收尾的条件证明仍在同一运行票前。 [原句柄许可以及 Resume](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_RUNNER_V9.ps1:1048) · [先前七项日志锚账](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_FAILURE_JOURNAL_AND_BOOT_SOURCE_V1.md)

四阶段仍是未执行。未修改保护副本、工程源码或权限，未读取凭据。下一项审定在新派生源中使用现有定长查询的工程范围，和真正闭合原调用数的受信引导。运行票须通过原 R1–R8 联合验收，及真实角色身份、原柄退出、两路 EOF、同物发布和三态消费证据。

## 三个实际引导对象的单次信息查询

追加只读对照使用已锁 Python 本机 ABI，未导入项目。对于 PowerShell 7、Runner V9 和 Supervisor V3，分别以 `OPEN_EXISTING`、读访问、只共享读、打开重解析点标志取得原文件柄。以 1,024 字节发一遍 `NtQueryInformationFile(FileAllInformation)`，再分别取当前 Win32 属性、标准信息、完整 File ID、规范路径作为对照。逐件确认真实关闭。三件诊断合计 21 次、6,312 字节元数据请求，正文读为零。64 位 ABI 对照采用 `FileBasicInformation`、`FileStandardInformation` 和 `FileNameInformation` 的有界窗口，严格以 `IO_STATUS_BLOCK.Information` 与可解码名称长度为上限。 [Microsoft FileAllInformation](https://learn.microsoft.com/en-us/windows-hardware/drivers/ddi/ntifs/ns-ntifs-_file_all_information)

| 固定引导对象 | 单次实际返回／本机卷相对名称字节 | 文件长度 | Win32 File ID 原 24 字节 |
|---|---:|---:|---|
| PowerShell 7 | 386／286 | 301,360 | `b15eeaec8deaec5e1fb11000000007000000000000000000` |
| Runner V9 | 280／180 | 87,273 | `310941663a4166eace571b00000002000000000000000000` |
| Supervisor V3 | 288／188 | 21,847 | `310941663a4166ea95551b00000002000000000000000000` |

三件的目录标志、重解析属性、删除挂起均为假，链接数均为一。单次原生结果的属性和标准信息与分项回读完整相同。原生文件名是卷相对名，与 Win32 已观测规范路径的相对部分分别全长匹配。对固定本地卷实际映射、原根和文件名空间已受信绑定的输入族，单次原生查询加原 `FileIdInfo` 可替代现有的属性、标准信息、最终路径、File ID 四项查询。文件的真实 SHA、读取、前置到真正加载的保护、入口授权与返回柄保存义务继续各自计费。卷映射或父链不明时保留最终路径查验，并计该调用。失败不可从截短的 `FileAllInformation` 读取前缀推定身份。最强已有通用路径同样可以直接调用这一对成熟系统接口，本轮仅验证三件上可合并的观测。 [原 R2 分项路径证据](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_BOOTSTRAP_AND_WRITE_BUDGET_REVIEW_V1.md)

若三件均采用两项查询，对上面的 900 次条件引导组合再省六次，得到 **894／896**，只留 **2 次**给实际批准、父链与入口附加动作。按原条件读量为每件计两项调用的 `1,024+24` 字节请求后为 **3,641,599／3,670,016 字节**，余 **28,417**，仍含 PowerShell 映像全文。本次确证的是同柄元数据相等与本机条件资源替代，关联启动命令、授权及回执持有者还须一并封账。
