# W_s 独立证据端点的出生与截止

## 裁决

普通 Windows 实测支持用两个独立继承端点承载证据与确认。外侧收取证据的管道和仅供 W 等待的事件可以经过四层普通进程转交，三根原标准流分别工作。真实 W_s 的冻结 R62 出生边仍只有原三项，未取得这条证据链的批准，也未解决先发证据后等确认的端到端时间。同步发送的接收侧还可能已收到字节，而发送方最终返回失败、输出数量为零。该差异必须计入失败证据和资源。 [前一项实际持久化与角色接口](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_W_PRE_C_EXTERNAL_AUTHORITY_AND_FAILURE_BOUNDARY.md)

## 真实出生边和独立的两个方向

现有 R62 由 L_s 实际创建 W_s。P 在收到经 H_s 的 `CHILD_SUSPENDED` 后确认进程身份和嵌套 Job，并批准恢复。L_s 恢复角色后发送原 `BOOTSTRAP`。实际继承列表只有 stdin、stdout、stderr。早于 W_s `admit` 的证据要有独立方向。只在 P 接到出生报告后改变一个文件名或数值，自身不能在 W_s 命令行、标准句柄和前置启动入口中创建可验证的额外端点。使用真实的额外继承、可验交接或预置表均须另外审定。冻结原件的读取资格、先后、否定状态以及实际 G4 来源均不由本组件建立。 [实际角色出生](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:803) · [暂停观察与放行](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1185) · [已证文件/映射的单方向传播界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_SOURCE_PLAN_READONLY_INHERITANCE_AND_BUDGET.json)

