# R62 截止后的外部收流与 R47 基线验收

外层监督需要在实际出生前掌握要回收的原始流。只观察 P 的父级标准流，无法补出在 R62 内部管道已被消费、尚未持久留存的字节。已有 R47 收集器的 Job 限额与四角色场景冲突。它的管道读取和见证写入之间也有实际源码可复核的截止缺口。以下给出原源码内存对照和同口径的容量替换账。 [R62 的 20 秒管道时限与停止验收](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_STOP_DISPATCH_WITNESS_AND_RESERVE.md)

## 1. 外层要核对的实际流和接收者

被冻结的 R62 有九个内部读端。三个把控制传向 H_s、L_s、W_s，三个把 stdout 协议传回各自父进程，另三个传各子的 stderr。P 的实际父级标准流额外两路，单列为 S 要从 P 出生时控制的 stdout、stderr。控制流中发送者持有的原字节或写入记录可核已发前缀。若要证实接收与解析，还须绑定对应角色和其真正入场。接收 P 的两个外层标准流只能回收其中实际到达的输出。H_s、L_s、W_s 的独立原文目前主要经父级 `Bus.reader` 和失败前缀传播，角色私有文件或管道中尚未递交的字节不会由 P 的标准流自动镜像。 [P 的两个内部读者](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1153) · [子角色 up、down 和 down.err](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:884) · [W stderr 已有首块反例](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_W_SOURCE_EOF_FIRST_CAPTURE_AND_BUDGET.md)

### 迟接管能证明的范围

