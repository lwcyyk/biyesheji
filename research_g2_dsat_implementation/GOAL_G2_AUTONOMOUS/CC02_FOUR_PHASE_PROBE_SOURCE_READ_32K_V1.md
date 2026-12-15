# CC02 Probe 同柄 32 KiB 来源读取

## 可证伪的分离声明

输入族为使用只读共享打开并持续持有同一 Windows 文件句柄的 40,427–65,536 字节精确长度来源。具体实例取 63,886 字节的确定性自有 NTFS 合成对象，与当前已发布 Probe V13 的文件长度相同。度量为实际发出的 ReadFile 请求次数、请求字节总和、同句柄的完整文件 ID、SHA-256、末态和具名散列缓冲最大分配。

最强常规方法在给定缓冲上限内使用连续顺序分块，并对每一笔实际返回量及同一对象的身份、精确长度和最终摘要进行验证。以 V13 冻结的 16,384 字节块作为对照，该实例必须发出至少四笔读取。候选只在来源分支把这个上限改为 32,768 字节。预测四笔变两笔，请求量都为 63,886 字节，最大块增加 16,384 字节，原句柄释放保持一次。允许同样 32 KiB 上限的常规顺序读取同样可以达到两笔。固定合成内容的一字节截短、增长、等长正文损坏及错原物身份均须保留原停止语义。失败已发请求计入实账。

正式四个顺序阶段每个只执行一次来源散列，因此完整路径条件节省八次。32 KiB 变体只涉及新工作区稿的保护叶名和 Read-Object 的来源块。保护发布、实际来源新 File ID、全局 R3/R5 及正式入口绑定仍待后续证据。本轮只以原生只读函数对子样本实测，其他用途的 64 KiB 路径、权限、竞争、四阶段流程和已有稿保持原样。


## Windows 5.1／NTFS 实测

V14 长 63,886 字节，SHA-256 为 a9db638e7b7ca558856c58d971ab1ccae272d39735317a13cd3d0dcd47def4f4。Windows PowerShell 5.1 解析无错；逐字节和函数 AST 对照确认只有新稿保护叶名及 Read-Object 的来源分块发生变化。未执行两个 Probe 的主块。[候选源](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_QUALIFICATION_PROBE_V14.ps1>) · [夹具和语法审计](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_PROBE_SOURCE_READ_32K_FIXTURE_V1.ps1>)

| 对照 | V13 | V14 |
|---|---:|---:|
| ReadFile 正文请求数 | 4 | 2 |
| 正文请求量 | 63,886 | 63,886 |
| 含同柄首末元数据和实际关闭的工作调用 | 9 | 7 |
| 读请求总量（含同柄元数据） | 64,710 | 64,710 |
| 原句柄关闭 | 1 | 1 |

实测正例返回同一卷、完整 File ID 与 SHA-256。短一字节、长一字节和错 File ID 均在读取正文前拒绝，并从尾窗关闭一次。等长损坏仍读取完整内容并在原摘要判据处拒绝。夹具使用自有 NTFS 临时对象，所有确认持有的句柄与夹具均已释放。[真实读请求和拒绝结果](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_PROBE_SOURCE_READ_32K_ACTUAL_V1.json>)

四个阶段的条件调用由 80／107／103／131 改为 78／105／101／129，合计 **421→413**。V15 当前仍绑定原 V13。八次减项只适用于新源码实际发布、物理回读和整链重新锁定之后，并以其他分项不变为前提。现有 889 次条件底账据此可至 881，补计五项宿主 API 和两条首读为 888，第三笔工作读为 889。完整双方额度守卫与尾部仍须独立核对，正式工作账不使用上述减项。[当前冻结的 V15 账](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_RUNTIME_REBOOT_REBASE_V1.md>)

## R3 同窗反例

用 Windows PowerShell 5.1 解析两份正式源码，实际取得 63,886 个 UTF-16 单元。Read-Object 函数体的原始文本引用与整个 AST 的文本引用相同。四阶段运行时该函数仍在调用中，原脚本源码由其 AST 仍保有。Runner 在启动 Probe 之前构造 Frame，共有 99,168 字节 Wire、8,193 字节 stdout、16,384 字节 stderr 暂存区。外围在监督进程恢复后设置两路各 4,097 字节捕获数组。在允许的真实时序中，Probe 正在计算来源 SHA 时三方可以同时持有这些区域。该结论来自真实 AST 观察和冻结源码时序，未产生正式运行的动态峰值。[同窗取证数据](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_PROBE_SOURCE_READ_32K_R3_SOURCE_RESIDENCY_V1.json>) · [Runner 帧和原读](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RUNNER_V25_NATIVE.cs.txt>) · [外围原始捕获](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_OUTER_RAW_CAPTURE_V4.cs.txt>)

| 同窗已列缓冲 | V13 | V14 |
|---|---:|---:|
| Probe 原 UTF-16 文本 | 127,772 | 127,772 |
| Runner Frame 原数组 | 123,745 | 123,745 |
| 外围双路原数组 | 8,194 | 8,194 |
| Probe 流式 SHA 工作块 | 16,384 | 32,768 |
| 已列小计 | **276,095** | **292,479** |
| 超过 262,144 字节 | **13,951** | **30,335** |

该反例尚未加入 Supervisor、Runner 程序源或其他具名缓冲。R5 仍 UNKNOWN。下一处明确修订点是将 Runner 活体采集与全尺寸 Base64 Wire 分开，先复用历史原文捕获夹具。若 Probe 终止仍不明，保留已经确认的原字节、原柄和未决读取所有权，并分别计清封存与接管，随后再决定是否纳入 32 KiB 变体。当前 V14 未发布。正式四阶段启动 0 次，余 1 次。[既有原始捕获与保全对照](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_RAW_CAPTURE_AND_MEMBER_WINDOWS_V1.md>)
