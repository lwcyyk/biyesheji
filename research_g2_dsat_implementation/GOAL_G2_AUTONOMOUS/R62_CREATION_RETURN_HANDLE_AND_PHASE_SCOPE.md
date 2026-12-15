# R62 创建返回句柄与按 PID 导入的权限边界

R62 的 H_s、L_s、W_s 都由其直接父角色挂起创建。冻结代码将 `CreateProcessW` 返回的原进程句柄直接登记，并一直保留到收尾。**即使给正式子进程加上能拒绝重新打开复制权限的保护 DACL，原直接创建者仍持有另一项能力。** Windows 的普通 `CreateProcess` 合同给这个返回句柄 `PROCESS_ALL_ACCESS`；`OpenProcess` 才对其请求按对象 DACL 判定。这两条授权路径必须分开核对。 [微软进程对象和 CreateProcess 句柄](https://learn.microsoft.com/en-us/windows/win32/procthread/process-security-and-access-rights) · [前一轮按 PID 请求的能力模型](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_FULL_RESTRICTION_PROCESS_IMPORT_AND_HANDLE_ISOLATION.md)

## 冻结 R62 的实际保留和使用

- `spawn` 的原生捕获回调对返回的 process 与 thread handle 调用 `native.adopt`，随后将 process handle 存入角色记录。调用在第 **835** 行、W_s 的显式 Job 分配在 **842** 行。这些是原 AST 的实际顺序。
- 直接父角色在第 **855** 行用原 thread handle 执行 `ResumeThread`，随即尝试关闭 thread handle。原 process handle 行为不同，继续用于身份、成员、终态查询。故障时，cleanup 也会从 `native.owned` 找回那些捕获但未完整返回给调用者的 process handle。等终态查询后才尝试关闭。
- P 后来还经 `OpenProcess` 取得 L_s／W_s 的观察句柄。O 的 Job 查询副本使用 P 已持有的 H_s 进程柄，I 的查询副本使用 P 导入的 L_s 进程柄。冻结路径没有从 W_s 进程柄执行这项复制。 [创建者的登记顺序](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:803) · [线程恢复与关闭](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:852) · [收尾及角色实测](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:988) · [实际 Job 复制源](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1172)

因此，仅将拟议的窄 `OpenProcess` 描述符应用到新建对象，不能认证直接创建者也只有窄权。本轮只对冻结源码作静态提取，没有创建、打开或复制实际 R62 子进程。以下权限是官方普通 CreateProcess 规则和冻结代码的具名证据，正式若改用另外的创建接口，仍需重新核查实际返回柄上的已授权掩码、实际令牌和进入作用域的时间。未用这条文档结论代替项目的真实过程观测。

## 按用途复算的窄位宽

Windows 现有 SDK 的 `PROCESS_DUP_HANDLE=0x40`、`PROCESS_SET_QUOTA=0x100`、`PROCESS_TERMINATE=0x1` 及 `THREAD_SUSPEND_RESUME=0x2` 已只读核取。之前同对象普通试验支持 `0x101000` 的身份、查询、等待和退出观察。限于被冻结的具体函数，职责有如下候选边界：

| 直接创建或观察边 | 正常路径需要实际证明的已列能力 |
|---|---|
| P 创建 H_s，随后的 P 观察与 O 查询 | 身份、成员、等待、退出为 `0x101000`。在确实需要从 H_s 取得 O 的 Job 查询柄时，P 另保有 `0x40`，该分项合为 `0x101040`。 |
| H_s 创建 L_s，随后 H_s 的观察 | L_s 的 O 归属于出生时绑定。H_s 对 L_s 的身份、成员、恢复前复查及收尾观察的已列进程能力为 `0x101000`。P 对 L_s 的 Job I 查询复制是另一方向，另有已核角色责任。 |
| L_s 创建 W_s，加入 I 之前 | 分配 API 另外要求 W_s 上 `PROCESS_SET_QUOTA | PROCESS_TERMINATE=0x101`，I 的 Job 句柄本身要有分配权限。与已有查询和等待联合为 `0x101101`。这些额外位属于 L_s 的实际分配前缀。 |
| 已确认 W_s 同物身份并成功加入 I 以后 | L_s 的正常清理观察可用 `0x101000`。P 只观察 W_s 也有同范围依据；冻结 P 导入口仍统一请求 `0x101040`。未经授权不能把该代码差异当作已经调整。 |
| 直接父角色使用实际子线程柄 | 原恢复需要 `THREAD_SUSPEND_RESUME`，即 `0x2`。线程真实出生、最后写端／Job 与退出仍靠各自回证。 |

这些只是列出的已核调用，并非所有失败路径的批准掩码。特别是 W_s 已出生但加入 I 失败时，仅靠 I 空集不足以排除仍活的进程。需按真实 R/O 覆盖、可核停止，以及确切原进程柄得出的退出证据处理。冻结 `cleanup` 使用 Job 停止、同柄等待与退出查询，没有另行调用进程 TerminateProcess 来收回这类不明对象。 [微软分配所需位](https://learn.microsoft.com/en-us/windows/win32/api/jobapi2/nf-jobapi2-assignprocesstojobobject) · [微软 ResumeThread 所需位](https://learn.microsoft.com/en-us/windows/win32/api/processthreadsapi/nf-processthreadsapi-resumethread) · [已核窄观察](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_OBSERVER_HANDLE_RIGHTS_BOUNDARY.md) · [W 出生及加入前失败](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_W_BIRTH_AND_JOB_ATTACHMENT_BOUNDARY.md)

## 正式角色授权的后果

若 H_s 或 L_s 在信任模型中无权取得他方进程的完整控制，靠目标 DACL 无法在其作为直接创建者时保证它从未持有过宽柄。初始创建须归到已获准持有该能力的实际主体，或者正式明确将这一段纳入可信创建者职责，再证明限定交接后所有原宽柄已经关闭。若只允许狭义查询，实际留存权利应逐件回读和审计。局部观察用的新柄与原柄的同时存在，哪怕只在核对同物和替换期间，也至少多占一个进程句柄；失败时保留真实未知，不能提前宣称已经收回。

把 W_s 的候选较宽分配负责人与 P 的长期观察角色合并，容易给 P 或后继角色不必要的权限。有效审签应分别绑定 **原生创建者、受保护文件／进程的读写权持有者、W_s 的分配和观察、H/L 的 Job 查询副本来源**。这仍须与原来的阶段前拒读、已授权阶段交付、原件摘要、实际终止与 R1–R8 一并验收。待执行的单次普通加载诊断不包含这些正式权力或嵌套场景。 [此前父子限制 SID 的方向](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_PARENT_CHILD_LIMITING_SIDS_AND_JOB_OBSERVATION.md) · [正式阶段读入的现有条件](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FORMAL_INPUT_AND_STAGE_BOUNDARY.md)

`R62_CREATE_RETURN_PROCESS_CAPABILITY_SEPARATE_FROM_OPENPROCESS_DACL`。下一项需锁定正式边中哪些实际主体可以持有创建阶段的宽能力、哪些只可在出生和分配后观测，再审计二者间原柄关闭和失败责任。此次只有文档、SDK 与冻结 AST 核证，未打开其他进程、复制句柄、读取原件、修改工程或权限。 [当前独立审批](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/HUMAN_APPROVAL_BUNDLE_CURRENT_V1.json)
