# R56 定向回归的实际批次、独立 Oracle 与输出费用

**原 14 个模板的 20 个变体构成一套 `R52-14x20`，由一个 W 进程顺序执行。** H 的现有收集器读取四份状态文件并核对版本、范围和 PASS 摘要。用户要求的独立 Oracle 还须核真实控制流见证、逐变体原始文件和资源观察。另经原源码内存投影，H 的 `drain` 对暂空和 Win32 109 都返回 `False`。这说明正式验收需为 EOF 和最后写端提供独立证据。没有运行 H、L、W 或任何变体。 [当前任务 E 合同](<C:/Users/a1887/.codex/attachments/3d3e6ecc-df84-4e7b-aa61-76dec92701c9/pasted-text-1.txt:415>) · [原 H 收集及四份文件](D:/毕业设计/auth-lifecycle/scripts/run_r53_local_main_host.py:818)

## 1. 源与测试作用域

本轮对 R41 Runner、R51 Driver、R55 Validator、R56 H 和 R47 Supervisor 的当前文件逐一核完整 SHA，均与各自真实最新封存一致。R56 的 `VALIDATOR_SHA` 指向 R55，而非前一次 R53 Validator。R47 Supervisor 当前 `DRIVER_SHA` 仍 pin 作 `28e9ccf…` 的 R51 修改前版本；当前 Driver 实际是 `d578403…`。R56 引用 R47 源的 SHA 只提供该输入的冻结来源，不能作为 R47 已能启动当前 Driver 的证据。两份原固定运行目录 `2026-11-17_r54/host_runs/local_main_001` 与 `2026-11-17_r52/verification_runs/main_fault_001` 当前均不存在。未创建目录或任何正式 fixture。 [R41 真实源锁](D:/毕业设计/research_g2_dsat_implementation/2026-11-14_r41/SOURCE_LOCK.json) · [R51 新旧 Driver](D:/毕业设计/research_g2_dsat_implementation/2026-11-17_r51/SOURCE_LOCK.json) · [R55 Validator 当前版本](D:/毕业设计/research_g2_dsat_implementation/2026-11-17_r55/R55_FINAL_SOURCE_LOCK.json) · [R56 真实 H 与下层](D:/毕业设计/research_g2_dsat_implementation/2026-11-17_r56/SOURCE_LOCK.json) · [R47 Driver 原 pin](D:/毕业设计/auth-lifecycle/scripts/run_dsat_poison28_supervisor.py:25)

AST 核 R55 `CASE_VARIANTS`、R56 `EXPECTED_VARIANTS`、R56 旧兼容矩阵和 R53 旧注入实施矩阵。四者同一顺序、同一 **20** 个独立 variant ID。实际 R55 源的 `run_worker` 在确认有授权范围后进入一条两层循环，由 14 个实际测试函数调用各自的 1 至 3 个变体。完整通过门要求 `len(results)==20`、实际 `faults==37`、实际 `callbacks==66`。对这个具名范围，一套候选 H/L/W 成功链中 L 只启动一个负责顺序 20 变体的 W。原 `max_launches=1`、`future_suite_runs=1`、自动重跑 0 所限制的是各自这套完整动作，未形成对任何实物的一次批准。原 R51 Driver 的 28 项和 54 内部变体继续独立。虽然本套是围绕同一 `main` 注入故障，前述历史项仍需各自单独验收。两案 CC02、R62 独立单次 Job 也不计入这 20。 [H 的真实范围和单次门](D:/毕业设计/auth-lifecycle/scripts/run_r53_local_main_host.py:227) · [W 的 20 变体和 37/66 验收](D:/毕业设计/auth-lifecycle/tests/test_r51_driver_main_fault_contract.py:1175) · [原两份矩阵之一](D:/毕业设计/research_g2_dsat_implementation/2026-11-17_r56/R56_TEST_COMPATIBILITY_MATRIX.json)

## 2. 独立 Oracle 的实际证据和 H 摘要边界

