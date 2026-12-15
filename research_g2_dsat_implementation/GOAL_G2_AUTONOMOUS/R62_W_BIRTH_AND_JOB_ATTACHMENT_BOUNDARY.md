# R62 W 挂起出生到 I 归属之间的失败边界

本轮转查正式原生 Job 资格的出生阶段，刷新当前外层 Job 可见信息，并隔离冻结 R62 中 W 的创建和收尾路径。一个具体结论是：W 的物理出生早于显式加入 I。即使下游报告从未发出，仍可能已经有真实进程需要核对；只看到 I 为空无法证明该进程已退出。 [当前完整终结要求](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_R8_TERMINAL_WITNESS.md)

## 1. 当前普通外层的只读证据

对本轮普通证据进程，只读执行 `IsProcessInJob(GetCurrentProcess(), NULL, ...)` 与三项空句柄 `QueryInformationJobObject`。返回宽度分别为 **144、48、4** 字节。该进程实际属于某个 Job。可见最内层的 flags 为 **0x2800**，含 `KILL_ON_JOB_CLOSE`、`BREAKAWAY_OK`，没有 `SILENT_BREAKAWAY_OK`。活动进程限额、Job/进程提交内存限额均未启用，UI 限制为 0，当时活动进程数为 **3**。与过去在同环境层看到的主要字段相合。 
   
未查询其他进程、设置或创建任何 Job。最内层查询不能据此认证祖先 Job 或以后正式宿主的占用。同次正式签发仍须检查真实 P 的外层与可持续资源。若外层包含 P 和全部三个子角色，所需活动进程槽至少为 **4 加当时仍在其中的其他活动者**。观察时的三个成员没有绑定到将来的角色名单，也不能代入为真实 `e`。 [空句柄的查询范围](https://learn.microsoft.com/en-us/windows/win32/api/jobapi2/nf-jobapi2-queryinformationjobobject) · [已有外层容量证明](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/EXECUTION_LOG.md:521)

## 2. 冻结代码的顺序及文档义务

H 和 L 用创建时的 Job 列表。W 在 L 中的 `birth_job=False` 分支先通过 `CreateProcessW` 挂起出生，成功的回调立即登记进程和线程句柄。之后验证进程身份，显式调用 `AssignProcessToJobObject(I, W)` 并实际查询归属，`spawn` 才向 L 返回。L 的 `CHILD_SUSPENDED` 报告又在此之后，P 收到和核验该报告才发 W 恢复许可。因此从未收到报告，不能推定 W 未出生。 [出生和显式加入](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:803) · [L 发布报告](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:908) · [P 的恢复授权点](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1185)

Windows 文档说明，成功加入才受新 Job 限制，加入以前发生的内存操作不会由该 API 追溯检查。对仍待加入 I 的 W，不能用 I 的内存和成员限制证明出生期一直受控。实际 R、O 与外层所提供的约束要另证。文档也指出，确有一类加入失败会终止进程，例如超出活动进程限额。只看失败返回不能将每一种情况都登记为仍存活，也不能登记为已经退出。 [Windows 的实际加入与限制](https://learn.microsoft.com/en-us/windows/win32/api/jobapi2/nf-jobapi2-assignprocesstojobobject)

## 3. 原函数的隔离复核

从冻结源码提取 `spawn`、`cleanup` 和 `observe_exit` 等必要定义。所有系统调用由纯内存替身实现，只比较原控制流。下表的“退出”由事先声明的替身观察返回，未实测任何目标 W 或 Job 失败。

| 替身状态 | `spawn` 向 L 返回 W | L 收尾对已捕获句柄的归类 | `I` 空 | W 退出证实 |
|---|---|---|---|---|
| 出生后查身份失败，尚未加入 I | 否 | `UNKNOWN_PARTIAL_CREATION` | 是 | 否，`EXIT_UNKNOWN` |
| 加入失败，已知替身仍活且未入 I | 否 | 同上 | 是 | 否，`EXIT_UNKNOWN` |
| 加入失败，替身已终结 | 否 | 同上 | 是 | 是 |
| 加入已发生，后续归属查询失败 | 否 | 同上 | 是，替身 Stop I 后 | 是 |
| 完整创建、加入及查询均返回 | 是 | 有身份记录 | 是，替身 Stop I 后 | 是 |

五条均实际经过原代码的创建返回和句柄登记逻辑，分别模拟两个不同的加入失败结局。它们没有调用 Windows 创建、加入或终止 API。已核实原 `cleanup` 会从 `native.owned` 恢复尚未返回给调用方的进程柄，尝试观察退出。前两条中即使 Stop I 返回正常且 I 空，原代码也保留 `EXIT_UNKNOWN`，`CLEANUP_CONFIRMED` 为 false。中间两条能确认所在替身已退出，但未返回 `CHILD_SUSPENDED`，不能恢复成正常三角色验收。 [原部分创建与独立退出检查](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:988)

## 4. 给正式启动和失败归属的验收条件

- 一次实际成功的进程创建从原生回证起计入 R3 以及相关启动和恢复预算。可用报文里的三角色数只是协议前缀，不能用它减记已创建、尚未上报的进程。
- **正常分支。** 真实 P 须在恢复 W 前，核实同一进程确实属于 R、O、I，并确认 L 不属于 I。对加入前的阶段，要依赖经过核定的 R/O 及真实外层约束。
- **出生后加入前的失败。** 若证实 L 属于 R/O、适用 Windows 继承，且完整父链和创建标志排除 R 的脱离，那么从 L 出生而未加入 I 的 W 仍由 R 覆盖。P 对 R 的实际停止和空集取证可以承接这条失败路径。根链未证明、停止回证不明或 W 实际退出未获观察时，不能从 I 的空集或没有报文得出完成。 [Windows 嵌套及继承](https://learn.microsoft.com/en-us/windows/win32/procthread/nested-jobs) · [R62 对 L、W 的顺序核验](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1172)
- 已证明的 R 覆盖和真正 I 归属应使用各自独立的已授权证据。实际不可确定时保留未知和完整异常，不能自动再创建来填补缺口。 [原范围的一次性启动要求](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:303)

下一项是用这些确切出生和失败边界冻结正式 `SCENARIO` 的外层来源、实际继承链与资源观察责任。当前外层样本只读，真实 P/H/L/W、R/O/I、CC02 及回归仍未运行。本轮没有修改源码或签发 Grant。
