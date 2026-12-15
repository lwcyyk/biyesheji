# R62 的 W 创建引用与外层时限验收

本次把正式路径分成两级观察。P 已在 R 外控制 H/L/W，可以直接验收创建侧引用及树内终结。未来获准的外层监督者 S 则观察真实 P、正式输入与外层终结。正常路径可借用既有出生报告和恢复许可。L 在 W 出生后、P 获取引用前终止的分支仍不能从这一交接得到 W 的独立同柄见证。下文给出源级依据、局部计费和两者各自能支持的验收声明。 [原创建失败边界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_W_BIRTH_AND_JOB_ATTACHMENT_BOUNDARY.md) · [原控制器](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1089)

## 1. 角色、权源和源码范围

| 角色 | 实际冻结行为 | 此候选所需的权限与证据 |
|---|---|---|
| S | 正式外层尚无经核可执行来源。V3 宿主绑定的是已完成的 7 字节合成复测。 | 正式 S 要与本案的 Attempt、批准、确切源、令牌和 P 创建结果绑定。直接从 P 的创建取得同对象观察柄，核 P 的入场和终结。正常路径中无需仅为观察 P 而取得 L 或 W 句柄表的复制权。 |
| P | 保存自己创建的 H 的原柄。由 H 报告导入 L，L 导入柄实际申请 `0x101040`，并用其复制 I 查询柄。P 也在 W 报告后用 `0x101040` 打开 W。 | 对 L 的真实进程柄需要现有 `PROCESS_DUP_HANDLE` 权源。可选路线让 P 从已绑定的 L 拉取 W 创建柄的非继承窄副本，目标为 P 自己，选项 `0`。候选副本 `0x101000` 须在实际角色上验收等待、身份、成员查询及采用的峰值接口。 |
| H | 创建 L，将 L 的 W 报告以 `RELAY` 转发；P 的恢复许可也经 H。 | H 可按可信源透传现有帧，无需获得 W 观察柄，也无需把报告里的句柄编号当作本地句柄。角色、源和通道独占须经正式资格验证。 |
| L | 创建挂起 W，捕获进程与线程柄，再取身份、显式分配 I 和查归属，最后报告。L 的 `finally` 有原柄收尾责任。 | L 的真实创建柄及其在报告和 P 拉取之间的连续性是权源。报告只能引用此柄。L 按原规则为收尾继续保留 W 柄，收到 P 的恢复许可也无需提前释放。 |
| W | 仅继承明确列出的三个标准流句柄，得到许可才由 L 恢复。 | 不向 W 授予 S/P/L 的句柄表复制权，不把外部观察柄或 Job 查询柄交给 W。Worker 对保管物的真实隔离有独立的令牌和 DACL 验收责任。 |