冻结 R55 的每个 `exercise` 在同一实际对象上运行真实 Driver.main 的受控组合，再调用 `independent_oracle(c)`。它核原字典 ERROR 和 formatter 的先后、实际异常身份与 type/args、原文件按序返回、完整文件内容、已成功返回的 write/flush/fsync/close、emitter 是否返出和已消费的费用。`LOCAL_RESULTS.json` 的每行 PASS 表达这一本地 Oracle 判定。它还输出 `CONTROL_FLOW_WITNESS.json` 中的原序列事件、描述符、各文件计费和已捕获行状态，以及 `LOCAL_RESOURCE_LEDGER.json` 中的真实运行前缀。外部要以这些文件作独立核验，须通过可信来源将其与该次输入和执行绑定。已读回原文的事实对当时的 fsync 返回没有证明力。 [原独立 Oracle](D:/毕业设计/auth-lifecycle/tests/test_r51_driver_main_fault_contract.py:943) · [原 `exercise` 外部证据字段](D:/毕业设计/auth-lifecycle/tests/test_r51_driver_main_fault_contract.py:1015) · [R52 既有独立观察要求](D:/毕业设计/research_g2_dsat_implementation/2026-11-17_r52/R52_INDEPENDENT_ORACLE_CONTRACT.json)

H 在 `collect_actual` 要求实际 L 退出 0 和已读 O 账 `active=0,total=2`，然后读取 `LOCAL_SCOPE.json`、`LOCAL_RESULTS.json`、`PROCESS_EXIT.json`、`CLEANUP_STATUS.json`。它核实际身份、政策 SHA、W 的退出记录与清理标记。静态读取字段显示，对结果顶层用 `Driver_SHA256`、`variant_ids`、`variants`、`passed`、`original28_and54`。对单行只比 `variant_id` 与 `status`。H 在这里不重新读取控制流见证、资源账或每变体文件以作独立重算。因此 `LOCAL_EXPECTATIONS_OBSERVED` 可证这一次实际检查过哪些事实，完整独立验收还须绑定可信 W 证据、独立物理读取以及真实 ROOT 的时点/句柄。这里没有假定 R55 会实际生成假的摘要。 [H 收集器真实读表](D:/毕业设计/auth-lifecycle/scripts/run_r53_local_main_host.py:818) · [原 H 证据和关闭范围](D:/毕业设计/research_g2_dsat_implementation/2026-11-17_r56/R56_EVIDENCE_OUTPUT_CONTRACT.json)

对外层管道另提取冻结 `Native.drain`，只给内存中同一个 `available=0` 以及两种 `PeekNamedPipe` 回值。成功且暂空（替身仍有写端）与失败且 109（替身 EOF）均不新增 raw、都返回 `False`，使收集循环停止本次 drain。其它错误 5 则报 `PIPE_OBSERVATION_FAILED`。内存测试实际 Win32 调用为零，未写文件。若后来正式证明所有写者均已归属、最后写柄都实际关闭且能独立验证稳定零量，才能把该源的终结独立认作完成。当前 `False` 语义本身无法承担这项证明。 [实际 drain 定义](D:/毕业设计/auth-lifecycle/scripts/run_r53_local_main_host.py:665) · [已有写端保持与 EOF 的普通对照](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G2_PARSER_AND_TERMINAL_BOUNDARY.json)

后继独立 Oracle 应为每个实际变体保留原 ID、真实作用域、是否实际进入、所选错误与原序号及真实异常身份来源、真实输出和原操作返回、程序级提交确认、已确定退出与清理。缺少 trace 或外部真实源时，按原异常/输出/进程职责保留已证部分和 UNKNOWN／未运行，不能从 H 相同的摘要字段重新构造整个历史。独立 Oracle 与 H／W 的实际运行许可目前分别待核。本轮只交付证据输入和可核来源分析。 [R56 的独立权源状态](D:/毕业设计/research_g2_dsat_implementation/2026-11-17_r56/R56_NEXT_AUTHORIZATION_REQUEST.json)

## 3. 通过命名 Oracle 时的更紧实体表

