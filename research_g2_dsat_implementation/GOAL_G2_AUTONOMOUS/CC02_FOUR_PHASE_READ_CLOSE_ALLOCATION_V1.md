# CC02 三项既有读柄关闭的工作段计费

## 可证伪声明与最小改动

输入族为固定 Probe 的已核初始记录、实际解释器、已核保护源码三项读取，随后准许本阶段槽操作。取四阶段前三项读取均完整、第四阶段在检查 B 新鲜性时失败的合法轨迹。度量是同样的显式关闭、原字节和独立终态证据在 128 次收尾额度中所占的次数。最强通用的资源所有权做法按原柄的最后一次使用立即关闭，有失败时只按真实持有状态收尾。现有源码已在最后使用后关闭这三种读柄，但统一扣在尾段，所以这个具体输入至少在尾段多付 12 次。按实际完成点记账的通用做法与本修订可达同一结果。预测每个阶段成功归还 3 次尾段配额，总调用不变，工作段增加 12 次，第四阶段早退仍保留尚未发出动作的原尾部配额。源码与有界故障模拟可以反驳该预测。 [原各责任计费](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_RUN_SOURCE_SEPARATION_V1.md:19) · [原关闭](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_QUALIFICATION_PROBE_V8.ps1:340)

只移动各阶段三个原有且独立的本地读柄关闭的计费阶段。初始记录已取回、自身解释器 ID 与长度已核、保护 Probe 的整段读取与末态观察已完，才选工作段关闭。相关 Runner 全程 pin 保持。工作门在 CloseHandle 派发前拒绝时，引用留在原 Held 列表，原尾段可关闭一次。派发返回失败或效果不明则保存 UNKNOWN，该数值禁止再次派发。只按已经计入工作的关闭减尾上限。原阶段行为、ACL、文件格式、原回执、时限及 Job 门保持。

上界预期为 Probe 工作门 `85+128+119+144=476`，原 464，工作核心 `873+12=885`。前三阶段成功的尾部分别从 14、25、21 变成 11、22、18，合计 51。第四阶段在三项关闭完成之前至多执行共同前置和保全，其尾部不超过 14。完成三项后，第四阶段的 22 次守卫收紧到 19，使 Probe 最坏尾部为 `51+max(14,19)=70`。核心晚段可由 128 降至 116，最初多出的 12 次候选余量供外层终态与 R5，完整收尾必须实际按新入口合账，工作段余 11 次。无需更改老 Probe、Runner 或入口的任何原字节。

## 源码交付与边界验证

| 冻结派生稿 | 字节 | SHA-256 |
|---|---:|---|
| Probe V9 | 53,713 | `2a3199a013e83f106144ce08a10ae91ac3a47dce24e91de5c2b729d0100c23de` |
| Runner V14 | 23,052 | `42c8b9a2f3c8769fca3e5e441e8ad3938f90e359efe1c836a36f75424be1d40e` |
| 入口 V5 | 17,131 | `c66e70efabe2784b3219775169746a74fbb665c99c11223dec8bf03b0312ca3a` |

- Probe V9 的 Windows PowerShell 5.1 与 PowerShell 7 AST 都通过。只取出原 Close-Owned、Use-Budget、Use-Tail 等函数作替身派发。三次正常关闭计入工作，随后收紧尾段；工作配额拒绝原柄仍持有，并在收尾一次关闭；原生返回告警和派发抛出两类未知均登记并且拒绝第二次调用。三类验证期间没有执行 Probe 主流程。 [Probe V9](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_QUALIFICATION_PROBE_V9.ps1:336)
- Runner V14 只换保护 Probe 叶和准入内部分项，16 个原参数保留。入口 V5 绑定准确两份源码，仍调用冻结接收器。以 .NET 9.0.10 引用在内存编译，无警告或错误。只调用 `RunnerCommand`，boot 与 Run 生成命令通过静态解析。任一路径的摘要或长度不符，均在命令组装前拒绝。 [Runner V14](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_RUNNER_V14.ps1:179) · [入口 V5](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_SUPERVISOR_ENTRY_V5.cs:120)
- 对当前核心路径，工作 **885／896**，晚段尾部 **116／128**，早段保守 **111／128**。保留全部独立观察和真实退出动作。R5 计量路径若被实际接入，上一阶段三项峰值拟占工作 3 次。加外层先建的耐久回执和末段采集，已识别的迟段增量为 10 次，计入后候选 **126／128**。余 2 次仍须核超时保有、真实入口与异常收尾，工作尚须计完整外层派发。Runner V14 具名装载正文同窗为 69,156 字节，整体 R3 不以此判通过。 [R5 实测与新预算](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_R5_ORIGINAL_HANDLE_PEAK_STUDY_V1.md)

源码和回证已留存。现有保护副本和历史试验原样保留，候选未发布，四阶段启动与凭据读取均为 0。
