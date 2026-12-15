# CC02 两案预 Writer 恢复的外层监督与两文件实施申请

**状态 `DRAFT_PENDING_AUTHORITY_AND_SCOPE`。** 本申请限于 CASE_A、CASE_B 的正式恢复接线。工程范围、未来发布占位及验收责任已列定。真实 Grant、源批准、预算及一次性运行仍依各自权源。V3 的一次额度已经消费，历史读写与关闭证据用于证明可复用的 Windows 操作能力。主目标仍包含后续 Native、定向回归和独立验收。 [两文件既有边界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_TWO_FILE_STATIC_REVIEW.json) · [V3 实际证据](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SCOPED_WRITER_V3_ACTUAL_DECISION.md)

## 1. 提请审签的确切源码范围

| 层 | 路径与范围 | 提交时验收 |
|---|---|---|
| 原版 | `D:\毕业设计\auth-lifecycle\tests\test_job_membership_native_qualification.py`，72,802 字节，SHA-256 `bdfcd8a6ff0a66536aa6640aa588ed638e3174939c2c91ed5667ce65da2d3d73`。作为派生基线。 | 原文件无差异。保留其正常 Native 资格、门控和验收。 |
| 派生 P | 新建 `D:\毕业设计\auth-lifecycle\tests\test_cc02_pre_writer_recovery_driver.py`。只允许 `parser`、`admit`，以及至多一个只读交接辅助函数。限定场景先以传入的实际只读句柄完成 Policy 原字节读回；保留原长度及资源行数判断；如意外越过指定拒绝点，在 Approval 阶段前停止。 | 对同版本 AST 核对未授权区域、原 `main` 和 `entered_main`、原 `admit` 尾部以及行数拒绝分支。固定 D 运行时中的格式器选择见第 2 节。普通源读取逻辑不能代替早拒绝的显式交接。 |
| 可信监督者 S | 新建 `D:\毕业设计\auth-lifecycle\scripts\run_cc02_pre_writer_recovery.py`。在同一运行进程内承担每案的保管、受信发布、实际权限验收、阶段性批准、消费、挂起启动及独立收尾。只复用已有 Windows 保管、创建和同柄观察工具。 | 输出权限、句柄、时钟、来源、失败前缀和 R1–R8 的独立账。实际运行入口和最终源摘要另行验收。 |

派生 P 的发布位置候选为 `D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\CC02_EARLY_PRE_WRITER_V1\driver\test_cc02_pre_writer_recovery_driver.py`。只有经授权的发布阶段才在该目录排他创建一份与派生工程源逐字节相同的副本，单列发布、回读、ACL 和加载成本。实查该保护目录现只有原版驱动副本。目录和该旧文件各自均设保护 DACL，留存的 AppContainer SID 各得只读／执行范围。新文件的权限和实际启动期间的内容连续性均需实际验收。三个拟新增路径目前均无对象。 [准备目录及旧副本](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_EARLY_PREPARATION_RESULT.json) · [既有 AST 源码冻结](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_TWO_FILE_STATIC_REVIEW.json)

## 2. D 盘启动断点及限定修订

旧普通诊断运行已证实原版 `parser` 在首个 `add_argument` 处进入 `argparse.HelpFormatter`，因 `shutil` 缺失错误退出。今天只读复核了当前 `argparse.py`，SHA-256 `7cc582dcb3b76e2c957f78a3f74e9809d6c311d6aab7bcaa2c9954d0cbff5f30`，对应 `Lib` 中四个相关源码 `shutil.py`、`_compression.py`、`bz2.py`、`lzma.py` 仍无对象。只把原版驱动换到 D 盘路径会在保管交接和 Policy 读取前停止。旧的 12 项受控环境不含 `COLUMNS`、`LINES`。 [原实测失败](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_REDUCED_PACKAGE_PARSER_AND_SOURCE_BUDGET.json) · [冻结终端宽度环境](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_EARLY_RUNTIME_TOKEN_ACCESS_RETEST_RESULT.json)

拟用成熟 `ArgumentParser` 的 `formatter_class` 扩展口，只在派生驱动的指定 D 运行时启动形态下，让同一标准 `HelpFormatter` 取得显式宽度 **78**。静态链条完整。`add_argument` 调用 `_get_formatter()`，该方法只传入 `prog`。`HelpFormatter` 仅在 `width is None` 时导入 `shutil`。向构造器传正宽度跳过该依赖，仍执行相同的 `_format_args`、`_metavar_formatter` 及原参数注册。二者不读宽度。既有参数选项、类型、位置、选择、缩写规则、错误退出和通常解析函数保持原样。运行时路径在此仅选择诊断显示格式，无授权含义。非指定运行时走派生驱动的旧格式器选择。 [准备包 formatter](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_EARLY_PRE_WRITER_V1/runtime/Lib/argparse.py:164) · [旧参数注册触发点](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_EARLY_PRE_WRITER_V1/runtime/Lib/argparse.py:1493) · [原参数格式检验](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_EARLY_PRE_WRITER_V1/runtime/Lib/argparse.py:602)

