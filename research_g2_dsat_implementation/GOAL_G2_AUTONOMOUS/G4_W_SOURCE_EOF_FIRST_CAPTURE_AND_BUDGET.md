# W_s 归档失败、stdout EOF 先到的取证与计费

## 具名分支裁决

具名子分支中，P、H_s、L_s 的准入成功，W_s 已恢复，L_s 已成功提交第九条 `l_boot_w` 正常线帧。W_s 在归档末段遇到第一次拒绝，尚未发出 `WORKER_READY`。L_s 首先消费 W_s stdout EOF 并走异常收尾，H_s 首先消费 L_s 的一个 stderr 块并发送错误帧。P 把该帧写进见证后判定为预料外事件，终止 R。该分支的实际首块与资源公式用普通组件材料检验。未运行授权的四角色任务。 [前九及后五条消息契约](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_ARCHIVE_ONE_WRITE_PREFIX_ADMISSION.md) · [冻结控制器失败分支](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1159)

冻结通道在此分支缺少 W_s stderr 的独立保全保证。增加存储份额仍需先解决哪些字节实际抵达可信观察点的义务。此前成功路径的后五条正常消息和晚 Receipt 失败的独立 765,099 字节样例均不放进该分支。已发生的原件、启动、真正的失败与终止费用继续计。 [旧十四帧及另选末端失败费用](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_SINGLE_COPY_R6_R7_BUDGET.json)

## 真正的 EOF、首块和持久化边界

1. 普通配对管道组件证明了 stdout 和 stderr 的到达可以分别观察。自有子进程关闭 stdout 后停在独立门上，父方真实 `ReadFile` 已得到 stdout Win32 109，stderr 的当前可读字节为零，子进程仍活着。许可后 stderr 写入并完整读回。这是管道组件，未复现 G2 角色的实际退出顺序。
2. L_s 消费 `down` EOF 时执行 `DESCENDANT_CHANNEL_CLOSED`，本轮没有由它发出的 `DESCENDANT_CHANNEL_FAILURE` 帧。它的 stderr 线程可能已经取得 W_s 错误，或者仍处于已请求或未完成。真实 `raw_err` 和 `io_results` 里的正字节随 `AVAILABLE_ROLE_CHANNEL_PREFIX` 进入 L_s 异常组。对已经读入且两处均完整格式化的 W_s 原文，Hex 在两处各放 2 倍，最低复制为 **4 倍**。处理 stdout EOF、排空 stderr 和真正终结各是独立动作。
3. H_s 收到 L_s stderr 正量时，先发送已读的那一块。每次底层请求至多 4,096 字节。冻结主循环成功发送后即开始异常清理，后续 stderr 读线程即使捕获完整原文，也还只在进程私有状态。P 持久化这条错误帧后直接走失败终止。若 P 在 H_s 输出它自己的异常组前完成终止，H_s 已捕获的其余内容可以停留在进程内。没有单独的目标 W_s stderr 权威文件或其它早期外侧读端供事后还原。
4. P 可以确证自己的部分见证落盘，并以真实进程句柄观察子进程退出。已经落盘的 H_s 首块和真实退出仍只证明它们各自的事实。若 W_s 原文未到达持久化观察点，完整性保持 `UNKNOWN`。P 收据自己的同步、关闭和退出继续由外部分别收集。

出处及实测在同一来源锁中。 [普通管道与格式化回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_EOF_FIRST_AND_NESTED_STDERR_PREFIX.json) · [裸读的实际包装和接收队列](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:658) · [子角色分支与停止](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:941) · [外侧未确认字段](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1244)

### 首个错误帧无法区分两份原文的具名反例

测试用同一 CPython 默认 C 终端和与冻结字段一致的合成错误组，分别向 `raw_stderr_hex` 和 `explicit_IO_prefix` 绑定两份内容不同、均为 **2,532 字节**的合成 W 原文。两个完整输出均为 **49,028 字节**，SHA 不同。两份的首 4,096 字节逐字相同。各自的原文第一次出现于零起点偏移 **4,448**，两次完整 Hex 均可在全轨迹中找到。实际第一次 Win32 stderr 请求 4,096，各返回 **56 字节**。这验证了冻结字段顺序和默认格式化在这个样本中把原文置于第一块的范围之后。用的是普通合成记录，包括旧具名控制大小的占位符，未声称取得真实 R62 四角色渲染。 [原始格式化输出长度和边界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_EOF_FIRST_AND_NESTED_STDERR_PREFIX.json)

取上述形状，对比两条可能的按序迹。W_s 提交的是两份不同但同长的原文。L_s 完成自己对该原文的内存捕获并进入异常格式化。H_s 从相同首块发出错误帧，P 保存该帧，并在 H_s 的额外终态出口前终止。两个执行的来源原文不同，而作为预算讨论的 P 结构化帧、归档运行前缀及最终可见字节可以相同。更多的 P 缓冲区或更多的 R6 剩余不能为这个消息前缀补出缺失的原文。若拒绝这一子分支，须以真实 Windows 观察证明至少一个必要顺序无法出现，或正式合同已使原文在早一侧独立留存。这个反例约束具名被冻结前缀通道和停止规则，不外推到已有独立 stderr 接收者的布局。 [P 在非最终见证后立即走错误处理](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1161) · [原文在角色失效时的本地状态](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1323)

