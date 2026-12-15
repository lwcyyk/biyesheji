# CC02 文件元数据与固定长度的有界合并核验

## 可证伪的分离声明

第一输入族是固定本机 NTFS 卷上的普通非重解析文件，实际已有 File ID 观察。取受保护 Probe V9 的同一现存只读引用作物理对照。现存实现为名、属性各发一次。Windows 的 FileAllInformation 返回属性和真实卷相对名，原 FileIdInfo 保持，配对固定的实际卷号。最强常规聚合方法在该输入上少一次请求，同时完整取到日期无关的属性、长度和卷相对路径。截断返回、错卷、错路径、非普通文件或受保护 DACL 不符均需拒绝。本轮继续保留写入副本接纳时的长度复验，发布和写入仍另计。

第二输入族是原柄只共享读的已知内容，实际 V35 固定的 301,360 字节 PowerShell 映像与同长度少一字节或含一字节额外尾的文件为具体对照。分项常规方法先查长度再散列。已知容量与原物件的最强常规读取可在最后一笔已发请求加一字节，同时区分短、精确、长。预测节约一次长度查询，仍保留完整 SHA、同一原柄和 64 KiB 具名缓冲。这一尺寸的最后一笔请求为 39,217，不需扩大缓冲。若加尾或短读可接纳，或只取期望前缀而不查末态，撤回本减项。

两组合计只减正向两次，901→899，且所有实际外围仍需同步入账。受保护实际文件只通过已授权只读入口检查。公开可写对照限自有临时原件。 [既有 FileAllInformation 实测](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_R2_DESCRIPTOR_READ_QUALIFICATION_V1.md:46>) · [V35 读取入口](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_SUPERVISOR_ENTRY_V35.cs:75>)

## 实施与回证

V36 的权源路径核验使用实际 FileIdInfo 中的已冻结本机卷号和一次 FileAllInformation，严格核卷相对完整文件名、普通文件和重解析／删除待定状态。仍用原函数检查真实保护描述符。旧通用分支仍使用它原来的 Win32 分项。新路线在同一个实际受保护 Probe V9 只读原柄上和 Win32 规范路径回读结果吻合。无正文读取。聚合请求实计 **1 次、400 字节**。错路径实计 1 次后拒绝，错卷在 0 次处拒绝。结果覆盖实际固定卷上的元数据构件，after.json 的正式正向权源仍待证。 [接收器 V22](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_SUPERVISOR_V22.ps1>) · [真实对象回证](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_COMBINED_FILE_QUERIES_ACTUAL_V1.json>)

PowerShell 映像固定长度和完整 SHA 均沿用原守卫。在同一个只共享读的普通文件句柄上以 Windows 本机位置读执行，新代码最后一笔多请求一字节以检查 EOF。实际冻结的 301,360 字节映像确认符合，开启加读数据为 **6 次**，合计 **301,361 字节**。一字节多、一字节少及长度正确内容错的公开反例分别得到预期拒绝，失败关闭另计。具名散列缓冲上限仍为 65,536 字节。该计算适用于本机稳定普通文件；待复核正式外部入口的固定程序集与运行时资产锁。 [入口 V36](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_SUPERVISOR_ENTRY_V36.cs>) · [全部对照](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_COMBINED_FILE_QUERIES_ACTUAL_V1.json>)

| 已证的同口径差额 | 调用次数变化 | 请求字节变化 |
|---|---:|---:|
| 规范名及属性组合 | −1 | −632 |
| 正向长度查询改最后一笔多请求 | −1 | +1 |
| 总计 | **−2** | **−631** |

正常条件账由 901 降到 **899／896**。副本接纳前的实际预留长度校验保持。仍需证明另外三次及全部实际外围、峰值和收尾；不得由两个局部对照外推为联合通过。可执行联编候选为 94,208 字节，SHA-256 fac54ef117df0db54086e7786af51825d7bbf8b71a1f65d8056df3ce7b8a7a08，MVID b9ea78f8-fabb-4a76-ae08-47840f024501。未发布到保护区。正式四阶段、凭据读取、保护写入均为零。 [候选构建](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_COMBINED_FILE_QUERIES_CANDIDATE_V1.dll>)
