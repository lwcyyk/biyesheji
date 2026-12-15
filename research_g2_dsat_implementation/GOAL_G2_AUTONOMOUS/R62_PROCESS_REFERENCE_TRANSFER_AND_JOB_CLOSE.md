# R62 进程观察柄的窄复制、延续与 Job 生命周期

已在独立普通验证进程上实测：将一个自身进程柄复制为较窄的等待／查询柄，关闭原柄以后，仍可从副本核对同一个实际对象的身份、等待状态与内存峰值。这个组件可支撑正式观察引用在原持有人关闭后的延续，但尚未证明跨 H/L/P 或独立外侧的实际交付。 [前一轮观察权限](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_OBSERVER_HANDLE_RIGHTS_BOUNDARY.md)

## 1. 本次实证

本轮验证进程 PID **50396**，创建 FILETIME **134395403170483247**。两个柄均在本进程，以实际 Win32 接口采证。

| 时点 | 实际验证 |
|---|---|
| 打开原柄 | 申请 **0x121000**，即等待、有限查询及 `READ_CONTROL`。实测读自身对象所有者的安全信息成功，未保留安全描述符正文。 |
| 生成观察副柄 | 用同一进程作为句柄表的源端和目标端，请求 **0x101000**，禁继承。不使用 `DUPLICATE_SAME_ACCESS`。实测 flags 为 **0**。 |
| 两柄仍在场 | `CompareObjectHandles` 确认同一进程对象。原柄能读的所有者安全信息，在副本返回 **Win32 5**，直接核出了这个权限差。 |
| 真实原柄关闭后 | 副本的 PID 和创建 FILETIME 均与原值相同。零等待为 **258**，说明样本仍在运行。仍能读取工作集／峰值 **17,375,232 字节**和生命周期提交峰值 **9,363,456 字节**。 |
| 终结 | 最后显式关闭副本。未打开其他进程、读取真实原件、改动对象权限或执行任何 Job。 |

`DuplicateHandle` 要求的是**进行复制的源、目标进程上下文柄**拥有相应权利。这与被复制的进程观察柄及授给该副柄的权限各自独立。本轮都在同一验证进程，使用它自身的进程上下文，没有实证本案跨角色的可复制权限，也没有用当前用户作用域授权任何其他主体。 [DuplicateHandle 的真实参数权限](https://learn.microsoft.com/en-us/windows/win32/api/handleapi/nf-handleapi-duplicatehandle) · [READ_CONTROL 的用途](https://learn.microsoft.com/en-us/windows/win32/api/aclapi/nf-aclapi-getsecurityinfo) · [原 R5 查询定义与证据](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_R5_LIFETIME_AND_PREJOIN_PEAK_EVIDENCE.md)

## 2. 已经出生但未上报的进程

在正式作业里，W 的原生创建可以先完成并由 L 持有原进程柄，而之后身份或 I 归属发生错误。当前冻结 P 还没有从正常 `CHILD_SUSPENDED` 取得该进程。当实际选择使用独立观察者时，必须以真实创建结果为源，在唯一可信原引用可能关闭前完成对同一对象的授权交付。报告只剩 PID、行为未知或原持有者已退出时，不应把再次打开数值认作原见证。 [W 失败前缀](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_W_BIRTH_AND_JOB_ATTACHMENT_BOUNDARY.md) · [Windows 进程句柄及 PID](https://learn.microsoft.com/en-us/windows/win32/procthread/process-handles-and-identifiers)

该顺序中可以使用标准的范围受限观察柄。在获准的独立观察者已经取得同一真实对象的前提下，原创建方随后关闭其引用，并不必须令独立读证失效。若原持有方在核定交付以前崩溃，或者不知道交付是否完成，当前记录仍不够盖证。需按实际耐久前缀保留身份、权源、创建次数和资源。此前只出现同一消费标记时，真实出生次数已有 0／1 两种不可区分轨迹，不能据未收到消息重新发起。 [已观察的消费与创建间隙](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_CC02_CONSUMPTION_AND_LAUNCH_GAP.json)

## 3. 进程柄和 Job 柄的窗口不同

微软文档将 `KILL_ON_JOB_CLOSE` 绑定到**最后一个 Job 句柄**关闭。一个额外的 Job 查询柄即使没有终止权限，也仍是打开的 Job 柄，并会改变“最后一个关闭”的时点。冻结 R62 在允许 W 恢复前刻意关闭 P 的 I、O 查询副本，且报告将 Job 对象毁灭标为 `UNKNOWN`。因此不能给外部监督者无限期保留 O/I 查询柄，又原样宣称保持原 last-handle-close 场景。若真实目标以明确的 `TerminateJobObject(R)` 遍历及退出为正验收，仍应将这项实际声明与通过最后关闭触发的结果分别核证。 [Windows Job 关闭与嵌套语义](https://learn.microsoft.com/en-us/windows/win32/procthread/job-objects) · [R62 早关闭两个查询柄](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1191) · [原对象毁灭状态](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1240)

保留进程观察柄不会添加一个 Job 用户句柄，适合实际同柄 R5 和退出证据。它仍可影响文档明确的限额失败分支的活动进程计账，故实际顺序是观察实际终结和峰值、释放获准且须关闭的进程引用，最后核范围已封住的 Job 计账。Job 的等待信号也有文档规定的特定条件，不能替代逐进程退出或管道 EOF。 [计账中的引用释放](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_JOB_ACCOUNTING_AND_PROCESS_EVIDENCE.md) · [Job 可等待的文档事件](https://learn.microsoft.com/en-us/windows/win32/procthread/job-objects)

下一项应把真实出生最早可见的创建方、外侧观察者和实际允许的交付身份绑定明确，并在同一案的 R3 和结束时限中记录每种柄的准确保留与关闭点。如果某一环节没有实际源或批准，优先保留未知和原始失败证据。此处复用已有 Windows 对象机制，没有实现新的方案。代码、Grant、真实原件和目标范围均保持原状态。
