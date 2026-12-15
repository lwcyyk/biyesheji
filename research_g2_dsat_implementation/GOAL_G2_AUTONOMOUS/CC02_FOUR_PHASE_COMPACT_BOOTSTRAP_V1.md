# CC02 受核来源的紧凑启动对照

## 可证伪声明

输入为同一公开 PE、固定 Writer 成员与已知的 Windows PowerShell 5.1 进程边界。度量是实际原生命令行字符数、从一物件取得的原文摘要、额外进程／具名物件数，以及错误绑定是否在目标读取之前拒绝。上次实际 `-EncodedCommand` 需要 19,424 参数字符。将全部加载器作为命令文本交付的通用做法在这个输入上超过现有 700 整串门。标准短引导加已核文件成员可减少命令字符，同时不放宽来源。候选在同一只读 PE 中预留短引导字节。由已核的父侧用 Windows 受限进程环境给出物理指向、范围、确切引导 SHA 与表的预计摘要，再在原柄上读取。短命令必须先验证精确引导，不执行摘要不明的内容。所得内层读取代码再独立核同柄 File ID、表和可证的 Writer 片段。标准单物件有界装载可达到同样效果，无新机制主张。 [上一轮实际输入](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_BOUNDED_PE_MEMBER_V1.md)

公开夹具的通过条件是实际 `[Environment]::CommandLine.Length` 不超过 700，父侧在子存续时保有原载体读引用，唯一应用物件的引导和 Writer 均与预期摘要一致，原进程退出 0 且双 EOF。另用错误引导摘要和错误 File ID 检验拒绝顺序。同一环境只指向自建的公开临时物，里面 Writer 原文仅解析，生产角色、凭据与保护区不进入。实际起点信任来自这个公开父侧，不能外推为正式同账户进程权源。 [现有命令门](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_RUNNER_V14.ps1:97)

第二个公开对照针对同一输入的文件流缓冲。库存 `File.OpenRead` 的 4,096 字节默认缓冲在可能驻留的 Writer 组合中多付空间；改成同等只读共享的标准 `FileStream` 构造并指定 1 字节，可撤掉这项大缓冲。只核该差异在真实原生命令行仍≤700、且 Writer 的输出摘要与 V1 完全一致。两种错误绑定只采用 V1 实际负例，避免在 V2 重做。本对照不把减少显式缓冲当真实整案内存通过。

## 实际结果

| 公开对照 | 原生命令字符 | 启动退出 | 同一 Writer 原字节或拒绝边界 |
|---|---:|---:|---|
| V1 正向 | 649 | 0 | 同一 File ID，从四次选区读取得 11,387 请求字节，复原并解析 38,487 源单元。 |
| V1 错误引导摘要 | 采用相同命令 | 23 | stdout 为空，引导未进入成员读。 |
| V1 错误 File ID | 采用相同命令 | 24 | 完整返回 `CARRIER_IDENTITY`，未到成员目录。 |
| V2 显式缓冲 1 字节 | **673** | 0 | 原 File ID、摘要、4 次及 11,387 请求字节继续一致。 |

四个原进程引用都真实确认退出并持有到双 EOF，stderr 均为空。V1 与 V2 使用同样的 74,647 字节 PE、3,702 字节引导及其完整摘要。父侧明确传入 1,090 字节受限 Unicode 环境。只创建一个应用物件，两个自有临时目录已经清理。V2 实测的 673 字符比当前门少 27。两次正向都只解析真实 Writer 成员，AST 文件路径保持 `null`，没有执行它。 [V1 结果](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_COMPACT_BOOTSTRAP_ACTUAL_V1.json) · [V2 结果](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_COMPACT_BOOTSTRAP_ACTUAL_V2.json) · [V1 实际执行文本](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_COMPACT_BOOTSTRAP_EXECUTED.ps1.txt)

将公开 V2 的源码内存加入上轮 Writer 分项，额外保守列目录表 432 字节、引导 UTF-16 7,404、两份 673 字符命令及两份 1,090 字节环境、显式缓冲 1 字节。`248144+432+7404+4×673+2×1090+1=260853`，相对 262,144 余 **1,291**。同一口径的 V1 默认 4,096 字节缓冲可能把已列组合推到 264,852。未列的解释器内部、中间字段及生产进程开销仍须核。命令宽度通过的范围只到公开加载链。 [原同窗](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_RAW_CAPTURE_AND_MEMBER_WINDOWS_V1.md)

R2 对照按现有源码每阶段自校脚本为新开 1、两次 `Handle-Facts` 各 3、正文 4、关闭 1，合计 12。公开链若沿用当前位置已计费方法，以新开、长度、设位、引导读、关闭各 1，以及成员读取侧的两次 ID、另一次长度、两次设位和四次读，合计 14。每阶段增加 2 次已列动作，四阶段 8 次。沿未实施的同叶候选 880 次合为 **888**，仍缺真实装载路径、来源鉴别、实际外层与失败收尾。两层内部 I/O 费用须保持原规定分类。此数不替代正式门。 [Probe 原脚本读](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_QUALIFICATION_PROBE_V9.ps1:475) · [候选同叶费用](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_SINGLE_LEAF_CROSS_PROCESS_V1.md)

本机当前命令工具自身重新查询，`IsProcessInJob` 成功且为真，当前管理员角色为假。原实际提升入口的 Job 拒绝仍有效。正式需要有资格的既有原进程持有人向子端交付绑定环境，环境值本身不构成批准。现有 `-File` 和 `$PSCommandPath` 权源职责、真实单叶回执、R5 及总预算仍待证。当前没有替换生产候选、发布保护载体、读取凭据或启动四阶段。 [原提升入口实证](C:/ProgramData/G2-CC02-SlotQualification-V1/tool/CC02_FOUR_PHASE_ENTRY_V2_PREFLIGHT_ACTUAL_V1.json)
