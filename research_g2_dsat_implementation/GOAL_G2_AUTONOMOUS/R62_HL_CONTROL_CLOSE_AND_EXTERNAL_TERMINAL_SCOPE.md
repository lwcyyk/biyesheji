# R62 的 H/L 控制写端、故障帧与外层终结范围

本轮把已具名的 W stdout EOF 先到轨迹推进到 H/L 的端点、主错误和实际终结。冻结驱动可以让 P 取得逐字节相同的 H 故障帧，却让 H 留下不同的本地主异常。把「最后一条业务命令已发」作为提前关闭写端的条件，也会改变 H/L 先选择的失败分支。下文分别核实际写者、允许的关闭位置、同对象终结和各资源的确切费用责任。 [上轮 L 的两个待收尾端点](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_W_EOF_FIRST_WRITER_LIFETIME_AND_CAPTURE_COST.md)

## 1. 控制读写端与可证明的关闭位置

按 R62 当前 `Native.pipe(..., child_read=True)`、实际继承白名单和成功 `spawn` 返回分支，控制管道的写端在实际创建者手中，继承的是该子进程的读柄。单个进程同名 `up`、相同数值的 HANDLE 或同一槽位均不用于跨角色认证。用途必须绑定真实 NT 对象及其所有别名。若扩展外层再持有写柄，新增权力和写端寿命都必须单独验收。 [控制管道的读写权分配](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:650) · [三项继承与父侧关闭](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:803)

| 具体端点 | 原有实际持有人 | 本分支的业务停止与物理收尾 |
|---|---|---|
| P→H 控制管道 | P 持有 H stdin 写端，H 的 `up` 由其 CRT 和读线程持有。 | 本次无 `WORKER_READY` 和 `ARM_BARRIER`。即使 P 已发最后一条本分支实际许可，只要 H 仍在通用分派，较早 `up` EOF 就可能先于 L stderr 提交。保全 H 第一错误必须在审计时标明实际选中的事件，与写端关闭和线程结束分别核对。 |
| H→L 控制管道 | H 持有 L stdin 写端，L 的 `up` 由其 CRT 和读线程持有。 | H 原路径仅在接收 L 的失败输出后才从具名分支进入自己的清理。最后实际转发 `RESUME W_s` 之后即使没有更多业务命令，提前结束写端仍可能让 L 先收到 `up` EOF。具名 L 正确的首选是 W stdout EOF。 |
| L→W 控制管道 | L 持有 W stdin 写端，W 使用实际继承的读柄。 | 第九条 `l_boot_w` 只证明 L 发出原 Bootstrap。在 W 前置拒绝期间，已发送、W 实际读取、W 已退出均有不同证据。L 的最后清理或根 Stop 才影响实际写端寿命。 |
| 下一级 stdout、stderr | 子进程以 CRT 标准句柄持写端，读者为对应父进程。 | 本案需要核最后写端和正量前缀。上层控制关闭或 Job 空集只支持各自的事实。 |

H 在真正选择 L stderr 后先 `Bus.send`，再抛其分支的本地拒绝。现有路径到这时才开始释放 H 自有句柄。对本次 L 的 stdout EOF 首选轨迹，L `cleanup` 要先结束，L 的 `main` 随后才产生给 H 的最终诊断。因此只改写 H 在收到这份诊断**之后**的关闭办法，无法让已过去的 L `up` join 成为干净回收。若要保留原首选、又要改变该 join 的结果，则需要独立观察 L 已选择分支且仍在当次读者验收之前，随后按确切写柄与操作范围执行经批准的释放或取消。该因果点没有现成的原协议通知。 [H/L 的原错误与 finally](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:918) · [L 的异常记录时点](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1310)

正常 Barrier 也不能套用「业务已发完即可关闭」的规则。H 在 `HOST_BARRIER_LATCHED` 后仍等待 `up`，任何到达的消息或 EOF 会走 `UNEXPECTED_BARRIER_ACTIVITY`。未来如要保留原屏障后由 P 独立 Stop 的场景，实际关闭时序必须以该场景的已核边界为准。 [原 Barrier 后的等待](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:927)

## 2. 相同 H→P 故障帧不固定 H 的本地主错误