若该受控启动使用管道 stdout，系统终端大小查询走默认回退 `(80,24)`，又无覆盖环境变量，则旧格式器也用 `80−2=78`。在同一 `prog`、locale 和原参数表条件下，其旧格式化分支一致。新选项的预期用法需另核，交互控制台、定制宽度及任意 locale 的输出字节不据此作同一性声明。实际 P 启动前还要验明解释器、参数、环境及其文件身份。这个纸面修订仅删除经核的 `shutil` 触发边，四个外部源不必因这条边加入早拒绝方案。旧后备导入路径上的已知四份正文共 **87,003 字节**，若各做一次完整加哨兵的独立核验，该分项为 **87,007 字节**。旧 33,134,657 字节逐案模型本来使用另一组样本编译量，不能直接从其扣掉该项。完整闭包、其他异常路径及完整 Native 的 `_ctypes` 责任仍独立核定。 [CPython 默认回退](<C:/Users/a1887/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/Lib/shutil.py:1404>) · [四份实际编译来源](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_SOURCE_READ_RECEIPT_BINDING_AND_COMPILER_PATHS.json) · [逐案原账](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_PER_ATTEMPT_RESOURCE_LEDGER.md)

## 3. S、受限子进程与真实 P 观察柄

| 责任 | 绑定与可核条件 |
|---|---|
| S 的候选主体 | 当前 Windows 普通账户 SID `S-1-5-21-3999791725-3004789629-844009965-1001`。本轮当前令牌 SID 与保护目录所有者核回一致。`authority`、`published` 均为已验保护 DACL、当前无条目。S 的候选角色为实际控制目录者的进程，须以冻结的宿主源、映像、令牌和正式职责确认绑定。授予人与真实研究者的决定原件仍各自验收。 |
| 保管写端 | 优先沿用已有留存 AppContainer 的无能力受限配置和 V3 受保护进程创建方法。每案只给受准原件的只读柄及新暂存文件的写柄和已核输出端点。S 证明实际写端、所有写句柄和进程均终结后再发布与 Commit。V3 `PAYLOAD` 写端仅为原合成用途，正式原件的复制及回读由新审签范围承担。 |
| P 候选 | 仍以已准备 D 盘 `runtime\python.exe` 为首选，SHA-256 `50f885251e42eb8cd1fbf5d4fbcc01efdbe8b9f4d4379e16664d4d0f3d4a9869`，指定派生源和两案早拒绝模式。实际使用留存受限 profile 时，按已证时序让写端与 P 串行，逐对象验明写端已消失、无残余写能力，P 仅继承批准的读柄及控制端点。相同 profile 只能在正式合同采纳该有限作用域，并验明实际 P 的对象权限与句柄独占后使用。若合同要求独立 SID，当前准备运行包及派生源码路径的 DACL 只为旧 SID 明示读／执行，另一 SID 须单列真实读取资格。不能从历史的临时双 profile 观测推出现存 DACL 授权。 |
| P 的观察柄 | S 挂起创建 P 后立即登记 `PROCESS_INFORMATION.hProcess` 和线程柄。恢复前用该进程柄核映像、PID、创建时刻、实际受限令牌及进程 DACL。实际读取、两路 EOF、等待完成、退出码及同柄 `GetProcessTimes` 分别判断。完成见证后释放本案句柄。P 的观察独立于 L/W Job 出生，因为两案的失败发生于 controller 前。无须向 P 交付 S 的进程句柄或 Job 复制能力。 |
| 解析前同对象证据 | S 用可核的发布对象只读柄绑定卷号、File ID、长度、SHA 和从零开读的状态，再通过明确继承列表交给 P。S 保有用于独立复核的同对象依据，避免用复制得到的共享文件指针干扰 P 读位。P 在已验继承的对象上二进制读取并关闭，S 核真实回证和回证 EOF、耐久保留同意记录后才给 `ALLOW_PARSE`，P 先验许可及其 EOF 后才解析。使用只读句柄做实际传输，不给 Approval 路径或其正文句柄。 |

