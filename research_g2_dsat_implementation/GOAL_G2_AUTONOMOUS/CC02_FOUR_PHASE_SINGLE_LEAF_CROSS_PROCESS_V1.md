# CC02 单叶窄追加的跨进程实证

## 公开对照与判定

输入族为已经预留独立回执前缀的自有 C 盘文件，正文进程仍活着并仅持由创建柄复制的窄引用。具体取 192 字节预留和 23 字节不完整正文，外层在正文进程活着且持柄时保存完整的预留区回执。度量为对等进程可达的写域、实际同步回读和具名物件数。强常规基线采用两件保护文件，互不覆盖，需两个名字。本对照采用 Windows 已有的跨进程窄引用与单叶预留。预测取得精确原 File ID、实授 `0x00100084` 的正文进程在定址零写时实际只追加，无法截断。外层可在对方未结束时按原柄同物核回回执，已附正文也保持。该方法不声称优于同样采用预留区和文件尾权限的通用实现。失败则保留真实首次结果。 [既有同进程对照及预算](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_SINGLE_LEAF_AUTHORITY_V1.md)

此次只启动一个固定普通公开诊断进程，以创建返回的实际原进程引用作唯一 `DuplicateHandle` 目标。私有标准输入承载定长 48 字节测试帧，具名试验文件只存在于 C 盘普通临时目录。正文进程从窄引用验证实授访问和卷／文件标识，无路径重开。外层保留真正退出、创建 FILETIME 与双 EOF。此处的私有标准流只承担公开对照，正式和同账户其它进程的认证保持原合同独立核验。无提升、无正式 Job 或阶段启动、无凭据、无受保护路径改动。

## 保留的三次公开诊断记录

| 记录 | 已见事实 |
|---|---|
| V1 | 在 READY 前没有收到诊断回包。原子进程最终确认退出，自有临时文件清理。交付动作位于 READY 后，因此仅是公开加载前缀失败。静态编译复现 `CS8026`，诊断用了 C# 7 的内联 out 声明而旧宿主使用 C# 5 编译语法。旧 stderr 未保留，故不认定它是第一次退出的唯一原因。 |
| V2 | 声明提前的 C# 5 兼容稿通过静态编译。真实跨进程交付一次，端点实授掩码及 File ID 都一致。仅由 `Peek` 取得 stderr 还有内容，完整 stderr 及 EOF 未保全，整份诊断保持 `pass=false`。 |
| V3 | 在同一前置下，改用有界原始 stderr 读取，收到 382 字节的 CLIXML `progress` 记录和实际 EOF。stdout 也得到 EOF，原进程真实退出为 0。新样本整体 `pass=true`。 |

V3 中父侧创建原柄识别出 PID 20156 与 FILETIME `134399680399554800`，真实退出时间为 `134399680409726621`，两次内核查询返回同一个创建时间。一次跨进程复制及 48 字节帧后，子端核得 `0x00100084` 与完全相同的 24 字节卷和 File ID。子端明确用偏移零写入 23 字节，真实只在保留 192 字节之后出现。窄端的同步返回 Win32 0，截断返回 Win32 5。外层写完并同步后，对原柄发 216 字节读取，请求实回 215，192 字节回执及 23 字节追加正文逐字节一致。外层写前，原柄零等待实际返回 258，证实子端在这一窗口仍活着。 [V1 原失败](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_SINGLE_LEAF_CROSS_PROCESS_ACTUAL_V1.json) · [V2 原记录](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_SINGLE_LEAF_CROSS_PROCESS_ACTUAL_V2.json) · [V3 完整回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_SINGLE_LEAF_CROSS_PROCESS_ACTUAL_V3.json)

V3 中 382 字节来自诊断 `-EncodedCommand` 的 PowerShell 进度记录。另取 Probe V9 的三项原序列化函数，在真实 `-NoLogo -NoProfile -NonInteractive -File` 私有公开夹具分别核常规序列化、静默 progress、静默 progress 后显式 `Write-Error`。两个无错误分支的原 stdout 均为相同 107 字节，原 stderr 均为零字节且双 EOF，退出 0。错误分支保留 549 字节 stderr 和错误标记，真实退出 1。当前没有证据需要改生产脚本的进度偏好；受保护 Probe 及 Runner 的原 stderr 判据继续适用。 [File 模式原回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_PS51_FILE_PROGRESS_ACTUAL_V1.json)

## 宿主接入边界

1. 独立受信持有人在真实发起前一次 `CREATE_NEW`，核空保护对象、物理身份与访问，预留 `[0,16384)` 后同步。只有保管者至末态保有足额写与定位读权限。外来广写打开需保持拒绝。实际 Supervisor 接收自己的回执区写能力时，须有具名角色、真实来源及同物证据。此处不可从普通公开样本直接推认受保护目录的权源。
2. Supervisor 在现有认证控制通道上对创建原柄执行一次窄复制。ACK 仍用固定 48 字节，前 16 字节保留魔数、回复类型、序号、许可，余下前 8 字节承载该子进程中的引用，后 24 字节承载原 File ID。Runner 在复制引用的精确权限和卷／ID 校验通过前，任何凭据读取或后续槽效应均不可达。原 `BindJournal` 回告可报告已核同物接纳，收端无需为了独立性重复按名打开同一对象。
3. 复制、发送、接纳、确认、退出是五个不同事实。复制发出之后任一确认未知，保持同一个出生身份及引用归属记录，不重发、不按 PID 重开，也不得提前给另一 Writer 复用；保管者的前缀回执按原柄独立成形。真实接纳后，正文只向 EOF 写。任何短写、未返或同步不明保留原前缀，不重放。Supervisor 仅在真实结束及双 EOF 后用原柄读取 `16384+原相对偏移` 的已知范围并验摘要。

在已证明同一个外层主柄既替代原专用回执创建、又能供 Supervisor 验范围的前提下，候选工作差量为 `+2`（预留与同步）、`+1`（主柄 ID）、`+1`（一次复制）、`+1`（Runner 实授权），去掉 Runner 的 `RequireMissing(after)` 及再次 `CREATE_NEW` 两次，再去掉独立按名打开与四项重复观察。沿旧 882 次得局部 **880 次**；这仍未计实交付外层主柄、不同角色权限证明或失败费用，也未写入运行守卫。尾部同步口径仍须遵守 `FlushFileBuffers` 的正式来源，当前 C 盘成功仅属局部实测。按原布局，既有具名 `after.json` 可承接两类回执。外层主柄事实、准备装载名字总账、提升无 Job 的三进程宿主和整体预算仍缺。

本轮公开诊断共六次直接普通进程启动，前三次对应独立回证，另三次是 File 模式隔离对照。通过版工具实际执行的文本及末尾 LF 共 11,997 字节，SHA-256 `e0d31a998f3b8ac0bb965af1a128227cb9f044ab8dc683664eeb6ecb5ccc5694`，原回证路径存在时会拒绝重复调用。四阶段真实启动、凭据读取和受保护写入均为零。正式候选源码与来源历史保留。 [通过版执行文本](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_SINGLE_LEAF_CROSS_PROCESS_V3_EXECUTED.ps1.txt)