冻结源 SHA-256 为 `bdfcd8a6ff0a66536aa6640aa588ed638e3174939c2c91ed5667ce65da2d3d73`。本轮只提取原 `child_role` 分派、`Bus.send` 与原 Native 写入、Meter 和诊断函数，令输入事件、底层写入返回、时钟和容量由内存替身给出。未执行 Windows、实际目标或文件写入。第一组输入是 `up` EOF，其余组输入同一 `down.err` 正量片段 `4142`。 [原 H/L 入口及分派](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:918) · [实际写包装与回值采集](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:674)

| 具名内存输入 | 替身实际交付 | H 的第一错误 | Native pending |
|---|---|---|---:|
| 控制 EOF 先被选择 | 0 字节 | `UPSTREAM_CLOSED_OR_IDENTITY_CHANGED` | 0 |
| 下游 stderr 先处理，写入包装正常返回 | 630 字节 | `DESCENDANT_STDERR_OR_EXIT` | 0 |
| 相同下游 stderr，底层已返回完整长度，返回登记的时钟额度耗尽 | 相同 630 字节 | `RESOURCE_BUDGET_EXCEEDED/clock` | 1 |

后两条帧原字节 SHA-256 同为 `2ef28d2f5a93e1e51ff0c16a89b22c90830daa391b031eb331e9294e0b15e609`，均为 `DESCENDANT_CHANNEL_FAILURE`。第三条由真实原 `Native.call` 的返回后 `meter.now()` 拒绝。底层替身的返回长度已经写入 `io_results`，但本次还未移出 `pending`，H 紧随发送的固定拒绝也未执行。630 是具名内存帧长，旧业务估算的 56 字节首块及 986 字节上行帧仍各有适用范围。 [原 CPU 时钟扣额](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:350) · [原底层返回、时钟和 pending 移除](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:560)

因此 P 已见精确帧能确认到达 P 的内容及来源条件。H 的发送包装完成、主错误、实际在途读取和确定退出仍须各自取证。 [P 的独立收帧和错误锁定顺序](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1161) · [H 的原失败回退字段](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1323)

## 3. 谁能安全地改变待完成读取

优先区分两种权限。实际写柄的关闭必须归其合法所有者，并核其最后一次允许发送与下层分支已经选择的事实。外层 S 若只持读观察能力，它能看内容和终结，仍不能替 P/H 把其各自写柄视为已关闭。若另持同一写端副本，关闭副本后也要核原有各方，才能推出 EOF。通过有条件的远程另行关闭改变原角色的句柄寿命，应另审请求和真实所有权。前一轮组件已证明复制要求关闭源时，失败返回也可实际让源柄关闭，不能为本案授权这种动作时以失败自动推断无作用。 [原实际 CloseHandle 的保护条件](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:597) · [已核复制失败的两种原柄状态](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_DUPLICATE_FAILURE_SOURCE_LIFETIME.md)

取消待完成读取则需真实线程身份、已核本案范围以及对仍在途的具体操作的证明。R62 的 `native.pending` 只有 API、序号、角色、读柄及时间等字段，原记录未绑定实际读线程的原生身份。`Native.close` 按登记读者或 `read_handle` 守卫，未以同一方式保存写柄在途身份。不能从这个 Python 容器查不到某条读记录推出外层可关闭任何写端。若 S 将来能独立取得准许取消的同一实际线程引用，还需要核「不再发新读」的冻结边界，避免在确认之后线程已进入另一笔操作。输入读取 995 要留为真实错误，最后写端关闭和 109/EOF 仍独立核定。这些要求属于具体运行的受控终止资格。当前实际授权未包含此处置。 [本地普通取消实验](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G2_SYNCHRONOUS_PIPE_CANCEL_BOUNDARY.json) · [原读与写的各自日志](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:658)

## 4. 同一具名故障轨迹的外层资源账

选用「P 仍依据原具名失败分支发出唯一 R Stop，S 独立观察真实终结」为基准。已知前九帧完成，P 已在 W 恢复前得到 H/L/W 的实际进程引用，同时已关闭 O/I 查询副本。外层使用自己持有的 P 引用，加上实际获准、绑定同一对象的三个 H/L/W 观察引用时，才有条件继续在 P 的局部结果丢失后逐对象核终结。S 的观察权限与额外 Stop 权力无关，P 尚在现有范围就由 P 行使其原生停止。若 P 本身失去控制证据，外层是否已有受权的独立整个根终止路径仍要按实判定。保留额外 Job 查询柄时应核其对最后一个句柄关闭时序的影响。 [原三角色身份获取及 O/I 放行前关闭](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1172) · [外层和 P 实际进程柄边界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_W_CREATOR_TO_P_OBSERVATION_CONTRACT.md)

