# R56/R55 内部输出的收尾责任与原生调用预留

**原样 R47 无法启动这一回归的 H。** 它为旧 Driver 固定了命令，且其外部 Job 强制只有一个活跃进程。R56 在进入工作目录前已要求其所在根 Job 至少有三个活跃槽。R47 有可审的 EOF 和请求登记组件。若把 17 次末轮读取放到 R56 和 R55 的收尾阶段，两个原读者在指定分支上分别需要 **76 次**与 **72 次**原生调用额度，旧门各自只保证预留 64 次。本轮结论来自冻结源码、内存替身与计数。 [上一轮确定的四条原始流和条件请求量](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_ROOT_ORACLE_AND_TERMINAL_ADMISSION.md)

## 可复用的 R47 组件与实际接线限制

- R47 原政策把 `child_argv` 固定到旧 Driver 和原 `--execution-lock` 参数。即使纸面上替换命令，将 R47 私有 Job 用作 R56 的 ROOT 时，R47 原生配置及回读始终要求 `ActiveProcessLimit==1`，H 入场要求 `active>=3`，形成直接冲突。R47 `OutputController` 也只掌握直接 Child 的 stdout 与 stderr。H 自身的两路外部流与 H 收 L、L 收 W 的四个读端具有不同管道对象与所有者。 [R47 原 argv](D:/毕业设计/auth-lifecycle/scripts/run_dsat_poison28_supervisor.py:556) · [R47 Job 限额](D:/毕业设计/auth-lifecycle/scripts/run_dsat_poison28_supervisor.py:682) · [R56 的 ROOT 检查](D:/毕业设计/auth-lifecycle/scripts/run_r53_local_main_host.py:888)
- R47 的 `OutputController.drain` 区分 Win32 109 和成功 Peek 后暂空。`ExplicitIO.call` 在实际回调前登记请求字节并分别记返回。在保留原 `configure` 的内存投影中，把批准的读取上限设为 1 字节，给相同的 2 字节请求和 1 字节返回。`PRE_QPC_COST` 拒绝且回调次数为 0，`QPC_SCOPED_COST` 调用一次并登记请求量 2。运行阶段原接口提供请求计量，全量额度门仍需单独前置。R47 的收集一直使用运行工作调用，异常进入其 finally 后直接关闭管道。旧有的读后 cap 和持久化截止反例也继续有效。 [R47 原账单](D:/毕业设计/auth-lifecycle/scripts/run_dsat_poison28_supervisor.py:169) · [R47 原 EOF](D:/毕业设计/auth-lifecycle/scripts/run_dsat_poison28_supervisor.py:900) · [R47 原失败收尾](D:/毕业设计/auth-lifecycle/scripts/run_dsat_poison28_supervisor.py:1180) · [既有读后截止反例](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_EXTERNAL_CAPTURE_AND_R47_BASELINE.md)

## 两个读者分别预留调用

原 R56 Native 和 R55 Native 都在工作调用前检查 `used+64<limit`，从而允许最后一次工作调用结束时只剩 64 次。对两个冻结 `call` 的内存投影，设置 `limit=100, used=35`。一次工作调用把 `used` 推至 36，下一次工作调用返回 `CLEANUP_RESERVE`。随后 64 次收尾替身调用通过，第 65 次在实际函数分派前报 `RESOURCE_BUDGET_EXCEEDED`。提高总限额后，原工作谓词仍可把末态余额用到 64。若以工作调用上界替代这条保护，必须证明该上界对同一批准范围的工作前缀实际成立。 [R56 关键门](D:/毕业设计/auth-lifecycle/scripts/run_r53_local_main_host.py:593) · [R55 关键门](D:/毕业设计/auth-lifecycle/tests/test_r51_driver_main_fault_contract.py:501)

考虑可以进入末轮的具名分支。H 已确认 L 退出且 O 计数为零，持有 O、L 和两根读柄。L 已确认 W 退出，持有 I、W 和两根读柄。各自每路至多 17 次 Peek、每次至多一次 ReadFile，读请求仍按上一轮 4,096 字节分块计划收费。若能证明每次读完整返回、写端已结清且剩余量至多 65,536 字节，则每路 16 次完整读加至多 17 次 Peek。一般计量按每路两种调用各 17 次，其上界包含未获 EOF 的路径。 [H 最终循环及回收](D:/毕业设计/auth-lifecycle/scripts/run_r53_local_main_host.py:818) · [L 最终循环及回收](D:/毕业设计/auth-lifecycle/tests/test_r51_driver_main_fault_contract.py:1287)

| 原读者 | 两路末轮读，两种上界 | 当前分支最后资源操作 | 与 64 比较 |
|---|---:|---:|---:|
| H | 66／68 | 两次 O 快照各 2 次调用，加 4 次关闭，共 8 | 74／76，差 10／12 |
| L | 66／68 | W 已确认退出，4 次关闭 | 70／72，差 6／8 |

