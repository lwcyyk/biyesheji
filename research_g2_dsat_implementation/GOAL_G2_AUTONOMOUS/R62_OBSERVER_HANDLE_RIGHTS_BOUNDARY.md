# R62 观察句柄的等待、查询与复制权限

本轮实测 Windows 进程观察的权限分解，并查到冻结 R62 的一个可明确审查的范围差。对 W 的读取、峰值和终结观察，只需经过真实核定的查询和等待能力。冻结导入口却对 L 和 W 使用同一包含 `PROCESS_DUP_HANDLE` 的掩码。该额外位实际用于 H、L 所持 Job 查询柄的复制路径。 [此前需要独立保留的进程证据](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_JOB_ACCOUNTING_AND_PROCESS_EVIDENCE.md)

## 1. 同一个实际进程的三柄实测

在本轮普通证据进程对自身 PID **53024** 以三个明确掩码分别打开。三个真实柄都用 `CompareObjectHandles` 确认为同一内核对象。能读创建时间的两个柄均报告 FILETIME **134395397585829159**。所有句柄均已关闭。仅测试查询和零等待，没有请求复制句柄权、打开其他进程或执行目标。 [Windows 进程权限](https://learn.microsoft.com/en-us/windows/win32/procthread/process-security-and-access-rights) · [同对象比较](https://learn.microsoft.com/en-us/windows/win32/api/handleapi/nf-handleapi-compareobjecthandles)

| 打开权限 | 实际零等待 | PID、创建时间、映像、EX 内存和退出查询 |
|---|---|---|
| `PROCESS_QUERY_LIMITED_INFORMATION`，0x1000 | `WAIT_FAILED`，Win32 5 | 全部成功 |
| `SYNCHRONIZE`，0x100000 | `WAIT_TIMEOUT=258` | 全部返回 Win32 5 |
| 两位合用，**0x101000** | `WAIT_TIMEOUT=258` | 全部成功 |

有查询权的退出查询在这个仍活的普通进程上返回 **259**，不能登记为实际已终结。符合原“同一进程对象先证结束，再独立观察退出码”的顺序。另用 0x101000 在本进程上实测空 Job 参数的 `IsProcessInJob` 成功，未核验任何正式 R、O、I。如果查看具体 Job，文档还规定 Job 柄本身需要 `JOB_OBJECT_QUERY`。 [等待权限](https://learn.microsoft.com/en-us/windows/win32/api/synchapi/nf-synchapi-waitforsingleobject) · [退出码查询](https://learn.microsoft.com/en-us/windows/win32/api/processthreadsapi/nf-processthreadsapi-getexitcodeprocess) · [Job 查询权限](https://learn.microsoft.com/en-us/windows/win32/api/jobapi/nf-jobapi-isprocessinjob) · [峰值的当前接口](https://learn.microsoft.com/en-us/windows/win32/api/psapi/nf-psapi-getprocessmemoryinfo)

据此，在所列观测中，两个已核权限位联合可覆盖同一对象的身份、等待、退出及峰值查询。只给其中任一位，会缺一个已实测的必要功能。本轮留置三柄只是权限对照，正式每角色若用一个获准的合用柄完成该观测，可按一个真实柄计，不需要为这两个操作分别增加一个柄。它仍须计入对应生命周期的 R3，且实际正式角色能否取得它由其有效权限和实际保护描述符证明。

## 2. 冻结 R62 对角色的实际调用差

原 `import_process` 对 L、W 都要求 `0x101040`。在 P 的控制器中，`duplicate_query` 的源分别为 **H 的进程柄**和 **L 的进程柄**，用于复制 O、I 两个查询柄。当前源码没有从 W 的进程柄发出这一复制调用。函数对复制所得 Job 柄请求 `JOB_OBJECT_QUERY`，这限定复制结果，进程来源的 `PROCESS_DUP_HANDLE` 仍是独立的权限，不能与复制所得柄的权限混算。 [原导入口与复制方法](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:961) · [H、L 的复制调用](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1172) · [DuplicateHandle 的独立权利](https://learn.microsoft.com/en-us/windows/win32/api/handleapi/nf-handleapi-duplicatehandle)

隔离原 `import_process`，以纯内存的访问替身仅按请求集合判断是否可开。W 的给定范围仅有 `0x101000` 时，原调用仍请求 `0x101040`，因此在登记进程柄前被替身拒绝。给定原范围 `0x101040` 时才通过并核身份。这只说明若正式访问策略只授予观察权限，原 W 导入口不能直接兑现该策略；没有对真实 W 的 DACL 或权限做修改及测试。当前源码也不能对 L 一并去掉该位，L 的 I 查询复制尚需要现有路径。 [冻结原导入的两个角色](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1175)

## 3. 审签及顺序的具体影响

- 只作外侧出生后凭据、退出及峰值观察的主体，可按真实用例核定合用的只读观察权。H、L 实际复制 Job 查询柄的源端权限、被复制对象与调用者均须另证。原 V3 对受限角色访问保管端的权限拒绝仍按原方向和对象有效，不能用当前普通自身查询倒推。
- 如果 W 已创建但还未上报，实际 P 无法仅凭少了消息加回原句柄，更宽的访问掩码也不能替代已获准的真实出生事实。优先用实际创建时持有和核到同一个对象的参考，贯通身份、R5 峰值、终结和释放。空集及累计差额继续在有真实归属和作用域封闭后核对。 [先前的出生失败](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_W_BIRTH_AND_JOB_ATTACHMENT_BOUNDARY.md) · [计账与释放顺序](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_JOB_ACCOUNTING_AND_PROCESS_EVIDENCE.md)
- 对正式执行，不可为通过旧导入口自动扩大 W 的批准权。若批准明确给定窄观察策略，应把旧入口的这一实际差异提交源码和权限审查。若保留旧配置，要由真实权源证明其作用域。在两种情况下，实际 W 出生、继承、峰值和真实退出都不能由这个普通探测代签。该工作使用已有 Windows 标准接口，未宣称对强基线的新机制分离。 

下一项是按实际外层和角色权源明确每柄的可拥有者与生命周期，再把 H/L 实际 Job 查询权与 W 纯观察权分别列入批准和资源账。本轮未改源码、读取正式原件、创建任何 Job 或启动目标。
