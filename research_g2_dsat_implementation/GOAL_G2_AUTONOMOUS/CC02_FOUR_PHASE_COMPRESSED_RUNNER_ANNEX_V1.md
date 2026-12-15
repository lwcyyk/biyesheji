# CC02 Runner 原件压缩与双路回证扩展区

## 可证伪的分离声明

输入族是冻结的 24,412 字节 Runner V31、50,176 字节 Native V26、136 字节现有目录头及 1–8,192 字节 Scope。具体反例选一字节 Scope，原未压缩的存储终点为 91,109，已超过外围实际接纳原扩展区的 89,832。双路合计 489 字节又超紧凑区 488 字节，因此原未压缩方案无法在同一原物的现有双区保全这条输入。度量为既有物理保留区、目录实际请求、完整运行源码的独立 SHA、真实句柄读回和故障停止。

最强常规办法是在既有受摘要绑定的目录中只压缩 Runner。标准 Deflate 已将确切 Runner 缩至 7,944 字节，压缩成员 SHA-256 为 e178d4dfa01c38ac291d78b2eb75fb43fbbe20c2bbfc899a0dec548900ba3e44。候选只允许这一确切成员。在既有窄句柄中按目录先验完整压缩字节，再输出最多 24,412 字节，并以宿主独立提供的原 SHA 做最终绑定。预测 Scope 上限 8,192 时物理终点为 82,832，现有扩展区可达且保有所需 8,472 字节。目录、阶段资料、Native、源偏移起点、EOF 与权源语义沿用。允许同样封装的常规方法可达到相同结果。

不采用通用自动识别压缩。旧原文、错压缩成员、任何非精确解压长度、哈希错、目录偏移或窄句柄不符均拒绝。检查实际联编器、真实自有原物及独立读回，在原 Runner 启动之前验证该变更；不使用真实凭据和保护主件。


## 实际原件与独立验证

| 构件 | 字节 | SHA-256 |
|---|---:|---|
| CC02_FOUR_PHASE_RUNNER_V31_DEFLATE_V1.bin | 7,944 | e178d4dfa01c38ac291d78b2eb75fb43fbbe20c2bbfc899a0dec548900ba3e44 |
| CC02_FOUR_PHASE_SHORT_SOURCE_BINDER_V4.dll | 10,752 | 7061cdf62215ce6cb9e416d6f8b581274aea1949ef29cff5d89a92e4299d7320 |
| CC02_FOUR_PHASE_SHORT_SOURCE_BOOTSTRAP_V6.ps1.txt | 2,695 | 75998a0fd7ac420e9d657ad518d5007bb84f875f7b462133fa329ea600aeb3e6 |
| CC02_FOUR_PHASE_STARTUP_PACK_V4.bin | 71,567 | bae00ea4664e73324cfe33b654c918fd9c7a138f8e607b472c0dd75590ce70fe |
| CC02_FOUR_PHASE_SUPERVISOR_COMPRESSED_RUNNER_CANDIDATE_V1.dll | 123,392 | d74340a1ae6874b4b6e56db819ca14c9aba21ad49a4cacf84e921cb945023be7 |

Bootstrap V6、Binder V4、Entry V49 和 Receiver V25 的入口宽度及摘要已配对。已精确重建 V48 对照，V49 实际编译的输入核验接收新 Binder，改字节拒绝。外层物理门 V11 绑定四件新组件，直接用原文件句柄核对压缩包和成员。V3、V4 均为 5 次同柄核验，读取请求从 84,338 降到 **73,016 字节**。首次物理夹具分别缺少现有句柄源所需的 unsafe 编译选项、反射传入的 PSObject 未拆包，修正夹具后完成原方法核验。[Supervisor 新启动对校验](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_COMPRESSED_RUNNER_SUPERVISOR_BUILD_V1.json>) · [原文件句柄实账](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_COMPRESSED_RUNNER_OUTER_ACTUAL_V1.json>)

独立父进程用原 V15 联编件的 Arm 方法在自有原物写目录。以最大 8,192 字节 Scope 测得源终点 **82,832**，距原扩展区起点 **89,832** 为 **7,000**。同一物理句柄在原位置写并核回完整 **8,472 字节**，原目录和来源字节全部保持，篡改回读样本被原 Valid 拒绝。该测试使用合成双路原文，未直接进入正式 SealCore。[实际原物验证](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_COMPRESSED_RUNNER_ANNEX_ACTUAL_V1.json>)

实际 .NET 10.0.14 子进程通过真实消息管道接收 **10,760 字节**。Binder 使用原进程互认和窄物理柄，按现有目录读取完整 Scope、原 Native 和解出的完整 Runner，实际 **8 次、66,540 请求字节**，三件摘要匹配。仅解析 Runner AST。五个实际拒绝对照分别覆盖未压缩目录成员、压缩成员错提交、解出原件错摘要、错目录摘要和带写权的原物柄。六个独立诊断均从原进程对象确认退出、两路 EOF。私有解码功能的短一字节与多一字节也分别拒绝。首次夹具用 8,192 字节 Scope 加未压缩反例，先在旧 Arm 的总宽度拒绝。该反例改用 1,107 字节 Scope 后进入 Binder 的精确宽度拒绝。[真实诊断与故障对照](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_COMPRESSED_RUNNER_ANNEX_ACTUAL_V1.json>) · [实际执行夹具](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_COMPRESSED_RUNNER_ANNEX_FIXTURE_V2.cs.txt>)

物理目录与原扩展位问题已由实际原物证明。外层 Arm 一次整区写仍是 82,944 字节。Binder 交付消息比旧件多 1,536 字节，外围接入新增 Binder／Bootstrap 字节也须合账。已知解压窗口数组至少 51,308 字节，接回三件后在清掉原消息前至少 93,540 字节，另有实际运行时和共享所有者。此处没有用物理压缩节省替代全局 R3、R5。正式受信轻量宿主仍待锁新 Bootstrap 和 Binder，紧凑 Probe 发布、当前独立启动资格及完整 R2/R3/R5/R8 均待。正式四阶段启动 0 次、唯一额度保留。[增量资源账](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_COMPRESSED_RUNNER_RESOURCE_DELTA_V1.json>)
