# CC02 单 PE 的有界成员取证

## 可证伪的输入与对照

固定输入为上轮已测的三个不同阶段源码投影、Runner V14、Runner Native V12。载体用本机普通 PE 加压缩成员和固定尾表，Reader 只选定一个真实角色成员。度量为同一输入中需要读取的明示字节、被保全的卷和 File ID，以及单次解码驻留。按完整文件在每个角色独立重读的最强通用基线，任何一个具体角色都须付整个载体字节。标准自索引容器在已有权源锁定同一物理对象及覆盖完整载体的条件下，只需读固定表与一个成员。这里用相同强常规方法预测 Writer 或 Native 的原始字节可以重建，实际明示字节严格小于这个具体完整载体。内容相同的克隆必须在物理身份门拒绝。若摘要错误、成员互相覆盖、解压长度与声明不符仍被接纳，则否决方案。 [上轮容量](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_TOOL_NAMESPACE_AND_PACKING_V1.md) · [投影与内存](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_RAW_CAPTURE_AND_MEMBER_WINDOWS_V1.md)

试验仍是公开惰性程序。父侧只对自有临时物件实际写入，取同柄 File ID 和 SHA，再以只读、只共享读的原引用持续保管。子侧用系统已备的 .NET 9.0.10 配置装载同一个 PE；它只是按预期目录表摘要读取所选成员并输出统计，不运行任何解包后的源码。约束含 131,072 仅作公开容器夹具的绝对物理护栏，旧 Probe 的 64 KiB 正式源码门和所有联合启动门保持其原要求。表及成员摘要由外侧给入参，不用文件自报摘要充当证书。没有真实身份、凭据、生产文件、保护副本或四阶段副作用。

另做同一对象的 Windows PowerShell 5.1 对照。冻结上一项实际载体字节与 Writer 的 10,955 字节压缩片段。按已核表和偏移从独立原读柄取得精确压缩片段，再用库存 Deflate 复原 38,487 字节，校双摘要、精确解压长度及前后文件身份。随后仅解析内存脚本块，记录真实 AST 文件来源。若内存解析没有真实文件路径，旧 `$PSCommandPath` 门仍无法通过。该对照验证成员读和解码的组合，原始 `-File` 角色路径及生产装载授权另证。

## 单载体运行结果

公开载体是 **70,945 字节**，含 12,288 字节惰性 PE 和 432 字节尾表。三个阶段字节投影的原 SHA 与前一轮完全相符，Runner V14 和 Native V12 也各保留原字节。Recovery 和 ObserverAfter 使用同一数据项，逻辑角色身份仍须由合格启动者另核。外侧同一只读原柄现场验完全量摘要并保留，子侧重开同一文件时核真实卷及 File ID、目录表摘要和所选成员的两类摘要。解包后的角色原字节未进入调用。 [公开读器源码](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_BOUNDED_PE_MEMBER_FIXTURE.cs.txt) · [单 PE 实证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_BOUNDED_PE_MEMBER_ACTUAL_V1.json)

| 选中成员 | 原字节 | 压缩字节 | 表与正文读次数 | 实际请求字节 |
|---|---:|---:|---:|---:|
| ObserverBefore | 30,807 | 9,128 | 4 | 9,560 |
| Writer | 38,487 | 10,955 | 4 | 11,387 |
| Recovery／ObserverAfter | 37,645 | 10,552 | 4 | 10,984 |
| Runner | 23,052 | 7,537 | 3 | 7,969 |
| Native | 43,008 | 20,053 | 6 | 20,485 |

五个独立读取均恢复同一成员 SHA。零诊断联编的 .NET 9.0.10 实际公开子进程选择 Writer，独立原进程柄确认退出 0，双路到 EOF。应用目录前后都只有一件文件，原主读柄真实 File ID 保持。非法成员、物理长度、表摘要、重叠目录、解压溢出、压缩摘要、原文摘要以及具有同 SHA 但不同 File ID 的真实副本均被拒，共八件负例。表读一次，正文单次请求至多 4,096 字节。目录证据不把源码摘要当批准来源，固定的预期摘要和值均由公共夹具外侧给出。

## 原 Windows PowerShell 宿主的结论

按同一个载体 SHA 重新建立公开物件，以 Windows PowerShell **5.1.26100.9818** 从同一个 File ID 的实际独立只读柄选取 Writer。实际仍为 **4 次读取、11,387 请求字节**，另有两次 Seek 和身份查询。库存 Deflate 恢复并验真 38,487 字节，严格 UTF-8 解码得到同样 38,487 个文本单元。`ScriptBlock.Create` 解析到原 9 个参数，未执行脚本块。该子进程原引用退出 0，两路 EOF 且 stderr 为空。真正 AST 文件路径为 `null`。 [Windows PowerShell 实测](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_WINPS_MEMBER_PARSE_ACTUAL_V1.json)

这给出当前启动的两个准确阻塞。角色仍依赖实际 `$PSCommandPath` 和 `-File` 来源身份，纯内存 `ScriptBlock` 不能出具原文件身份。读器给出实际 File ID 和双摘要，正式入口须把这些权源证明与真实执行关联。公开跨宿主夹具的 `-EncodedCommand` 参数实际为 **19,424 个字符**，超过当前 `Invoke-Phase` 的整串 700 字符上限，不能直接用作正式入口。若该参数在 Writer 解码窗仍驻留，其 UTF-16 仅本体就要 38,848 字节，加入现有分项 248,144 与表 432 后为 **287,424**，超过 262,144 **25,280 字节**。这个条件热区不能从公开 CLR 成功推出运行通过。 [当前实际命令与长度断言](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_RUNNER_V14.ps1:88) · [Probe 实际路径守卫](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_QUALIFICATION_PROBE_V9.ps1:682)

可沿用的是有限表、单成员读取、同一对象和两个摘要的绑定。正式后继需提供更小的认证启动传递或可证的缓冲释放，保持载体和成员的物理来源义务，并核定整个运行里的命名和 R2／R3 费用。两个公开临时应用目录均清理。真实提升且无 Job 的三进程外层仍缺，生产脚本没有按该实验替换，容器没有发布。四阶段启动、凭据读取和受保护写入均为零。
