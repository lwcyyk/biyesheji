# CC02 四阶段回执持有者的进程、线程与令牌边界

原四阶段仍为未执行。两份 R2 派生源的决定保持 `UNDECIDED`。本次核对独立受信回执的另一项前提，确认普通监督者的写句柄需要同时保护进程、线程和主令牌。只进行当前普通诊断壳的对象描述符读取和本地内存访问模型。 [R2 两稿原待审单](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_R2_SOURCE_REVISION_REQUEST_V1.md) · [先前大失败回报的保留条件](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_FAILURE_JOURNAL_AND_BOOT_SOURCE_V1.md)

## 当前真令牌的内存对照

从锁定的普通诊断解释器读取自己的主令牌，实核非提升，仅复制为内存 `AccessCheck` 用的模拟令牌。读取自身进程和当前线程的 `OWNER/GROUP/DACL`。另外为各对象构造两份内存保护描述符，owner 均为真实普通账户，SYSTEM 和 Administrators 有完全控制，普通用户仅有该对象的有限查询、读取控制和同步。第二份额外含 `OWNER RIGHTS` 的 `READ_CONTROL` ACE。共作 90 个具名 `AccessCheck`，未把内存模型赋给任何对象，未安装线程令牌。 [Microsoft 进程安全](https://learn.microsoft.com/en-us/windows/win32/procthread/process-security-and-access-rights) · [Microsoft 线程安全](https://learn.microsoft.com/en-us/windows/win32/procthread/thread-security-and-access-rights) · [Microsoft Owner Rights SID](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-security-identifiers)

| 对象 | 当前真实默认描述符 | 只做显式只读允许 | 再收窄隐含所有者权利 |
|---|---|---|---|
| 进程 | 测试的 15 位全部允许，包括句柄复制、读写内存、创建线程及改权 | 允许有限查询、等待、读控制及 `WRITE_DAC` | 只允许前三项，其余 12 个被测权限拒绝 |
| 当前线程 | 测试的 15 位全部允许，包括读写上下文、挂起、设置线程令牌及改权 | 允许有限查询、等待、读控制及 `WRITE_DAC` | 只允许前三项，其余 12 个被测权限拒绝 |

真实自进程、实际当前线程的描述符 SHA-256 分别为 `a2c27e4ed51990e55dcf842bc28a5d9a22492c00c848acb005d09b7628d580d2`、`1d1d9890db1e423a156ed05795061c550e4667fc59e791e4ae3554ae6a2259d8`。含 Owner Rights 的只读模型摘要分别为 `f2ab640880603e370a84c6046eac9ca2f9a359e8b51b4d2e3c7e47523da46d52`、`623ae7c87e7b8663ffa011ee3e7ef54d6f877cd6b6877c71e13546248731069c`。测试覆盖的是 DACL 授权，现机完整性级别、已打开引用、目标真实出生、其他线程和外部实际主体继续要求独立证据。没有请求目标句柄复制、内存操作或线程控制。 [历史普通默认进程描述符对照](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_R62_PROCESS_DEFAULT_HANDLE_TABLE_ACCESS.json)

## 晚生线程和令牌对象的实际对照

从本轮正在运行的同一普通 PowerShell 诊断壳取两个不同出生时间的线程。分别用 `0x20800` 只读打开，核实际所属 PID、创建 FILETIME 及未退出，再对真实 DACL 使用普通令牌替身。两个线程的真实描述符相同，均允许同账户替身 `THREAD_SET_CONTEXT`、`THREAD_SET_THREAD_TOKEN`、`THREAD_RESUME` 和 `WRITE_DAC`。这是普通 PowerShell 的真实后续线程，正式 Supervisor 尚未建立。另读取 Python 诊断自身主令牌对象 DACL。普通替身对该描述符上的 `TOKEN_ADJUST_DEFAULT`、`TOKEN_DUPLICATE`、`TOKEN_ASSIGN_PRIMARY`、`WRITE_DAC`、`WRITE_OWNER` 等九项全部允许。这里读取和评估现有对象权限，没有实际请求任何上述敏感权限或改变任何令牌。 [Microsoft 后续线程默认描述符](https://learn.microsoft.com/en-us/windows/win32/api/processthreadsapi/nf-processthreadsapi-createthread) · [Microsoft 令牌对象的 DACL 检查](https://learn.microsoft.com/en-us/windows/win32/secauthz/access-rights-for-access-token-objects)

| 当时的只读证据 | 身份及出生 | 真实描述符 SHA-256 |
|---|---|---|
| 较早的诊断壳线程 | PID `60076`，TID `39372`，FILETIME `134399278320718683` | `1d1d9890db1e423a156ed05795061c550e4667fc59e791e4ae3554ae6a2259d8` |
| 较晚的诊断壳线程 | 同 PID，TID `64864`，FILETIME `134399278326891770` | 同上 |
| 诊断解释器自身普通主令牌 | 实核 `TokenElevation=0`，只读及复制为访问模型 | `362fd22536f4d04af1812f5c145e20030c6876e470f6f4f50bab4b556b160196` |

再做了四份内存模型、28 项 `AccessCheck`。令牌对象只给普通 owner `TOKEN_QUERY` 和 `READ_CONTROL` 时，缺少 Owner Rights 的模型仍允许 `WRITE_DAC`。加入 Owner Rights 后，九个检查中只允许原两项，拒绝复制、分配、调整默认 DACL、调整权利、模拟、改 DACL 和改所有者。有效模型摘要为 `4a6618b4b1dee204b9e5cb6e84122fafc0e2024e4f983459ce0020bb00ff6259`。这是能保持普通读取的访问模型，尚无真实子进程令牌部署回证。

Windows 后续默认线程使用创建进程主令牌的默认 DACL。`TokenDefaultDacl` 管新对象默认描述符，令牌对象本身还有一份独立 DACL，后者须防未经授权的同账户持有者改变前者。仅在挂起后读回主线程或保护主线程的描述符，覆盖不了普通 CLR／PowerShell 之后生成的线程或令牌的可改性。由于真实普通同 SID 令牌已观察到这两类过宽模式，验收须明确列出进程本体、初始线程、后续线程的默认来源以及实际主令牌对象保护。 [TOKEN_DEFAULT_DACL](https://learn.microsoft.com/en-us/windows/win32/api/winnt/ns-winnt-token_default_dacl) · [OpenProcessToken](https://learn.microsoft.com/en-us/windows/win32/api/processthreadsapi/nf-processthreadsapi-openprocesstoken)

## 已排除的共享掩码及启动取证条件

本机 `Windows Kits 10.0.26100.0\um\winnt.h` 的 `0x0800` 在进程上为 `PROCESS_SUSPEND_RESUME`，在线程上才为 `THREAD_QUERY_LIMITED_INFORMATION`。`0x1000` 在进程上为 `PROCESS_QUERY_LIMITED_INFORMATION`，在线程上为 `THREAD_RESUME`。因此，把两个对象的查询位做并集后共用给普通主体，会在另一类对象上赋予额外控制。若共用令牌默认 DACL，不能把这两个掩码习惯性地贴入同一 ACE。需要按对象类型使用明确出生描述符，或用共同的等待／读控制位保护默认对象并另给受信持有人窄观察柄。既有 `SelectRecipient` 须由提升 Worker 对 Supervisor 获取 `PROCESS_DUP_HANDLE`。普通同账户旁支的拒绝与实际已认证 Worker 的允许都须各自取证。 [Windows SDK 常量](<C:/Program Files (x86)/Windows Kits/10/Include/10.0.26100.0/um/winnt.h:12679>) · [现有 SelectRecipient 路径](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_RUNNER_V9.ps1:754)

用相同 Owner Rights 条目对照 `0x121800` 与 `0x120000` 两份共同默认描述符。前者的内存校验结果允许 `0x0800` 和 `0x1000`，后者拒绝这两个位，同时保持 `READ_CONTROL` 和同步。两份均拒绝 `WRITE_DAC`。默认描述符采用安全交集时，不能假设普通对等主体仍能按需打开某个特定的窄查询柄，必须由独立权源交付或按对象授权。

当前正式启动票仍缺以下连续事实，任何缺失均不交出可写回执：

1. **真实受信创建者与初始保护。** `CreateProcessW` 和 `CreateProcessAsUserW` 支持出生时分别给出进程和线程 `SECURITY_ATTRIBUTES`，原创建进程和线程宽柄的保管仍需独立绑定。已记录的 a1887 提升入口没有证明可用的 `SeAssignPrimaryTokenPrivilege`，不能把 `CreateProcessAsUserW` 当作现机已证路径。`CreateProcessWithTokenW` 不接收这两项参数，旧调用及仅做挂起后回读不足以证明从出生起的保护。 [CreateProcessW](https://learn.microsoft.com/en-us/windows/win32/api/processthreadsapi/nf-processthreadsapi-createprocessw) · [CreateProcessAsUserW](https://learn.microsoft.com/en-us/windows/win32/api/processthreadsapi/nf-processthreadsapi-createprocessasuserw) · [既有主令牌权源读回](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_LAUNCH_ENTRY_DECISION_V1.md:18)
2. **默认对象及令牌保护。** 真实监督进程如采用已授权的私有普通主令牌副本，须另证出生路径使用的实际对象安全描述符、后续线程默认 DACL 和实际主令牌对象 DACL，从一开始排除待测试的同账户修改权。仅设置默认 DACL 或按同一 SID 判断成功不足。正向要保留 Worker 的窄复制能力、独立观察与进程终结能力。ObserverBefore 与 ObserverAfter 仍应使用真实核验的普通观察者令牌，不能只凭同 SID 把受约束监督者令牌当作原令牌。 [DuplicateTokenEx 的对象属性](https://learn.microsoft.com/windows/win32/api/securitybaseapi/nf-securitybaseapi-duplicatetokenex) · [令牌默认 DACL](https://learn.microsoft.com/windows/win32/api/winnt/ns-winnt-token_default_dacl)
3. **联合计费与真实验收。** 在 857 次条件工作基数的余量里，实际入口仍须支付所有添加的创建／恢复、边界回读和失败关闭。未有合格创建者、权源及出生路线时不冻结运行 argv，亦不移用旧货票。真正的四阶段运行仍需按各自角色取得原句柄证据、双路 EOF、同物发布及新进程的三态消费证据。 [原调用和字节余量](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_R2_SOURCE_REVISION_REQUEST_V1.md) · [原四阶段合同](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_PREPARE_AND_LAUNCH_READINESS_V1.md:50)

对照的固定输入为同普通所有者、只给读控和有限观察权的安全描述符，度量是两类对象的 `WRITE_DAC` 是否可获。不显式限制 owner 的默认方案在本例两类都允许。成熟的 `OWNER RIGHTS` 方法在两类模型都拒绝。该证据用来修正工程验收范围，没有提出超越成熟通用方法的新机制；本次只读诊断未写项目源码。真实 Supervisor、四阶段、凭据读取、实际 ACL 或令牌设置、发布、账户和服务变更均为零。
