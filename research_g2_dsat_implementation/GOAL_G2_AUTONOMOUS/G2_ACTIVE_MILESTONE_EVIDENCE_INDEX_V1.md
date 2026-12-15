# G2 当前里程碑证据索引

状态核对时刻 `2026-11-21 14:46:05 UTC`。线程目标为 active，原 G2 全部验收项继续适用。本表只更新本轮核到的事实。历次审批、实际运行、失败前缀和旧来源锁均保留。 [目标账本](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/GOAL_STATE.json) · [原十二项验收](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/FINAL_ACCEPTANCE.md:37)

## 一次 BindOnly 本机交接

当前代理会话的实际 SID 为 `S-1-5-21-3999791725-3004789629-844009965-1001`，非提升，输入已重定向。本轮核验了执行包和入口源码的原文 SHA-256。识别码 `326dac2b162d4a4187697722ba52dd0c` 对应的四份运行回证均未出现，绑定结果仍为 NOT_RUN。执行包中的原决定记录为 UNDECIDED。本机操作方明确确认该包后，以普通、未提升、输入不重定向的 PowerShell 控制台运行下列冻结命令一次，并按正常 UAC 流程处理 worker 的本机提升提示。 [冻结执行包](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_DESCRIPTOR_ADMISSION_V2_ENTRY_EXECUTION_PACKAGE_V1.md)

```powershell
Set-Location -LiteralPath 'D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS'
& 'C:\Program Files\WindowsApps\OpenAI.CodexPrimaryRuntime.v26-1116-1210-0_26.1116.1210.0_x64__3k8sg7r9htsxt\dependencies\native\powershell\pwsh.exe' -NoLogo -NoProfile -NonInteractive -File 'D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\CC02_DESCRIPTOR_ADMISSION_V2_ENTRY_HOST_V1.ps1' -Coordinator -BindOnly -EvidenceId 326dac2b162d4a4187697722ba52dd0c -EntrySha256 8b8fd92abc00dcd6398993f79e465385f49e6984b124bffdd440df0605b28def -LaunchScopeSha256 2122f0620f07ac9cbb2c0ab420593ecebf96a183b856b48cc8a710f801434eab
```

登录额度为零。运行后对照同一 ID 的 `.binding.json`、`.stdout.bin`、`.stderr.bin`、`.final.json`。控制台的 `CC02 BOUND` 早于退出核验，只表示绑定记录已封存。终态判据是同一 `bindingSha`、实际两端 PID 和十进制创建 FILETIME、`status=BOUND_ONLY`、`releaseAttempted=false`、`logonCount=0`、双路 EOF 及两进程原句柄退出码 0。原始两流长度和 SHA 按真实文件复核。失败、部分提交或不明所有权保留已见前缀。同一 ID 禁止重跑或清除回证。 [实际代码与回报](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_DESCRIPTOR_ADMISSION_V2_ENTRY_HOST_V1.ps1:478)

## 里程碑与完成证据

