# CC02 正式 Run 装载分离及证据

## 实施前的可证伪声明

输入族为固定 `-ExecuteApprovedRun`，由保护运行范围和固定运行库约束的四阶段输入。具体实例为已发布的 105,093 字节 Runner V12。其正式 Run 路径读取独立的 43,008 字节预编译库。V12 内嵌 C# 对应单独的 `DescribeAdmission` 参数集，该参数集在 Run 输入域外。在同一 Run 合同中，度量为进入已绑定 `ScriptBlock` 时仍要分配的具名源正文缓冲与明示请求量。 [V12 定义](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_RUNNER_V12.ps1:66) · [静态审计](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_ENTRY_R2_R3_SOURCE_AUDIT_V1.md)

对完整、按原字节确证的多模式源码，常规最省内存的基线是同柄增量散列、流式 UTF-8 解码到唯一源字符串，然后交给 `ScriptBlock.Create`。即使无整份 UTF-8 副本，105,093 个 UTF-16 单元依然需要至少 210,186 字节的正文字符串。当前实现的整读再解码实为 315,279 字节。将正式 Run 的源码与历史 Admission 源分开后，若派生稿正文不超过 32,768 个 ASCII 字节，沿原整读再解码的峰值也至多 98,304 字节，较前述完整源下界至少少 111,882 字节。本对照在相同固定 Run 入口、观察和失败保全义务下成立。具备相同模式专用化的通用构建亦可达到此结果。采用已知的构建方式，无研究新机制主张。

验收直接比对正式 Run 的参数、主路径 AST 和原 43,008 字节库。只去掉 Admission 参数、该分支专用函数和内嵌 C#，把三个依赖模式的固定值化简到 Run 侧。V12、旧入口与保护历史不动。后继 .NET 入口只固定新稿路径、长度和 SHA。将派生稿超宽、参数／AST 有未列差异、编译失败或动态验证越界作为拒绝。最终统计需包含 `ScriptBlock` 可能仍引用该源字符串的较晚同窗。该修订局部解决整读解码反例，独立的 R2／R3／R5 账和真实无 Job 宿主仍是执行准入项。

## 实施和局部验收

| 新源码 | 字节 | SHA-256 |
|---|---:|---|
| `CC02_SYNTHETIC_SLOT_RUNNER_V13.ps1` | 22,978 | `2fc768effff3efba2ee56ccc0093882f4f2d5af1908b5d4475a9e3eae8f6e013` |
| `CC02_FOUR_PHASE_SUPERVISOR_ENTRY_V4.cs` | 16,988 | `9c02f7420ae55d63ae849a6755180946a737b6d53593e2ee891c8d9d0e134740` |

- Runner V13 保留正式 Run 的 16 个参数属性及 38 个未改顶层语句，主流程只有移除无作用的内嵌源变量清理。生产条件中的保护稿路径、已认证的监督者及协议 3 保持。PowerShell AST 无错误。V4 继承 V3 已验映像同柄分块，并把启动和运行范围映射到后继范围名。以 .NET 9.0.10 的本机引用和同一 V4 接收器在内存编译，零警告、零错误。只调用 `RunnerCommand` 拼装命令，boot 与 Run 两种命令解析通过，旧长度和错误摘要均在命令组装前拒绝。没有执行这些命令。 [Runner V13](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_RUNNER_V13.ps1) · [入口 V4](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_SUPERVISOR_ENTRY_V4.cs)
- 真实 ASCII 原文为 22,978 字节，同一步的 UTF-8 与 UTF-16 正文合计 **68,934 字节**，比 V12 实例少 **246,345 字节**。该步预算内余 **193,210 字节**。脚本装载仍为 4 项明示操作，请求字节减 **82,115**。若 `ScriptBlock` 跨阶段持有来源正文，仍要计入 **45,956 字节** UTF-16 正文及其真实保留边界。没有将局部余量登记为完整 R3 余量。 [确切长度和源检查](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_SUPERVISOR_ENTRY_V4.cs:125)

## 晚段 R2 复核

只有第四个 Probe 实际已恢复才可使 Probe 晚段达到 `14+25+21+22=82`。进入 ObserverAfter 前，Runner 已完成 Writer 的 DACL、同步和 seal，且已释放 Writer 原进程、两份阶段令牌和此前每个阶段的原进程。失败收尾至多 26 次。当前 `Launch` finally 最多关闭最后阶段的令牌、初始线程及两路服务器，共 4 次。随后 `$owned` 最多 13 项，含 1 个 Supervisor 引用、1 个普通桌面引用、8 个目录 pin、2 个源 pin、1 个末阶段原进程。释放凭据 1 次、journal 的写／同步／关闭 3 次、最终报告收发及两路关闭 5 次。由此晚段核心保守上界为 **82+26+17+3=128**。早段成功前缀至多 60 次，预恢复 Runner 最多 34 次，即使同用接收 17 和入口收尾 9 也为 120。没有扣除任何已发失败动作。 [Runner 流程和关闭](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_RUNNER_V13.ps1) · [独立接收分项](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_ENTRY_R2_R3_SOURCE_AUDIT_V1.md)

外层对 Supervisor 的原柄等待、出口查询、出生／结束身份和关闭仍须计费。晚段核心已用全额，故不能当作可执行上界。后续最小责任是把合规外层的收尾动作并账，证明同额吸收它们，同时完成整体 R3 同窗和 R5 活动证明。V4 的提升、无 Job、原句柄门保持。候选文件未发布，未启用运行范围，实际四阶段与凭据读取均为 0。 [实际启动停点](C:/ProgramData/G2-CC02-SlotQualification-V1/tool/CC02_FOUR_PHASE_ENTRY_V2_PREFLIGHT_ACTUAL_V1.json)