保管权源、读取和发起分别来自不同阶段。R64 允许同一已有主体承担保管和启动，须核两项实际职责。ACL 和当前主体身份只能证明具名对象的访问条件。S 在 Commit 前保管、Commit 后核独立运行决定，消费再启动。任何阶段出现来源、撤销、时钟或实际所有权不明，保全已核前缀，按事实给 `INCOMPLETE` 或 `UNKNOWN`。已消费的槽不得补跑。保管和 P 分别核出生及退出，每案累计最多两个子进程，在新阶段出生前核前一阶段终结，S 自身另计。 [实际 V3 创建及同柄预核](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RETAINED_PROFILE_SCOPED_WRITER_V3_EXECUTION_SOURCE.py.txt:447) · [同柄等待及退出核验](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RETAINED_PROFILE_SCOPED_WRITER_V3_EXECUTION_SOURCE.py.txt:573) · [根、种子 ID 及 DACL](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_GRANT_SOURCE_READINESS.md) · [R64 真实责任](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r64/R64_CC02_BOOTSTRAP_GRANT_DRAFT.md:19)

派生助手的有限读取可复用已实证的标准库模式。通过 `msvcrt.open_osfhandle` 将实际继承柄转为只读二进制描述符，再用无缓冲文件流读取。在该转换成功处转移所有权，按同一所有权链关闭，避免重复关闭原 HANDLE。对两份定长原件的单次正文请求至多 8 字节，返回必须恰为 7 字节并与本案预期摘要一致。短读或多读保持失败，关闭与端点 EOF 单独验收。早拒绝 P 的文件身份由 S 的实际传入句柄和可信派生路径证明。需要原生身份、令牌或 DACL 的检查仍在 S，P 无需为此引入 `_ctypes`。旧合成写端、读端及普通准备解释器各已有该库接口或导入证据。真实派生 P 加载和完整协议仍需本案逐项验证。 [两案历史合成读写实现](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_CC02_TWO_FIXTURES_COMPOSED_HANDOFF.json) · [实际同对象交付](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_CC02_READ_HANDLE_HANDOFF.json) · [准备解释器普通 `msvcrt` 对照](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_REDUCED_PACKAGE_PARSER_AND_SOURCE_BUDGET.json)

## 4. 独立验收与生效条件

- **两案的验收门。** 分别绑定两份已封存种子、两个独立 Attempt、不同 Policy 原文、实际发布对象和各自 P。实际拒绝须为原 `RESOURCE_LIMIT_NOT_APPROVED`，Policy 原件可逐字节独立恢复，Approval 始终 `UNREAD`，Writer 和 Job 未进入。完整 stderr、各读端 EOF、实际 P 退出和指定时限分别验收。有 Commit 且 P 见证不完整时只通过保管层事实。 [两案对象与原字段](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_EARLY_ATTEMPT_REVIEW.md)
- **时间及资源。** 优先按同一 S 连续在场核每案两阶段，等待独立批准不能省略。先记录保管、真实等待、启动及收尾的时点与费用，阶段时钟和整案时钟分别验收。沿用 `M≤4096`，在已计条件 `3880` 外每案实际批准原件、定位、封装等至多 `216` 字节；尚无合格的正式权源输入与完整计费。R2 的早期样本模型为每案 33,134,657 字节、具名余量 419,775，派生源、权限、实际加载、错误和清理等均按正式路径另核。全局 2 MiB 上限与 R1–R8 的各自未批准状态继续受原合同约束。 [M 精确条件](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_EARLY_SCOPE_RECONSTRUCTION.md) · [S 连续及等待边界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SUPERVISOR_APPROVAL_BOUNDARY.md)
- **审批的依赖。** 在同一份正式请求中分别冻结 S 的目录职责及既定两文件范围、具体受限 P 方案、受信启动期间的实际来源、两份待用 Policy 权限和费用。正式 Grant 及代码修改须有相应真实决定，实施后再锁实际源和保护副本。两案运行须分别核实际 Commit 后的独立启动批准、已获 R1–R8 和完整失败合同。当前没有经批准的新增工程文件、正式 Grant、执行 argv 或活动 P，两个正式案、Native 和定向回归均 `NOT_RUN`。 [集中审批包](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/HUMAN_APPROVAL_BUNDLE.json) · [原静态所需批准](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_TWO_FILE_STATIC_REVIEW.json)

下一项核清真实批准发布端及持久原件，决定该范围能否同时承担每案的保管用途、目录职责和独立执行三项证据，并按实际记录验证 216 字节余量。只有完成这项绑定，才将本申请转为带实际来源的正式审签材料。本轮仅作静态核验及申请冻结，未编写候选代码、修改 ACL、读取实际种子或启动任何目标。