| 资源 | 本次能冻结的条件账 | 进入实际证书还需核的项 |
|---|---|---|
| R1 | 原具名分支一次 P 侧 R Stop，未登记外侧自动重试。H、L 的既有各自 Stop 和异常关停各计。 | S 的真实时钟采样、读与写终结观察、主管理与异常控制分别定额。如果后来准许定向取消，应独立指定每个已授权操作的次数和语义。 |
| R2 | 选每个实际 P/H/L/W 对象均做一次终态零等、退出码和 `GetProcessTimes`，再关闭 S 自有的四个进程观察柄。成功分支分别至少 4、4、4、4 次，共 **16 次**具名末态操作。 | 真正入场取得四柄、出生阶段 `GetProcessTimes`、此前超时或轮询、Cancel、线程回收、所有通道读、认证写、外部尾报告及其回读均另按实际 API 计，16 不作为整案上界。 |
| R3 | 在预先让 S 同时保有四个实际进程观察柄的形状，切面至少 **4** 个。如果选同一切面还保有 H/L 两个待取消线程观察柄，至少 **6** 个。源侧的 P/H/L 原柄未由外侧副本替换。 | 实际源表、转交窗口、线程/缓冲、控制管道及真实副本的全数、外侧 S 自有端点和旧锁。运行树里额外 Job 必须严格另核。 |
| R4 | 只在已有根中绑定已审对象的只读观察本身不要求新目录。 | 采取故障原文、授权槽和尾部持久化方式后，所有排他发布、临时、留存及恢复目录须逐案核。 |
| R5 | 同一真实对象的终止和峰值可关联，进程观察副本与 Job 查询柄成本分别保留。 | 真正四进程加 S 的工作集、私有提交、同时峰值及持有期全部待证。 |
| R6 | 仍以早期 EOF 形状为基准。采用前轮物理单写加 L 转发的具名基础 **990,348** 字节，另计外侧新结果、诊断及不确定写入。 | `UPSTREAM_CLOSED`、995 与清理分支会改变 stderr 和见证成本。按实际短写、回绝、完整非 Hex 错误和退出尾部建立上界。 |
| R7 | 同一早 EOF 的具名基础 **997,878** 字节，含一份 W 的 2,532 字节原文。 | 受信挂起状态、权限原件、各对象确认、档案及临时复制另加。一切已观察但未持久的原文按完整性要求判定。 |
| R8 | 保留真实 L 错误首选、H 独立错误选择、P 已接收含义、R Stop 回值和分别确认终结。关闭和 EOF 需要自己的对象及时间。 | 同域独立证据、部分在途的最坏时限、对象关闭和外层收尾均待证。有限的查询次数本身不提供完成上界。 |

这里的 R2、R3 部件下界只适用选定的同柄核查方式。R6/R7 为同一具名条件预留，正式审批和全部故障域仍未通过。核真实 W 过程失败时应尽可能独立保全其已产生的原文，并保留 L/H 有效的实际本地失败判定。若 S 只看 P 的本地文件、进程结束或任一 Job 空集，已见事实仍可保全，缺失的早期读写、取消或发布不能统记为完整。 [R59 八类资源原合同](D:/毕业设计/research_g2_dsat_implementation/2026-11-17_r59/R59_EIGHT_RESOURCE_COST_AND_APPROVAL.json) · [P 的联合终点额度](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_STOP_DISPATCH_WITNESS_AND_RESERVE.md) · [前一具名故障 R6/R7 基础](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_W_EOF_FIRST_WRITER_LIFETIME_AND_CAPTURE_COST.md)

## 5. 裁决与下一项

`H_FAILURE_WIRE_DOES_NOT_CERTIFY_LOCAL_FAILURE_OR_CONTROL_TERMINAL`。已核 H/L 写端、提前关闭与同帧不同主错误，给出了独立 S 末态和故障证据的具名计费。下一项从原源码中核出哪些早期读取、P 的真实原件和外层认证材料能合法由同一次源证书承接，进一步审定完整持有、终结的实际流及 R1–R8 上界。工程源码、真实原件和正式执行均未改动，CC02 V1 仍无真实回复。 [当前角色批准状态](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FORMAL_ROLE_BINDING_REQUEST_V1.md)
