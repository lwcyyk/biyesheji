# R56 ROOT 引导封包、底层读取与前置预算

R56 的后绑定摘要入口可以复用现成的 Windows 继承句柄和挂起启动能力。已有 R55 引导适合作为身份核验基线。它的长度前缀在整帧后不检查终点，Python 缓冲读取还会提前取更多字节。新入口若承诺完整、固定的 64 字节消息，须在 ROOT 创建 H 时绑定有权写端，并独立确认读取请求、精确长度和终点。R56 现有 `Native.call` 的预算构造晚于票据交接，直接调用它还会遇到新的顺序环。以下冻结可复核的工程边界。 [原直接启动因果环](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_ROOT_TICKET_BIRTH_CAUSALITY.md)

## 已有启动器的复用范围

| 当前来源 | 可以复用的能力 | 对 R56 的剩余责任 |
|---|---|---|
| R47 Supervisor | 独立外层创建、持有 Job、确定 EOF 和基础记账 | 输入为 `NUL`，子命令及一槽 Job 与 R56 需求冲突。该冻结构建不提供 ROOT→H 真正写端 |
| R55 L→W | 明确三项句柄继承，核实际 stdin 句柄和管道类型，按已知身份在恢复 W 前以 `WriteFile` 交付 | 当前 `read_bootstrap` 只验指定帧正文。前置费用与无剩余正文须另行核定 |
| R62 P→H_s | 明确三项继承、取得真实出生身份并从实际父端传递 BOOTSTRAP。外侧私有 R 有三个活动槽 | 固定运行本文件的 `H_s`，具有独立的来源／运行合同。可复用原语与顺序，无法直接充当 R56 启动器 |

各组合都要沿现有来源和批准规则绑定同一实际 ROOT、真实 H 对象、票据及前置资源。仅以句柄值、`GetFileType==3` 或命名管道报告的连接 PID 无法证实哪个进程实际持有写能力。既有普通对照已核连接打开者可能与后续真正写者不同。 [R47 标准输入](D:/毕业设计/auth-lifecycle/scripts/run_dsat_poison28_supervisor.py:780) · [R55 句柄白名单](D:/毕业设计/auth-lifecycle/tests/test_r51_driver_main_fault_contract.py:1239) · [R62 角色创建](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:803) · [已有打开者与写者对照](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_LOCAL_OVERLAPPED_EVIDENCE_COMPLETION_AND_PEER_ID.md)

## 原 R55 的复核与显式读取费用

提取冻结 `read_bootstrap` 的完整函数。输入身份、策略、scope 和 nonce 保持一致，使用普通 `BufferedReader` 和只记录请求的内存 `RawIOBase`，把实际 Win32 和继承接口替换为固定成功响应。原函数接受 256 字节合法引导帧，也接受原帧后再加一个 `!` 的 257 字节输入。两次都只在底层观察到一次 **8,192 字节**请求。该对照说明原 R55 接受完整的指定帧，未提供整管道只有这一帧的判据。其现有 sender 的正常路径确实完整写一次并在恢复前关闭；接收端不能单凭其原检查把发送者正常路径推广到全部失败或意外写端。 [原 R55 读取](D:/毕业设计/auth-lifecycle/tests/test_r51_driver_main_fault_contract.py:1130) · [原 R55 发送与恢复顺序](D:/毕业设计/auth-lifecycle/tests/test_r51_driver_main_fault_contract.py:1347)

另在 R56 固定的 CPython 3.12.14 解释器（SHA-256 `50f885251e42eb8cd1fbf5d4fbcc01efdbe8b9f4d4379e16664d4d0f3d4a9869`）以原隔离参数执行纯内存 `RawIOBase` 对照。非终端 stdin 的实际对象链为 `TextIOWrapper→BufferedReader→FileIO`，缺省 buffer 为 8,192。此处仅运行普通解释器诊断输入，未导入 H、L、W 或调用其 Windows 接口。 [已经封存的解释器与参数](D:/毕业设计/research_g2_dsat_implementation/2026-11-17_r56/R56_COMMAND_AND_MASTER_TEMPLATE.json)

| 输入 | 应用层动作 | 原始读取请求（字节） | 终结结果 |
|---|---|---:|---|
| 64 字节，随后终结 | BufferedReader 读 64，再读 1 | 8,192 + 8,192 = 16,384 | 第二次调用读取终结 |
| 65 字节，其中最后 1 字节额外 | 同上 | 8,192 | 多余字节从缓冲返回 |
| 上述任一输入 | 无缓冲读取 64，再读 1 | 64 + 1 = 65 | 分别得到终结或额外 1 字节 |