| 里程碑 | 已有证据与可引用级别 | 独立验收仍需 |
|---|---|---|
| 1　普通环境与 BindOnly | **静态核验**。单文件入口、两阶段门、原进程句柄、独立标准流收集已冻结。**现场只读**。当前令牌、重定向和空回证路径已重新核对。 | 实际普通控制台、两项原句柄身份和本机一次运行的四份回证。 |
| 2　描述符、保护副本和四阶段合成验证 | **实测**。已发布 V3 有同物读回和保护 DACL；旧描述符尝试留下 UNKNOWN（0–1）且零可补发额。**静态核验**。V5 的同柄散列与首失败 R2/R3 源码分支已核。描述符入口合账正常 612、收尾 127 次为静态守卫。 [只读实测](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_DESCRIPTOR_ADMISSION_V2_PREBIND_RESULT_V1.json) · [源码账](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/FINAL_ACCEPTANCE.md:1008) | 一对新的、同一次非重定向驻留的活体进程、真实命令及执行票。BindOnly 已退出的 PID 无后续授权。描述符本次新批准限一次并保持候选性质。V5 保护副本发布与一次四阶段验证各用独立授权，验正常和失败的原始流、DACL 前后、同物终态、消费及总资源。 |
| 3　正式 Windows 宿主与 CC02 两案 | **实测合成**。AppContainer 和受限保管 V3 的组件证据。**静态核验**。现场重核 R62、P 和 S 与冻结长度和 SHA 一致；正式适配器与 P 的保护副本当前均缺。 [两文件来源](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_TWO_FILE_IMPLEMENTATION_V1_STATIC_ACCEPTANCE.json) · [宿主最小合同](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_WINDOWS_HOST_INTEGRATION_REQUEST_V1.md) | 合格主体、持久排他写者和不明消费封闭；正式逐案 Grant、原件同物和 Attempt；耐久 Commit 后的独立启动批准；一次 Handoff、同次 P 的 READ_ACK 和完整诊断。拒绝须归因 P 第 316 行所对应的 R62 第 191 行，独立回读各案完整 7 字节并证 Approval 未读。 [分支验收](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_EXACT_PRE_WRITER_REFUSAL_ACCEPTANCE.md) |
| 4　CC01/CC02 容量、R1–R8、G4、Native Job 和回归 | **条件证明**。CC01 合格子域 S≤128,000、C≤4,096、M≤4,096 及 Producer-A 局部界。**实测组件与条件反例**。G4 部分真实加载与 32 MiB 读请求反例。**静态核验**。R56 保存原 Oracle 与 14 模板／20 变体。Native Job、定向回归和正式两案账均为 NOT_RUN。 [B–H](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/FINAL_ACCEPTANCE.md:19) · [G4 矩阵](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_FOUR_ROLE_D_ACCEPTANCE_MATRIX.md) · [回归 Oracle](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_14X20_ORACLE_AND_RETAINED_OUTPUT_AUDIT.md) | 正式八类资源按实际外层和各角色合账，覆盖首次失败、保留前缀、发布和两案共存。G4 绑定四角色真实加载。逐槽核 R/O/I、Barrier、祖先终止、独立 EOF、退出、限额和回收后才签单次 Native Job 票。定向回归须具名 ROOT、G4 准入、一次实际运行和独立 Oracle。 [R1–R8](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_WINDOWS_HOST_INTEGRATION_REQUEST_V1.md:63) |
| 5　论文复核材料 | **当前证据索引已可用**。架构与状态机沿正式 P/S/宿主合同。安全因果以持久对象、独立读回和同进程终态分层。各类资源分别区分实际请求、条件上界和未证。 | 补实际批准与原始回证、版本化运行命令、失败记录、同口径资源对照及复现说明。独立创新须另有同等能力的最强通用基线和严格可核差距。 |

可用于论文的现有反例是两份各 39 字节的合成 Policy，原状态投影相同，但一份在资源行数处分支失败，另一份进入后续资源字段检查。这个反例只证明固定状态投影无法定位拒绝谓词。拥有同一真实输入绑定和完整现场诊断的成熟实现同样能定位，当前证据保留为威胁模型与验收设计依据。 [反例与复现条件](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_EXACT_PRE_WRITER_REFUSAL_ACCEPTANCE.md)

## 可独立并行表决的原冻结申请

以下四项与 BindOnly 的现场结果无依赖。已重新核对四份原文件的字节长度和 SHA-256。两项加载诊断的固定解释器实际摘要匹配，两组源码申请各三个目标文件均未被占用。沿用源申请的角色、范围、次数和停止条件，各项决定独立。 [原集中审批](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/HUMAN_APPROVAL_BUNDLE_CURRENT_V5.json)

| 独立决定 | 现有授权范围 | 冻结 SHA-256 | 原申请 |
|---|---|---|---|
| `R62_FULL_RESTRICTION_LOADER_DIAGNOSTIC=APPROVE` | 按原请求仅运行一次全限制 CPython 加载诊断，保留真实加载、退出和本次拥有资源的收尾证据。 | `3f702426d52a9a1e18c7b243bb2484de22f022fe2384c5abcd3990a239ae9fda` | [冻结申请](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_FULL_RESTRICTION_LOADER_DIAGNOSTIC_REQUEST_V1.json) |
| `R62_ORDINARY_LOADER_DIAGNOSTIC=APPROVE` | 按冻结命令执行一次普通写受限 CPython 加载诊断，保留实际结果与拥有句柄的回收。 | `3f8f2d34dc17562567e9cd73271e79625d883f584440d3f868b2d492b4415c73` | [冻结申请](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_ORDINARY_LOADER_DIAGNOSTIC_REQUEST_V1.json) |
| `DIRECT_ABI_SOURCE=APPROVE` | 仅编写三份新源并静态复核。构建、首次加载及正式运行留在各自阶段。 | `09c97af65f1eb3d74e2dc9817fca4ddb72c290a54f06d958fea49d8b46db8303` | [冻结申请](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_DIRECT_ABI_SOURCE_AUTHORIZATION_REQUEST_V1.md) |
| `R56_SUCCESSOR_SOURCE=APPROVE` | 仅新建一目录及三份后继 Python 草稿并静态复核。部署和定向运行留在各自阶段。 | `800bf27d50e04950383751af1414ff3a710e29ad940fd452972804ca7b7cea36` | [冻结申请](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_SUCCESSOR_SOURCE_AUTHORIZATION_REQUEST_V1.json) |

验收仍开放。仅在全部正式证据已经核齐后登记 G2_GOAL_COMPLETED。