从冻结 `independent_oracle` 提取实际 `all_names/names` 的两条 AST，不调用工作者。对 14 模板及全部 20 实例求实际要求存在的被测文件数。每变体原 cap 表包含 8 个允许文件，但许多具名成功 Oracle 覆盖的故障情形只允许其中一部分出现。T06 的 `RESULTS.json` 与 T09 的 `STATE_WITNESS.json` 必须是空文件。T07 与 T08 的 fsync 拒绝路径可已写完整正文，因此仍保留对应文件预算。以下“通过”指预期故障语义被其 Oracle 证实，于本轮仅为静态形状。 [原源直接判定文件与输出状态](D:/毕业设计/auth-lifecycle/tests/test_r51_driver_main_fault_contract.py:961) · [旧文件 cap](D:/毕业设计/auth-lifecycle/tests/test_r51_driver_main_fault_contract.py:42)

| 模板 | 变体数 | 合格下每变体被测文件数 | 每变体被测持久正文上界（字节） |
|---|---:|---:|---:|
| T01 | 1 | 8 | 36,864 |
| T02、T04、T13 | 各 1 | 5 | 26,624 |
| T03、T05 | 各 2 | 5 | 26,624 |
| T06 | 1 | 8，含空 RESULTS | 28,672 |
| T07 | 1 | 8 | 36,864 |
| T08 | 1 | 4 | 22,528 |
| T09 | 1 | 6，含空 STATE_WITNESS | 26,624 |
| T10、T11 | 各 3 | 0 | 0 |
| T12 | 1 | 0 | 0 |
| T14 | 1 | 7 | 24,576 |

整个 20 变体共 **76** 个被测文件。只在全部预期的源边界可认证、这些对象按其现有名字和持有状态保全、另无其它写入和留存副本的条件下，共存正文为至多 **362,496 字节**。这比把 8 项 cap 无条件乘 20 的 **737,280** 少 **374,784**。另保留旧九份套件 cap 合计 **557,056**，具名小计 **919,552**。这些留存必须再支付 H、ROOT、原授权和其它实际物理证据。它不能给非合格工件、临时副本或全域异常形成上界。实际失败前已计的 payload/request 绝不按空结果退费。给所有要求存在的被测文件各一次有界全文加哨兵读，R2 可为此分项预留 **362,572 字节**，另计 metadata、真实文件身份、关闭与短读结果。 [原 R55 输出读回及实际扣费对应](D:/毕业设计/auth-lifecycle/tests/test_r51_driver_main_fault_contract.py:969)

当前 H 四份读回的文件 cap 合计 **65,536 字节**，每份再给一个哨兵是 **65,540**。若外部独立复核完整 `CONTROL_FLOW_WITNESS.json` 和 `LOCAL_RESOURCE_LEDGER.json`，对两份新实体再按 cap 加哨兵预留 **294,914**。若也独立读取上述 76 个被测文件，另有 **362,572**。同一条件下，两组补充共 **657,486**，加原 H 四份读回共 **723,026** 字节请求。H 已做的读可由真正独立可复审的同一次返回义务合法复用时，按实付且不重复计算。上述均为一轮纸面信用形状，重复读取、其它真实产物及终点仍需计。 [套件 cap](D:/毕业设计/auth-lifecycle/tests/test_r51_driver_main_fault_contract.py:48) · [H 原必须认证的四文件](D:/毕业设计/auth-lifecycle/scripts/run_r53_local_main_host.py:829)

## 4. 当前判定

`FROZEN_R56_R55_ONE_SUITE_14X20_ORACLE_AND_ARTIFACT_ACCOUNT_VERIFIED_STATICALLY`。本轮补齐独立 R2 预留、具名通过 R7 的可核缩减、Oracle 原真实身份和 EOF 缺项。仍需真实、独立 ROOT/G4，正式 native 和八资源与该套精确批准才能执行。下一项把已核的 76 文件、控制流及资源账回读与外部真实 EOF 的权限和资源纳入一次 H/L/W 的申请。不改变旧 28/54、Native 或 CC02 的独立范围。本轮实际运行计数均为零，当前两份审签仍待真实答复。 [R56 原实际权限待审](D:/毕业设计/research_g2_dsat_implementation/2026-11-17_r56/R56_NEXT_AUTHORIZATION_REQUEST.json) · [CC02 角色请求](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FORMAL_ROLE_BINDING_REQUEST_V1.md) · [直接 ABI 源码请求](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_DIRECT_ABI_SOURCE_AUTHORIZATION_REQUEST_V1.md)