因此 65 字节预留只对应两次经过实际计量的无缓冲请求且无短读重试。按同一个具名输入和终点语义，带缓冲路线最多比该时序多请求 **16,319** 字节，并有实际预取的字节保全责任。该差是标准 I/O 选择的工程差，不支持新机制创新。若根本款使用本地 Windows 原生 `ReadFile`，在完整 64 后须核真正常终结（具名读端 Win32 109 或已证等价映射）。暂空、其它错误、过期和消息后缀均进入对应的失败状态。对短读或未返回请求分别保留真实前缀、已发请求和未知，不能重发并用第二次成功覆盖原记录。整票原文仍用实际最终摘要验证。 [原 R56 整票校验](D:/毕业设计/auth-lifecycle/scripts/run_r53_local_main_host.py:283) · [既有 EOF 边界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_ROOT_ORACLE_AND_TERMINAL_ADMISSION.md)

## `Native.call` 的前置预算环

R56 在 `admit` 读完并验证整张票据后，才把 `_ticket` 和 `host_limits` 交给 `run`。`HostBudget` 用 `_ticket.outer_start_monotonic` 构造工作、读及硬截止，`Native.call` 要先使用该预算检查时钟与限额才能真的分派 `ReadFile`。若新增的摘要读取直接调用同一个 `Native.call`，前置关系就是 `摘要 → admit → _ticket → HostBudget → Native.ReadFile → 摘要`。把 ROOT 的运行批准布尔值写入未核票据、延后扣费或沿用后续时钟起点都无法解决前置责任。现有 H 的时间与 I/O 账能接收并保留此前已经真实登记的费用，H 的正式预算仍应复用原 `_ticket`。 [H 原 admit 收束](D:/毕业设计/auth-lifecycle/scripts/run_r53_local_main_host.py:310) · [原 HostBudget 初始化](D:/毕业设计/auth-lifecycle/scripts/run_r53_local_main_host.py:394) · [Native.call 前置守卫](D:/毕业设计/auth-lifecycle/scripts/run_r53_local_main_host.py:593) · [run 建立正式预算时点](D:/毕业设计/auth-lifecycle/scripts/run_r53_local_main_host.py:882)

可审最小顺序由外部 ROOT 在既有纪元内负责前置额度与授权。每次出生前，确定实际继承读端和唯一 ROOT 写端，按已锁定固定上限独立记账。ROOT 持保留柄核完真实 H 身份，发布一次票据正文，发一次摘要并观察实际完成及写端关闭，再恢复 H。H 在原 `admit` 前以独立受控、无缓冲固定读取入口取得摘要和终点，登记该阶段费用与所有权；随后进入原整票核验和正式预算。`GetFileType`、读端实际继承及 CRT/原生关闭责任需放在同一次来源证书。H 用自己的时间报告只能补充，实际 ROOT 截止与停机仍要在 H 外覆盖这整个区间。截止和失败后的费用不因正式预算尚未建立而作零处理。 [前一轮的外部时窗](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_ROOT_TICKET_BIRTH_CAUSALITY.md)

仍没有适用于正式运行的同步写入上界。归档的 Microsoft 文档明确 `CreatePipe` 的 `nSize` 是提示，缓冲饱和时同步 `WriteFile` 要等待读者。如果它等待 H 清空管道，而 H 仍被挂起，就无法依靠 H 的后续读取解决截止。已有普通 65,536 字节同步写样本证明先有待接收字节仍可能迟迟没有写回值。该样本不能推出这个 64 字节消息实际会阻塞。正式可审接口须补其真实可用容量和独立调度／观察条件，或使用已经实测原语的原生取消与实际完成观察。原生取消成功也只证明请求受理，最后实际返回及接收前缀须分别核定。恢复唯一 H 以完成阻塞写会改变先发布、再恢复的原时序，需要独立重新证明。 [Microsoft CreatePipe 缓冲提示及同步阻塞](D:/毕业设计/research_g2_dsat_implementation/2026-11-17_r57/sources/official/W15.txt:38) · [原同步写实物对照](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_W_INDEPENDENT_ENDPOINT_BIRTH_AND_ACK_CUTOFF.md) · [已有异步完成与失败回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_LOCAL_OVERLAPPED_EVIDENCE_COMPLETION_AND_PEER_ID.md)

## 当前准入

`R56_POST_BIRTH_BOOTSTRAP_FRAME_AND_PREBUDGET_GAPS_VERIFIED`。最快的可核下一项是与具名 ROOT 一起选择同一真实前置传输与停止观察，证明这次 64 字节的已授权交接在 H 恢复前确实完成或可靠拒绝。以 65 字节无缓冲读作为具名规划。H 原整票文件读取本身另用默认 2 MiB cap，单次请求上界是 2,097,153 字节。因此两段请求规划上界为 2,097,218 字节，ROOT 写票据、物理来源、句柄、发布、多阶段失败与四个待收尾内部流均另外计算。普通组件证据属于解释器和原接口验证，目前尚无获准具名 ROOT、R56 新源码或执行。三类正式任务和原回归继续 `NOT_RUN`。 [R56 原 `bounded_read`](D:/毕业设计/auth-lifecycle/scripts/run_r53_local_main_host.py:151) · [四路收尾规划](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_TERMINAL_OWNER_AND_NATIVE_RESERVE.md)