冻结 R62 的 `ReadFile` 正量返回后，原生包装还要利用 `observe` 捕获正文 Hex、登记回值并写 Witness。只有 `Native.bytes_read` 完整返回以后，Bus 才能向共享 raw 缓冲登记正文。若包装后续未完成，已被管道消费的原字节可能只在本进程内存或其有限诊断前缀。原始管道的读端副本仍消费同一个有序字节流。把 S 和 P 同时放到该流上读会分摊字节。两个具名纸面轨迹中，P 分别消费一个不同首字节，随后只留下相同的管道余部和 EOF。S 在之后接管时得到相同余部，无法独立还原原始首字节。即使能预先取得副本，也不等于拥有队列的历史。 [原正量返回、日志与捕获顺序](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:658) · [原 `Native.call` 回调及见证](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:560) · [Windows 管道读写语义](https://learn.microsoft.com/en-us/windows/win32/ipc/anonymous-pipe-operations)

因此可审的一次独占交接至少包括三个真实事实。第一，交接前已消费的全部前缀已按同一流完整确认，含实际在途读返回并消费的字节。第二，旧读者已退出读取责任且无在途请求，S 的有效读柄在失去最后一个旧读柄前已被绑定。同一个进程退出或只见 109 均不足以推出这些前提。第三，S 取得余部、真实 EOF 和完整的发布回证，且写端和实际进程终结已分别核对。第一个条件证不出时，冻结路线只支持余部保全或前缀未知。另一可审路线是由具有真实授权的独立接收者从出生起掌握原文，同时给既有协议提供相容输入；标准直连、独占或转发各自的费用需付。尚未形成可覆盖整个用户要求的真实接线。 [普通 EOF 与真实终结独立观察](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G2_PARSER_AND_TERMINAL_BOUNDARY.json) · [在途取消仍有接收前缀](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_LOCAL_OVERLAPPED_EVIDENCE_COMPLETION_AND_PEER_ID.md)

## 2. R47 原样复用的两处实际合同冲突

已核 R47 监督器 `D:\毕业设计\auth-lifecycle\scripts\run_dsat_poison28_supervisor.py` 当前 SHA-256 `2bb2c5daeca2b668f756978aa93f1d1cccad909a40c79e3836677a266bbc2777`，与原 R47 来源锁一致。原验证器只接收 `active_process_limit=1`、禁止 breakaway 的配置；创建仅有一个根子进程，并把它在出生时纳入一个私有 Job。若把 R62 的 P 当作这个子进程，P 和第一个 H_s 就已需要两个同时槽。R62 的创建旗标也没有要求离开原 Job。按原 Windows 继承及限额，这两个进程无法在该外部 Job 中按要求同时活跃。实际 Windows 的创建／归属失败形态及错误码仍须真实回证。即便另行批准改变上限，R47 创建的外层 Job 也要与原 R/O/I 分开计费。这个证据排除了把**整个未改 R47**作为现成的 R62 外层。 [原 R47 来源锁](D:/毕业设计/research_g2_dsat_implementation/2026-11-16_r47/SOURCE_LOCK.json) · [固定配置与实际读回](D:/毕业设计/auth-lifecycle/scripts/run_dsat_poison28_supervisor.py:682) · [创建时 Job 属性](D:/毕业设计/auth-lifecycle/scripts/run_dsat_poison28_supervisor.py:990) · [Job 的子进程与嵌套规则](https://learn.microsoft.com/en-us/windows/win32/procthread/nested-jobs)

R47 的 `drain` 检查 115 秒准入，然后 Peek，再按 `min(available, pipe_chunk_bytes)` 发读。准入与 ReadFile 之间没有第二次截止核查。原文 cap 是在读返回之后核，随后还要进入受同一 115 秒门限制的 `append`，才能写出完整 raw。独立内存投影复用原 `DeadlineController.admit`、`OutputController.drain/append/close_file`，只替换时钟、管道和持久流。四组均从已退出子进程的具名 pending 输出中获取两个模拟字节。 [R47 原细粒度前缀归纳](D:/毕业设计/research_g2_dsat_implementation/2026-11-16_r47/03_RAW_TO_DURABLE_WITNESS_PREFIX.md) · [R47 读取点](D:/毕业设计/auth-lifecycle/scripts/run_dsat_poison28_supervisor.py:900)

| 具名投影条件 | ReadFile 替身入点 | 已读／已持久正文 | 结果 |
|---|---:|---:|---|
| cap 2，时钟保持 114.900 s | 114.900 s | 2 / 2 字节 | 270 字节完整 Witness。 |
| cap 1，同一输入及时间 | 114.900 s | 2 / 0 字节 | `PIPE_OUTPUT_LIMIT`，保留已读长度和摘要，未写正文。 |
| cap 2，Peek 期间跨至 115.001 s | 115.001 s | 2 / 0 字节 | 新读实际进入替身，`append` 随后报 `SUPERVISOR_DEADLINE`。 |
| cap 2，ReadFile 返回时才跨至 115.001 s | 114.900 s | 2 / 0 字节 | 读由截止前下发，仍无法写 Witness。 |

三个失败组的已读正文摘要一致，`pending` 为 `RAW_READ_PREFIX/NOT_ATTEMPTED`，摘要不能充当失去的原字节。四组统一将时钟设置到 116 秒再试最终收据，均因原 `final=True` 仍使用 115 秒准入而拒绝，后续同一文件关闭可成功进入 120 秒门。两个时间窗本来已在 R47 纸面规格列明，本轮增加了实际冻结路径中的截止两侧读对照。所有返回值为内存替身，无 Windows 管道、目标进程或实际文件写入。 [原 R47 最后写与关闭范围](D:/毕业设计/research_g2_dsat_implementation/2026-11-16_r47/04_RECEIPT_COVERAGE_AND_TERMINAL_BOUNDARY.md) · [115 秒默认值](D:/毕业设计/auth-lifecycle/scripts/run_dsat_poison28_supervisor.py:666) · [120 秒关闭](D:/毕业设计/auth-lifecycle/scripts/run_dsat_poison28_supervisor.py:953)

## 3. 迟发 stderr 的双写和回读费用

采用旧 R62 的具名 `Q=32,U=0`、14 帧及晚 Receipt 故障账，并保持原 **765,099 字节**的外侧 stderr 样本量。该数是曾实测的普通终端形状，尚无完整 R62 故障域上界。旧条件账把它作为单写单存的原文。现在只替换这一分项，比较 R47 式管道收取后写 Base64 Witness。R47 单 chunk 上限 65,536，每行正量有原公式 `264+d(seq)+d(n)+4⌈n/3⌉`。2 字节投影实测的 270 与公式吻合。 [原 R47 逐行宽度](D:/毕业设计/research_g2_dsat_implementation/2026-11-16_r47/03_RAW_TO_DURABLE_WITNESS_PREFIX.md) · [原给定终端大小及 R2 支路](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_DEFAULT_C_LATE_RECEIPT_TERMINAL_AND_R2.json) · [原同形四角色预算](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_SINGLE_COPY_R6_R7_BUDGET.json)

至少 12 条正量行，Base64 字段体合计至少 `4⌈765099/3⌉=1,020,132` 字节，每行其它字段至少 266 字节。于是该流的 Witness 正文至少 **1,023,324 字节**。这已经忽略零量行、最终收据、额外认证、外层 I/O 费用和更小实际分块。异步断开、短读、EOF 超期与最后的实际文件同步分别核对。 [R47 chunk 和正量写入](D:/毕业设计/auth-lifecycle/scripts/run_dsat_poison28_supervisor.py:522)

| 新增或替代项 | 保留旧其余各项时的算式 | 对应裁决 |
|---|---:|---|
| R6 累计写入 | 管道生产者仍写 765,099，附加 Witness 最少 1,023,324。旧预留 2,053,351 替换后需至少 3,076,675 的规划空间。 | 超 2 MiB **979,523** 字节，关闭这套合并证书。 |
| R7 共存 | 只用新 Witness 替换旧原文存量，旧预留 `2,050,795−765,099+1,023,324=2,309,020`。 | 超 **211,868** 字节，尚未加原文解调副本。 |
| R2 读请求 | 若仍要完整独立复核物理留存，新增流读取至少 765,099，回读新产物至少 1,023,324 及同样一个哨兵。此前单文件含哨兵 765,100。 | 增至少 **1,023,324**；代入旧较紧余量 39,084，相差 **984,240**。 |

R6/R7 表中其它旧项目仍用条件证书的具名预留。这排除把 R47 双写直接塞进这份原条件规划。上述合计不能充作一条实际全 R62 运行的观测下界。若取消物理回读或换成直接单写，须明确如何维持所要求的实际持久化、独立观察、稳定对象和完整 EOF 等语义，并重算新形状。R2 即使在同一读者可用的情况下也要按各次请求预充，caps 和实际返回长度不混用。 [旧 R2 上限更新位置](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/EXECUTION_LOG.md:1288) · [标准直接文件和同物同步已有组件](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_W_STDERR_OBJECT_FINALIZATION_AND_CAPACITY.md)

## 4. P 两路直接输出的可审费用

适用于 P 自己的外层标准流。由受信 S 分别在 P 挂起出生前确定两个私有对象的权限、文件身份和写端。只把对应 stdout、stderr 的实际写柄交给 P，保留独立的源观察及对 P 的同一真实进程柄。沿用冻结 R62 的 P 参数规则，两个外层标准流绑定通过父进程启动信息提供。真实 P 启动、子角色继承白名单与关闭需要核实，防止 H/L/W 或其他进程保有这些写端。普通文件上的暂时零量只证明该时点读不到正文。完成时由外层先确认真实 P 退出及全部写端已结清，再核同物围栏、实际同步和保持同对象读回，按文件最终长度定义完成。 [P 的参数与角色分派](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1276) · [普通文件暂空与直接留存边界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_W_STDERR_OBJECT_FINALIZATION_AND_CAPACITY.md)

对实际两个稳定文件长度 `n_o,n_e`，只保留各一份原文的具名 R6/R7 正文账各为 `n_o+n_e`。每个同物执行一次有界的全长加一哨兵复核时，显式 R2 请求为 `n_o+n_e+2`，再计实物查询、独立观察、同步、关闭及必要的诊断与认证。短读、未终结或超域须按真实前缀和剩余额度定性。如果采用从出生起各留独立观察柄、写柄，并同时保留 P 创建返回的进程／线程柄的实现形状，出生切面至少有 **6 个**已列 S 句柄，stdin、运行时及其他见证对象另计。正文宽度上界须从 P 的真实生产路径建立；最终文件读回只能判断已写数据和失败，无法事前限制未经证明的 CRT 或其它写入。独立时限仍需真实边界，不用某一读取形状代替调度和同步上界。 [出处及已证普通组件](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_W_STDERR_OBJECT_FINALIZATION_AND_CAPACITY.md) · [R62 停止证据最后责任](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_STOP_DISPATCH_WITNESS_AND_RESERVE.md)

## 5. 裁决

`FROZEN_R47_AS_R62_OUTER_RUNNER_EXCLUDED`。已给出 R47 进程限额冲突、截止时已读／已保全差异及具名替代计费。已列 P 两路从出生起由外侧直接绑定的成熟单写条件。下一项对 R62 内部六条 stdout/stderr 原文链分别核定需要在出生前建立的独立观察，并把直收与协议相容性、实际终止权限、全部 R1–R8 放在同一具名路径验收。仅从外侧读取 P 已形成的产物无法覆盖尚未到达 P 的原文，故内部链继续为正式验收条件。角色审签 V1 仍无真实答复，正式 Job、两案恢复及回归均 `NOT_RUN`。工程和历史源均无修改。 [V1 角色审签](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FORMAL_ROLE_BINDING_REQUEST_V1.md) · [外层直接保持真实 P 进程对象的边界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_W_CREATOR_TO_P_OBSERVATION_CONTRACT.md)