另有一个兼容性门。原 `stderr.raw` 的同一 cap 也由各角色 `Bus.capture_raw` 使用。按具名诊断，若要求 H_s 全量收取 L_s 的 49,028 字节，至少要给相应捕获能力相同的宽度或经独立的早侧持久化。沿用正常账的 `stderr.raw=1` 条件，在 L 或 H 的第一个正量块超 1 时即可拒绝，原生已读片段进入 emergency 路径后，读线程停止。即使 emergency 持久化成功，它也只包含相应已读取前缀；容量拒绝本身不能证明之后的未读范围。 [捕获 cap 及 RAW_CAPACITY_UNPROVEN](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:710)

## 重新计费的子分支

本节选择 H_s 只发一个新错误帧、随后被 P 终止且没有 H_s 额外 stderr 到达的具名形状。L_s 的整份终端写按普通样例大小暂作已列额，仍需分别核验其中多少实际收取和多少仍未确认。把数据存在于 H_s 私有读缓冲不当作 R7 持久留存。P 实际不触发旧晚 Receipt 错误，使 765,099 字节从本分支的基准输入移除。保留原件持久化义务。 [可重算结构化账目](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_W_SOURCE_EOF_FIRST_R6_R7_LEDGER.json)

| 项目 | 指定前缀的费用说明 |
|---|---:|
| 前九条正常发送的旧具名预留 | 67,924 字节 |
| 旧正常后五条未到达的发送预留 | 62,632 字节 |
| 一条 H_s 失败帧，56 原始字节在两字段各转成 Hex | 982 字节正文，含长度头 986 字节 |
| P 原 `stdout.raw`，两条前缀报告与一条新增错误 | 49,395 字节 |
| P 三条控制发送 | 2,773 字节 |
| P 的实际非读调用条件式 | (73+Q+2U)，在不发正常准备和屏障调用、没有额外 watchdog 及指定收尾成功的前提下 |
| P 八项文件的具名基础数，(Q=32,U=0)，故障形状差分另列 | 735,250 字节 |
| R6 具名基础，含原件外侧单写、正常前缀帧、错误帧及 W/L 给定终端写 | **987,816 字节** |
| R7 具名基础，含新增 A 共存差额及 P 已列文件 | **995,346 字节** |

按同一原表，P 的 Native Witness 部分取 (1065N-568)，收到的三条事件再计 (3×822+2R+D)，其中 (R=49395,D=34319)。原 STOP 的 1,494 仅作基础占位，真实失败正文在 STOP 和 `EXIT_AND_CLEANUP.json` 都有位置。P Ownership 的旧宽式按当前 (N,Q,R,T) 分别换入，不把所有缺席帧的十六进制和日志继续留在正常账里。实际 `STOP`、`EXIT`、native pending、emergency、句柄未关、H_s、P 及外部读取、确认失败和来源故障原文全作差分。

因此距离 2 MiB 的规划差额分别为 **1,109,336 字节**和 **1,101,806 字节**，用于所有尚未证实的费项。具名结构化增量和源码路径可重算；该值不充当全部错误的上界。完整性否决先于预算。旧 (61n) 公式针对 L_s 直接转发 W stderr 的其它分支，不用于这里 H_s 首块来自 L_s 默认终端的迹。 [旧 (Q,U) 与各文件方程](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_SINGLE_COPY_R6_R7_BUDGET.json) · [P 产物中的重复表示](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1235)

## 下一项判定

原样更换为直连普通文件也有一个具体反例。自有文件的写者保持打开。在同一文件另一柄上的第一次真实 Win32 `ReadFile` 成功并返回零。写者随后仍能在同一文件写入、同步，读者沿相同柄再次得到 **45 字节**。冻结 `Bus.reader` 在零长度时立即产生 EOF。若保留原下游 stderr 读者，直接用普通文件替换，会把暂时为空识别成通道结束，甚至可能在正常角色尚未输出前走错误分支。普通文件已见字节与最终写端确认须由真实所有者另行关联。 [普通文件原始验证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_OWNED_STDERR_FILE_ZERO_WITH_LIVE_WRITER.json) · [冻结零长度处理](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:735)

下一项只核独立可信外侧能否在 W_s 出生前建立并绑定原文对象，同时用真实退出和写端终结判定该对象何时完结。应针对同一 stdout EOF 首到与早终止分支验证，覆盖真实写端继承、全体持有者、原始写入数、限额、阶段和外侧实际确认。要把现有协议的 stdout 消息和这个普通文件的物理收尾分开，并与最强适用的标准直连原文留存对照。仅当完成纸面分离与预算后进入相应授权审定。现有正式源码、原件、CC02、目标 Job 与回归均保持既有状态。