这些是指定收尾调度的条件预算。它们展示原 64 保证无法直接支撑新证书；全部 68 次真正发生、故障时的完整 EOF 和调度上界各须补证。H 的原 9 句柄失败分支有已校正的 17 次 reap 加 1 次独立属性表回收。这个早失败分支与上表 4 句柄收尾分支分列。跨分支规划取有效分支上界，单支路还要纳入该支路上实际发生的其它操作。未获 `109`、读回异常或请求拒绝时照实保留 `INCOMPLETE` 或 `UNKNOWN` 及已持久的前缀。 [R57 原条件调用证书](D:/毕业设计/research_g2_dsat_implementation/2026-11-17_r57/sources/CONDITIONAL_COST_DERIVATIONS.json)

## 两层常规轮询的通用计数

R57 的 H 原 `106+8m` 带有 L 在 W 之后退出的条件。若 H 已观察 L 退出，但 O 仍有一个活跃成员，下一轮会再次做进程等待和 `GetExitCodeProcess`，并因 O 非空再次进入轮询等待。对冻结 H `monitor` 的三轮内存投影给 L 退出码 1、O 活跃数依序 `1,1,0`，两路每轮各有 1 字节待取。实际 Python 分派计数为 `9,9,8`，共 26 次，`GetExitCodeProcess` 进入 3 次。这个反例刻画源函数费用，未实测 Windows 的成员时序。于是对已通过创建阶段且共进入 `m` 个完整或部分轮次，可按每轮至多 9 次加整段至多 1 次 `TerminateJobObject`，得到通用监控分量上界 `9m+1`。若结束时已确认退出且 O 清空，加原进入监控前 32 次与上表一般末轮 76 次，具名同轨迹上界为 `109+9m`。其费用覆盖明示 Native 包装，另计时钟、文件 I/O、ROOT 及未确认退出的分支。 [H 原轮询及退出观察](D:/毕业设计/auth-lifecycle/scripts/run_r53_local_main_host.py:777) · [R57 原 8m 的正常前提](D:/毕业设计/research_g2_dsat_implementation/2026-11-17_r57/sources/CONDITIONAL_COST_DERIVATIONS.json)

R55 的 L 从自身身份检查至恢复 W 并关闭主线程柄共有 30 次明示调用。身份与归属 5、建 I 2、三组管道各 2、属性表查询/初始化/更新和创建 W 共 4、W 身份 3、归属设置与查询 2、三个多余端点和属性表关闭 4、写/关闭引导管道及恢复/关闭线程 4。确认 W 退出前至多 `5p+1`，其中每轮两路各至多 Peek/Read、一次等待，最终一次 ExitCode。加末轮与关闭后为 `103+5p`。W 的 `read_bootstrap` 再计 7 次明示 Native 调用，合计 `110+5p`。按 R52 冻结候选 `p≤320`，得到 **1,710**，在所列 4,096 候选内有 **2,386** 次该单位的空间。结果使 R55 组合具名分配可以继续审查。`4096` 目前是候选，`launcher` 与 `worker` 各自实际上限仍待批准。表中没有将全部真实 Win32、隐式启动或所有失败路径计入这 1,710。 [R55 L 的实际创建和轮询](D:/毕业设计/auth-lifecycle/tests/test_r51_driver_main_fault_contract.py:1239) · [W 的引导 Native 入口](D:/毕业设计/auth-lifecycle/tests/test_r51_driver_main_fault_contract.py:1130) · [R55 两角色分配门](D:/毕业设计/auth-lifecycle/tests/test_r51_driver_main_fault_contract.py:368) · [R52 原候选](D:/毕业设计/research_g2_dsat_implementation/2026-11-17_r52/R52_MINIMAL_RESOURCE_BUDGET.json)

## 完整故障范围中的接线选择

维持原读者时，H 仍独占 L 的两路、L 仍独占 W 的两路。将四路读取发起前计入本次请求账，分别留存实际返回、持久前缀与终点。H 的异常分支应在关柄前收流，L 的末轮应使用明确的 25 秒读取门，停止与关闭各用本地硬截止。ROOT 观察 H 的外侧两路和保管对象，并验证四份流见证与同一出生、退出和实际资源的绑定。若承诺还包括 H/L 可在读返回至持久化之间突然终止，独占读者仍可在这段中丢失已消耗原文。R47 已知的前缀写法同样有该时段。 [R56 原 raw 写入顺序](D:/毕业设计/auth-lifecycle/scripts/run_r53_local_main_host.py:929) · [R55 原 raw 写入顺序](D:/毕业设计/auth-lifecycle/tests/test_r51_driver_main_fault_contract.py:1386) · [已有读端迟接管证明](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_EXTERNAL_CAPTURE_AND_R47_BASELINE.md)