普通强基线用标准 CreatePipe、CreateEventW 和明确的 CPython Windows 继承列表。外侧保留不可继承的管道读端、以及私有的事件设置信号权。逐层链只传两项，即证据写端和被限制为 `SYNCHRONIZE` 的事件句柄。每个中间父在确知本轮实际子进程出生后关闭本地两项转交别名。另三根常规标准流在各层处理自己的固定测试内容。验证记录了两个四层链的 PID、实际父 PID、真实创建时间及所得句柄。末级通过自己的等待柄试设事件均返回 Win32 5。真实不受信角色还需权限证明，避免获得外侧进程或它持有的另外一个可设置柄，普通同账号样本只核定已交付句柄的直接权力。 [两条普通继承链及端点回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_EXPLICIT_EVIDENCE_AND_WAIT_ONLY_EVENT_CHAIN.json) · [等待、设置信号的 Windows 权限](https://learn.microsoft.com/en-us/windows/win32/sync/synchronization-object-security-and-access-rights)

| 分支 | 实际证据及独立观察 |
|---|---|
| 外侧确认 | 末级完整发送 21 字节，关闭证据写端。外侧在得到 109 和准确 EOF 后，仅向自己的物理对象写一次、实际 fsync，关闭后同物读回并核 SHA。此后才 SetEvent。末级真实等待返回 0，继承的标准流继续运作。 |
| 外侧没有确认 | 末级仍完整发送 21 字节并关闭。外侧读到完整原文和 109，但自己的对象为零，随后关闭其唯一设置事件的句柄。末级真实等待返回 258。请求等待 1,500 ms，样本单调时钟约 1,516 ms，最终实际退出。 |

一个无载荷的信号若被正式纳入，须绑定单次 Attempt、确切 W 身份、阶段和规定的原物提交。手动复位事件的重复使用可能保留旧信号。具名设计要求每次新建独立无名对象，不能把一次成功对照推广至能重复使用的 ACK。外部确认成功与角色实收确认分别观察。一次角色超时无权推断外侧始终没有提交。若实际外部正在持久化而角色停止等待，外侧必须继续说明本次真正结果及未知边界。 [标准非继承源及句柄子集](https://learn.microsoft.com/en-us/windows/win32/procthread/inheritance)

## 有限 ACK 等待不能覆盖先行同步写

普通组件另核对 4,096 字节匿名管道与 65,536 字节的原生同步 WriteFile。实际 `GetNamedPipeInfo` 报两方向的容量字段均为 4,096。尚无读者排空时，`PeekNamedPipe` 已报告 65,536 字节可读。独立设置事件后，等待该普通进程 130 ms 仍得到 258，且它没有发出位于 WriteFile 返回之后的标记。排空后才实际收到 65,536 字节返回成功、事件等待 0、管道 109 和进程退出 37。可读量不是写返回；容量字段也不能单独限制正在排队的可读量。这次预信号专为切开两个阶段，未作为合法批准确认。首次普通探针把可读量误限在小于本次请求，未取得完整结果。保留该记录后改为记录真实可读量和返回时点。 [初次不完整观察](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_ACK_EVENT_BEFORE_BLOCKED_EVIDENCE_SEND.json) · [真实预信号和 WriteFile 屏障](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_ACK_EVENT_AND_SYNCHRONOUS_SEND_ACTUAL_RECHECK.json)

所列无确认超时只覆盖开始等待后的一次观察。正式 R8 还要分开控制 W 实际发送、独立读入、CPU 与资源拒绝、外侧同步、关闭、写侧取消实际结束、C 终端、最后清理。若发送尚未完成，后续事件等待根本没有开始。已观察事件不够为这些阶段提供严格 120 秒证明。可进入下一轮调查的是有明确完成和取消观察者的标准 Windows 支路，不能用普通 1,500 ms 试验代替正式时间上界。 [先前同步读取消边界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G2_SYNCHRONOUS_PIPE_CANCEL_BOUNDARY.json)

## 取消写失败仍可有已收到的原文

对同一普通进程的自有同步 65,536 字节管道写，各做一次未读和已读 4,096 字节的对照。独立取消者按当前实际线程身份打开用于取消和身份查询的权限，确认是已知写线程后调用 CancelSynchronousIo。两次取消请求均成功，真正 WriteFile 返回失败、Win32 995、输出计数槽均为 0。两次后续均观察到写端实际关、剩余字节为零、真实 109，以及线程回收。第二次接收侧在取消前已经实际得到全部 **4,096 字节前缀**，并确认其 SHA。发送侧失败和零槽无法区别这两条迹。早一次局部观察因用只含取消权的句柄再作线程身份查询而停于断言。正式结论采用包含独立查询权、记录经身份核对的这两次普通测试。 [两种取消结果和独立收取证据](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_CANCEL_OWNED_PENDING_PIPE_WRITE_WITH_PREFIX.json) · [CancelSynchronousIo](https://learn.microsoft.com/en-us/windows/win32/api/ioapiset/nf-ioapiset-cancelsynchronousio)

旧 R59 的累计写和归档读仍分别按真实所有者计。需定向保存当前实际接收的正字节、未确认余部、实际请求量、发生的 995 与指向同一线程的取消结果。发送者的 0 槽不推翻接收端正量。若缺独立确认，完整输入与重新发送许可仍待定；不能把第一次失败直接按零副作用进行再发，也不能把已收的一段确认成全见证。需要有受信停止发新请求、真实返回并结清全部写端的阶段。 [R59 正式资源单位](D:/毕业设计/research_g2_dsat_implementation/2026-11-17_r59/R59_EIGHT_RESOURCE_COST_AND_APPROVAL.json)

## 已列费用和下一项

对前一具名相同的 2,600 字节成功异常观察，若外侧只持久一份且用真实独立事件替换 7 字节 ACK，具名 R6 累计从 9,116 变为 **9,109** 字节；R7 的已列持久正文保持 6,509。事件、身份、取消、额外句柄和实际读取各自计费。典型转交重叠至少有中间父与新子的两对别名，加外侧证据读端和事件设置柄，共六项相关活句柄。实际四角色总体峰值和多次失败域仍需核。与包含标准显式句柄列表、独立管道、事件和真实完成观察的通用对照相比，没有新机制分离或实现。 [前一成功字节基数](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_W_PRE_C_EXTERNAL_AUTHORITY_AND_FAILURE_BOUNDARY.md)

Microsoft 的普通匿名管道契约不支持 overlapped 读写。在该对象上向 WriteFile 附一个 OVERLAPPED 结构无法得到所需的异步完成语义。下一项先审定一个符合现有范围的标准本机异步端点，或具有独立可信写线程观察者的同步端点，明确哪一方持有实际完成、授权取消和最终关闭的责任。用 4,096 字节已到达但发送者报告零的例子约束失败预算与重新提交。之后才能核四角色真实启动授权和严格 120 秒的剩余责任。全部原件、CC02、目标 Job、回归和原源码维持原合同。 [匿名管道的原生异步边界](https://learn.microsoft.com/en-us/windows/win32/ipc/anonymous-pipe-operations)
