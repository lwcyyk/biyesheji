# CC02 外层原句柄、三进程边界及入口调用复用

## 活体和原引用的必要条件

现有实现的真实进程并存窗口包含 Supervisor、Runner、一个活动 Probe。若外层首次创建 Supervisor 的原柄还由另一个新建或专门常驻的外层持有，窗口至少为四个角色进程。挂起外层、停止轮询或关闭 stdout 均不改变活体数。若让外层退出而无人继承确切对象，则其句柄表关闭，后续只有 PID、路径或重新打开的引用，无法形成所需的创建原柄链。由合格既有 Windows 基础设施承接的分支须有实际身份、对象和开销证据。当前唯一实际入口回证仍停于 Job 检查，无法证明该既有承接分支。 [进程与字节要求](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_PREPARE_AND_LAUNCH_READINESS_V1.md:48) · [三进程账](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_WINDOWS_HOST_QUALIFICATION_DECISION_BUNDLE_V2.md:39) · [实际停点](C:/ProgramData/G2-CC02-SlotQualification-V1/tool/CC02_FOUR_PHASE_ENTRY_V2_PREFLIGHT_ACTUAL_V1.json)

对外层原柄，正常启动后仍需按既有规则证明 PID、创建时间、实际映像、真实权限与截止来源。尾部最低候选含原柄等待、实际时间、出口、R5 峰值、原柄关闭五项，外层预建耐久回执的单次写、同步、关闭三项。如再作同柄定位读回为九项。内核等待超时只提供一个截止时点，保管链仍需在 UNKNOWN 下成立。`Retain` 当前可以无限等待，不能把它当作 150 秒内结束的证明。条件性尾上界 `118+9=127`，余 1 次；它不替代真实外层的循环、取消、去向或开销证明。 [接收器 R5 账](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_R5_RECEIVER_INTEGRATION_V1.md) · [当前保管](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_SUPERVISOR_ENTRY_V6.cs:180)

## 可证伪的局部复用边界

输入族为固定保护范围、管理员主令牌、一次实际挂起创建和一次 `CREATE_NEW` 的正式 Run 输入。具体实例是 V6 的正常创建路径，创建和接收始终保有同一 `SafeFileHandle` 实例，原线程尚未恢复，同一同步线程保持本地主令牌，受保护 `FileStream` 有拒共享写权限，接收前无写者。度量为保持令牌、原柄和真实终态断言时的 R2 显式工作次数。允许任意外部来源的通用接收法必须再次核实文件空状态和接收方本身的令牌。当前分离式 V6 路线还在创建者和接收者对原线程及创建时刻各查一次。实例至少多付 6 次。对可验证地共享上述同一线程和原实例的最强通用做法，职责固定处检查一次即可，能达到同样结果。复用这一常规方法，不引入新机制或修改原验收义务。 [现行启动及接收](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_SUPERVISOR_ENTRY_V6.cs:233) · [现行原柄验证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_SUPERVISOR_V5.ps1:273)

- 对旧公开 `Run` 保留独立受权检查，包括文件长度／位置、接收器令牌与调用者提供的真实出生。只在同一程序集内的固定 `RunCreated` 接口接收由当前入口创建的实际原柄和刚预建回执，公开端不能选择内部模式。原回执路径、属性及保护 DACL 仍复核。
- 在实际同线程入口一次性查询令牌类型和提升状态。原 GetCurrent 与 SID／管理员角色移到统一收费，释放仍计。接收器检查挂起原线程归属、原进程 PID 和真实出生及未终止，一直保留实际退出时的同出生对照。创建者 `IsProcessInJob` 保持；boot 仍单独核原生时间和线程。数据面、保护、峰值、独立外层结果和运行额度保持原核验条件。
- 接收器内部路径减 7 次（当前主体 5、空文件长度与位置 2），创建者增加 3 次完整令牌收费并减 2 次重复对象查询，总工作预计 `888−7+3−2=882`，外层未分配部分为 14 次。继续保留 19 次接收尾限和 `118／128` 内核尾组合。需用隔离的公开端负例和编译可见性核实入口分界。任何合格外层实际缺席时留在源码验证。

## 派生稿及实际边界验证

| 文件 | 长度 | SHA-256 |
|---|---:|---|
| `CC02_SYNTHETIC_SLOT_SUPERVISOR_V6.ps1` | 25,981 | `02f415b50aac487a4bd071a956b6328112f95ba8f51d1e1196de50bd9f40a49e` |
| `CC02_FOUR_PHASE_SUPERVISOR_ENTRY_V7.cs` | 17,785 | `725ce87d5ce381c12ad093b5a0895a504d4ddb8aa7a54a90a9145e82ba9cba46` |

- 以本机 .NET 9.0.10 引用联合内存编译，零诊断。PowerShell AST 通过。反射核验 `RunCreated` 是程序集内部方法，`Receive` 是私有方法，公开 `Run` 在任何实际动作前拒绝缺出生时间。入口的范围守卫在 882／118 边界上通过，低一个工作或尾计数即拒绝，整案证明标记缺失也拒绝。源码中的实际 `CreateProcessW` 和接收器业务未执行。 [V6 接收器](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_SUPERVISOR_V6.ps1:257) · [V7 入口](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_SUPERVISOR_ENTRY_V7.cs:203)
- 外层回执只跑一项公开文件原语对照。自有 192 字节叶 `CREATE_NEW` 后单次写与同步，按偏移零在同一原柄一次请求 193 字节，实回精确 192 字节，逐字节相同。无 Seek，关闭一次，自有临时叶已清理。由此可把外层同柄读回分配为一次显式调用，外层九项晚段为有条件 `127／128`。对照目录、对象管理权及测试自身回证与正式保护根分开。 [定位读回实测](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_OUTER_RECEIPT_POSITIONAL_READ_ACTUAL_V1.json)

## R6 具名路径反例

Probe V9 声明的固定根下清单已有 10 个名字，含固定工具、暂存与发布叶、A 与 B 两个案槽，以及五份 verifier 记录。B 只做不存在性核验，在原静态清单中仍占一个名字。当前 V7 会另 `CREATE_NEW` `verifier\four-phase-supervisor.bin`。指定成功轨迹在同一次验证至少触及 11 个既有口径下的具名路径。若另为外层落一个新叶，则至少 12 个。未计其他受保护装载资源已经足以超过 10，因而不能只按写入对象数报 R6 通过。 [Probe 名单](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_QUALIFICATION_PROBE_V9.ps1:70) · [原十名上限](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_WINDOWS_HOST_QUALIFICATION_DECISION_BUNDLE_V2.md:44) · [入口回执创建](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_SUPERVISOR_ENTRY_V7.cs:244)

后继若复用一个现有物件，应在早在 Runner 创建 before/after 回执前即能记录独立故障，在确证原写者结束后才能追加原始回证，还须覆盖未证终态、单次耐久和历史内容绑定。单在下游把新文件改为 `after.json` 同名会与 Runner 的 `CREATE_NEW` 冲突。当前保留原限制和已触发的 Win32 结果。最新范围的保护运行票、监督独立回执和 `after.json` 的按名读取均为 Win32 2。实际四阶段、凭据读取以及 V7 公开或保护发布均为零。