若正式合同要求覆盖原读者突然退出，可以继续审查成熟的标准输出定向文件方案。冻结 R55 的 `GetFileType==3` 仅用于 W 的 stdin 引导。W 的 stdout 在源中只写摘要，H/L 的业务验收通过固定 JSON。四个 stdout/stderr 对象可以在各自生产者出生前绑定，stdin 保留原管道。该方案也有确定的接线冲突。H/L 都先要求自己的输出根不存在，之后创建。H 的 `Evidence.write_once` 与 L 的 `OwnedStore.emit` 又以 `xb` 创建原四个 raw 文件。从 ROOT 一开始在原路径预开文件会与这些门冲突；用实际同物的既有生产者写柄时，须由对应的已拥有目录阶段建对象，并改为外部独立观测同句柄最终长度、同步和关尾。事后读到 `≤65,536` 无法支持事前写入上界，仍须证明所有可能写入者（含解释器异常输出）的全域来源与上限。文件方案当前只通过了源级业务读依赖检查。 [R55 固定 stdin 门及摘要](D:/毕业设计/auth-lifecycle/tests/test_r51_driver_main_fault_contract.py:1130) · [H 原 namespace 起点](D:/毕业设计/auth-lifecycle/scripts/run_r53_local_main_host.py:899) · [L 原 namespace 起点](D:/毕业设计/auth-lifecycle/tests/test_r51_driver_main_fault_contract.py:1328) · [H 原独占创建](D:/毕业设计/auth-lifecycle/scripts/run_r53_local_main_host.py:453) · [L 原独占创建](D:/毕业设计/auth-lifecycle/tests/test_r51_driver_main_fault_contract.py:1219)

### 按冻结故障合同确定优先接线

R57 的 F13 明列流故障证据为 `complete accepted bytes or unknown`，同时仍要求两路分别有原生错误和归属。F14 要求 ROOT 独立取得 H 的最后见证或文件前缀并核进程死亡，未确认的尾部保持未知。F18 允许 Writer 本身故障使证据不完备，F19 要求按实际观察缺项登记未知。R52 要求保留空、部分和错误证据，看到失败同步后的正文仍须报持久化未知。由这些原条款可选**保留 H/L 两层单读者**作为最小准入路线。此选择保留完整故障域，按已有合同为每条运行事实保留明确的完整性状态。对正常路径、20 个具名注入及有条件完整读取的故障路径，实际可取得的字节仍须保真，`UNKNOWN` 只适用于有证据表明缺少终点、接收或确认义务的部分。它不能充抵预先少留的额度。 [R57 F13–F14](D:/毕业设计/research_g2_dsat_implementation/2026-11-17_r57/R57_EVIDENCE_CAPACITY_CERTIFICATE.json:876) · [R57 F18–F19](D:/毕业设计/research_g2_dsat_implementation/2026-11-17_r57/R57_EVIDENCE_CAPACITY_CERTIFICATE.json:936) · [R52 原收尾范围](D:/毕业设计/research_g2_dsat_implementation/2026-11-17_r52/R52_OUTPUT_AND_CLEANUP_CONTRACT.json:56)

| 分支 | 真正应保留的最小证据 |
|---|---|
| 正常 W/L 或预期测试异常，守护和存储正常 | 各流已发请求、已取原字节、明确终点、写回完成和已知退出。20 个变体另外按独立 Oracle 验收 |
| L/W 异常结束，H/L 原读者可工作 | 保留首个失败，确认对端及管道所有权，在读端关闭前执行有额度的末轮。读取成功后确认实际原文和终点 |
| 已知原读者骤停、在途请求或关闭状态不确定 | ROOT 证明实际退出或待退出、保全最后可确认的已持久前缀，分别记录两个未知量，已读未落盘的正文和还有多少未读。无证据时维持未知 |
| ROOT 自身或持久化观察失败 | 独立留存已获证的事实，证据完整性不得通过，停止加入未经观察的 PASS 或清理断言 |

由此可固定下一项工程责任。在相同程序和输出名下，保留各创建者的独占读端，显式列出 R55 在 20／25／30 秒的工作、收集、终结调用以及 H 对应时窗，在两处异常回收中先保流而后关柄，绑定 ROOT 对两层持久前缀的独立读证。申请前仍需核清同一票据下各候选额度及实际来源的可满足性。直存方案留作更强的断电或已消费原文强保全合同需要时的独立比较。 [H 原停止责任](D:/毕业设计/research_g2_dsat_implementation/2026-11-17_r57/R57_STOP_AND_EXIT_PROOF.json) · [R56 后续权源](D:/毕业设计/research_g2_dsat_implementation/2026-11-17_r56/R56_NEXT_AUTHORIZATION_REQUEST.json)

`R56_R55_TERMINAL_RESERVE_AND_R47_COMPONENT_BOUNDARY_VERIFIED`。原历史 28/54、CC02 恢复、Job 资格、R56/R55 动态运行和整个 2 MiB 证书继续按各自证据等级登记。本轮源内替身的实际 Win32 调用和正式进程启动均为 0。 [已有四流接口及请求费用](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_ROOT_ORACLE_AND_TERMINAL_ADMISSION.md)
