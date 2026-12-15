# G4 本机异步证据端点的完成与身份

## 裁决

标准 Windows 本机异步管道可区分请求下发、有效取消请求、实际 I/O 完成及最后关闭。具名普通测试已经走通。接收侧仍须独立保留真实前缀。取消的最终失败和零计数不会撤回已到达字节。使用继承连接时，本机命名管道报告的客户端 PID 仍可能是打开者。正式 W_s 来源与角色授权、真正开启该端点的路径、全证据预算和严格 120 秒继续待证。与原生 Windows 标准端点及独立完成观察相比，本轮无新机制分离或实现。 [同步写与实际副作用](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_W_INDEPENDENT_ENDPOINT_BIRTH_AND_ACK_CUTOFF.md)

## 标准本机重叠写实测

普通组件只建立自有 Windows 本机内核管道。每次随机独立命名，使用首实例、单实例和 `PIPE_REJECT_REMOTE_CLIENTS`，两端均由普通验证程序拥有，没有尝试远程连接。证据写端以 `FILE_FLAG_OVERLAPPED` 打开，运行过程中绑定独立的 OVERLAPPED、活缓冲和每请求完成事件。该完成事件不承担上一轮外侧持久确认 ACK。未启动正式服务、修改 ACL、导入项目入口、启动正式角色或读取原件。 [原生逐动作回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_LOCAL_OVERLAPPED_ENDPOINT_CANCEL_AND_CLOSE.json) · [匿名与命名管道](https://learn.microsoft.com/en-us/windows/win32/ipc/anonymous-pipe-operations)

| 具名操作 | WriteFile 下发 | 实际取消和终态 | 接收侧实收 |
|---|---|---|---:|
| 2,600 字节正常发送 | 立即成功，计数 2,600 | 原生完成返回成功和 2,600。之后请求取消返回 Win32 1168 | 2,600 |
| 65,536 字节，取消前未收正文 | Win32 997，完成事件未激活 | `CancelIoEx` 成功。等待实际事件后，`GetOverlappedResult` 返回 995、计数 0 | 0 |
| 65,536 字节，先实际收取一段再取消 | Win32 997，完成事件未激活 | 同一 OVERLAPPED 的取消请求成功，实际完成返回 995、计数 0 | **4,096** |

每项均在确认实际终态后关闭写端，再观察接收侧 Win32 109，最后关闭读端和事件。997 表示操作待完成。完结之后的 1168 说明那一刻没有找到待取消操作。其它情况下同样的错误仍须结合真正的完成回证。取消的两笔 995/0 相同，但接收侧原文范围不同，仍须持久记录确切前缀、缺失和未知。实际归属应付接收侧正量，或在缺乏完整回证时保守留额。 [重叠写](https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-writefile) · [CancelIoEx](https://learn.microsoft.com/en-us/windows/win32/api/ioapiset/nf-ioapiset-cancelioex) · [实际重叠完成](https://learn.microsoft.com/en-us/windows/win32/api/ioapiset/nf-ioapiset-getoverlappedresult)

正式路径至少要分别观察停止新提交、取消正确操作、实际返回或明确未决，随后结清写端、收取已见字节与最终终止证据。每个未结操作的缓冲、OVERLAPPED、事件与真实句柄仍由已记录所有者持有。达到期限而操作仍挂起时，须保留未决状态。真实进程结束、权限和持久化仍需要外部可核证据。普通组件的事件成功未给取消后的全部合法执行建立时间上界。 [先前实际截止差异](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_W_INDEPENDENT_ENDPOINT_BIRTH_AND_ACK_CUTOFF.md)

## 客户端 PID 与真正写入者

另取两条普通本机连接，均拒绝远程客户。第一条由外侧打开客户端，再经显式 handle list 交给子进程。外侧关闭原客户端别名，子进程实际写入并仍活着，此时服务器的 `GetNamedPipeClientProcessId` 返回外侧打开者 PID，与写入子进程不同。第二条由子进程自己打开，服务端查询返回该子进程 PID。两条字节接收、关闭和真实 109 均有证据。这样的继承路径不能凭服务器所见连接 PID 直接认证实际 W_s 写入者。 [两个本机身份样本](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_LOCAL_PIPE_CLIENT_PID_OPEN_VS_INHERIT.json) · [GetNamedPipeClientProcessId](https://learn.microsoft.com/en-us/windows/win32/api/winbase/nf-winbase-getnamedpipeclientprocessid)

- 外侧预置继承路线须在首次可能写入前，把实际端点、预授权用途、真实 W_s 出生身份及所有中间写句柄的关闭绑定。可信出生和看到连接建立各有作用。若仍有有权的其它写者，收集端须据实际证据决定能否把每条消息归于该角色。
- W_s 独立打开路线须有先于本次来源失败的正确授权。外侧还要用受信渠道的实际进程柄和出生时刻，核对打开时的 PID 和唯一性、端点用途、角色阶段与真实终结。相同账号下的普通组件未提供跨角色真实权限隔离证明。

当前只含原 STD 继承链和原 Job/角色通道。两类方案均涉及批准边界、实际启动顺序和防止使用旧 Attempt 的验证。普通文件名或一个数字 PID 无法单独成为正式源权威。 [冻结出生边和预确认时点](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_W_INDEPENDENT_ENDPOINT_BIRTH_AND_ACK_CUTOFF.md)

## 剩余正式责任

保留原成功具名两份观察时，2,600 传输、2,600 持久化、3,909 正常终端与零载荷 ACK，原列累计 **9,109 字节**。提交事件与 ACK 事件分别计句柄及调用。实际活请求缓冲、所有者、外侧原物同步、读回、真正身份、断开、取消和终态费用继续另计。取消前收到 4,096 只给一条已见物理下界。该金额未批准为容量，严格 120 秒及全故障域继续待证。 [已有证据资源初账](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_W_PRE_C_EXTERNAL_AUTHORITY_AND_FAILURE_BOUNDARY.md)

下一项先审定一个实际 W_s 证人链，比较早阶段 W_s 自己打开并核真实身份和外侧预置继承两条路线。需要同时保持原件与 BOOTSTRAP 的实际阶段，给出全部请求与持有者在正式截止中的真实可观察终态、可恢复前缀和无法确认时的责任。通过授权并在最强标准基线上形成已证分离后才进入候选实现。现有项目源码、真实原件、CC02、目标 Job 和回归保持原合同。