`PROCESS_DUP_HANDLE` 是对源或目标进程句柄表的权源。`0x101000` 是 W 被观察副本的权利，两者独立。L 的数值只在 L 的句柄表内有意义。P 须核对实际 L 源、一次性运行和预期角色、已核身份及 R/O/I 归属。副柄来自 L 的创建引用这一事实依赖已批准 L 源和该引用的持续占有。消息中的数字、PID 或 H 转发身份单独无法证明此点。若把 L 放在可任意选择引用的威胁边界之外，则需要独立的创建证据才能认证副本的来源。 [真实创建与继承](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:803) · [原报告与许可](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:914) · [P 的两条导入](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1172) · [Windows 复制句柄](https://learn.microsoft.com/en-us/windows/win32/api/handleapi/nf-handleapi-duplicatehandle)

两案预 Writer 恢复的静态范围只涉及解析、读入和预读交接。`entered_main` 先完成 `admit`，才进入 controller 或子角色分支。两案早拒绝均发生在进入这些分支以前。两拟议文件都仍不存在。上表中的 W 路线涉及后段 `child_role`、`controller` 和 Native 复制入口，须与两案恢复分别审定。这一差别使两案的正式来源准备无需先编码 W 交接。 [两文件审查](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_TWO_FILE_STATIC_REVIEW.json) · [驱动阶段分派](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1276)

## 2. 正常路径与一处故障区间

只讨论纸面的标准 Win32 组合。若将 `process_handle_in_parent` 加入 W 的原报告，P 可在原 W 导入点拉取副本，替代成功路径中的 W `OpenProcess`。P 已持有自己的伪句柄和经确认的 L 进程柄。返回成功在 P 的句柄表中产生独立引用，先归属登记，再核身份、成员与实际截止。P 的既有恢复许可可以承担“已完成观察准备”的控制含义，前提是受审源码确实把这些核验设为发送条件。L 继续承担原始进程柄、线程柄和管道的终结责任。P 的窄进程柄保留至实际退出及同对象峰值已取证，之后在最终稳定 Job 计账前释放须释放的观察引用。O/I 查询副本仍按原顺序在允许 W 恢复前关闭。 [原 P 伪柄](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1089) · [原恢复门及 O/I 关闭](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1185) · [原收尾次序](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1038)

拉取在 P 本地接收副本，避免 L 推送后、P 得知副本号前出现无法归属的远端副本。在当前源码形状中，仍须区分原生成功、归属登记、账本和后续许可。`Native.call` 会先尝试把成功结果交给 capture，随后才能记录返回并写 Witness。`adopt` 也可能已写入 `owned` 才因额度或后续动作拒绝。只见失败或缺少许可时，按可能已经占用一份 P 本地引用保留清理预算。选项 `0` 不随复制关闭 L 的原引用。正式失败处理还须使用 P 的实际所有权记录和真实进程终结结果。 [原归属和调用包装](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:550) · [复制失败实测范围](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_DUPLICATE_FAILURE_SOURCE_LIFETIME.md)

区分两个纸面故障前缀：L 在发起 W 创建前结束，或 W 已挂起创建、L 却在发布引用前结束。两条均可向 P 留下相同的业务前缀，无 `CHILD_SUSPENDED`、无 W 副本、无 P 恢复许可。第二条仍消耗已出生进程和相应资源。故即便把报告提前到创建成功后的第一个用户态动作，仍无法以缺帧推导未出生、恢复 W 的同对象峰值或重新消费启动额度。这里比较的是交接前缀，完整 Job 累计有时能提供额外差额，但不能充作创建引用。若已证明所有可能出生的子进程均受同一 R 约束、可信停止有回证、后续创建及加入已经封闭，并取得真正稳定的 R 空集，则可判定该覆盖域无在运行的子进程。这个集合结论不能给未观察到的 W 补齐逐对象身份、退出码、峰值或严格终点。 [出生先于上报](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:832) · [计账证据的范围](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_JOB_ACCOUNTING_AND_PROCESS_EVIDENCE.md)

较轻的正常路径基线是，在已经证实 W 仍是同一存活、挂起的进程对象，并核验身份与成员的条件下，用已受限的 W 打开及观察路径完成任务。冻结版目前为 W 额外请求 `0x40`。基线与纸面拉取方案均缺交接前终止的逐对象证据。若合同要求该分支也具备独立同柄见证，就必须将观察移到受信的实际创建边，随后核因此改变的创建或观测责任和失败窗口。若合同对这一故障允许 `UNKNOWN`，可审批明确的失败前缀及根清理保证。当前未选择扩大 Native 的源码边界。 [冻结 W 导入](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:961) · [观察权与冻结请求](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_OBSERVER_HANDLE_RIGHTS_BOUNDARY.md)

## 3. 具名边际计费及独立终点

固定其它字段。JSON 成员名 `process_handle_in_parent` 有 24 个 ASCII 字符。无符号 64 位句柄值至多 20 个十进制字符，故新增成员 d≤1+2+24+1+20=48 字节。原二进制长度头宽度保持 4 字节。具名的正常路径中，L→H 帧增 d，H→P 的 Hex 中继帧增 2d。P 的接收 Witness 同时保留中继 wire 的 Hex 和解出的 W 报告，因此这两个字段增 5d。P 的 `stdout.raw` 增 2d，身份文件的子报告增 d。两次发送及三类 P 持久表示的这些固定字段合计增 11d，至多 **528 字节**。`528` 只覆盖具名字段和共存写入，未计原生调用名、计数器宽度、失败消息、外层重读及签发材料，不能拿来批准 R2、R6 或 R7。单条取得副本 API 替换 W `OpenProcess`，可复用 P 自身伪句柄。真实 R1、R2 仍须逐调用重算。R3 对成功轨迹中 P 的单份 W 柄可按替换核算，L 原柄与 P 副本的跨角色同时保有继续计入。R5 另取终态峰值，R8 另核权限返回、关闭、终止及留存时点。 [帧写入](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:720) · [H 转发](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:947) · [P 接收与记录](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1169) · [P 原始流与身份输出](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1238)

对已由可信固定源码和实际独立证据确认、必然先于 P 正常终结的事件，可以共享 S 在同一时间域里取得的 P 终结上界。若事件 e 已证明发生于 P 终结之前，S 得到 P 终结上界 u 且 u 严格小于共同截止 D，则 e≤u<D。这仅解决可证明先于该终结的事件与共同截止之间的关系。外层两路真实 EOF、S 后置留存、未核的 W 或 Job 末柄事件仍需各自证据。20、30 秒等较早截止也要有对应上界。异常退出或证据不完整时，从 P 终结不能倒推必经的成功前缀。 [停止与最终输出顺序](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1229) · [同域时间和三值判定](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_R8_TERMINAL_WITNESS.md)

固定消息形状中用精确的 20 位无符号十进制值 `18446744073709551615` 复算新增字段，五项差值分别为 48、96、240、96、48 字节。该内存序列化对照未加载驱动，未调用 Windows API，也未给实际协议选定任何句柄值。另核冻结原件、R64 来源锁、V3 两份回执及两个待新增路径。 [冻结源和报告摘要](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/SOURCE_LOCK.json)

## 4. 裁决和下一项

创建方 L、内部接收者 P 和外部监督者 S 的职责已分开，正常交接及其严格失败边界获得条件证明。成立条件包括确切角色权限、可信源、无引用替换、实际计费以及 R 的完整覆盖和停止。此处比较的是成熟 Windows 方案，没有新机制的严格差距证明，未编写实现或启动测试。V3 的一次合成额度已用尽。正式 Grant、两文件工程接线、R1–R8 批准、Native 和回归仍待验收。只读进程列表未发现可见的 Python 进程，此结果仅限现有查询可见范围。 [V3 原裁决](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SCOPED_WRITER_V3_ACTUAL_DECISION.md) · [正式决定原包](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/HUMAN_APPROVAL_BUNDLE.json)

下一项先冻结两案预 Writer 恢复的正式 S 权源、真实 P 观察柄、独立发布和两案终结责任，结合已审两文件范围形成可签的精确工程申请。Native 的未报出生需要逐对象全证还是允许带根清理证据的 `UNKNOWN`，单列为后段验收合同决策，无需并入两案先行恢复。
