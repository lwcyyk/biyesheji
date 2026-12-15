# R5 生命周期峰值与 W 入 I 前的取证边界

本轮进一步核定正式 R5 的读证方式。已从实际 Win64 进程柄读回工作集及生命周期提交峰值的相应字段。另证明即使有 R/O 的全部聚合观测，也可能无法归属 W 在加入 I 前的峰值。这个结论要求独立绑定 W 的同一进程对象；对已确认依据和尚缺的真实阶段分别验收。 [R62 的配置、读回和加入前限制](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_NESTED_JOB_MEMORY_LIMIT_PROOF.md)

## 1. 实际进程计数器与原终点样本

在当前普通读证进程申请对自身的 `PROCESS_QUERY_LIMITED_INFORMATION | SYNCHRONIZE`。用同一真实句柄在 PID **42928**、创建 FILETIME **134395391024785588** 保持相合时，两次查询 `PROCESS_MEMORY_COUNTERS_EX`。原生结构宽度 **80 字节**，句柄最终已关闭，进程在查询时仍存活。

| Windows 字段 | 两次实测值（字节） | 正式取证用途 |
|---|---:|---|
| `WorkingSetSize` 和 `PeakWorkingSetSize` | 17,137,664 | 各自对应当前工作集和已报告工作集峰值 |
| `PrivateUsage` 和 `PagefileUsage` | 9,265,152 | 当前进程提交电荷，不是页面文件实际物理占用 |
| `PeakPagefileUsage` | 9,265,152 | 文档定义为该进程生命周期的提交电荷峰值 |

这些值只描述本轮普通探测进程。两次相等也没有产生峰值变化的完整实验证明。当前证据只涉及只读句柄和计数器，无其他进程或正式 P。微软文档分别定义当前提交、提交峰值和工作集，三类数值不能互换。 [Windows 计数字段](https://learn.microsoft.com/en-us/windows/win32/api/psapi/ns-psapi-process_memory_counters_ex) · [查询所需访问](https://learn.microsoft.com/en-us/windows/win32/api/psapi/nf-psapi-getprocessmemoryinfo)

另核对既有 16 MiB 只读映射实证。保留同一个进程句柄并已确认退出码 37 后，**工作集峰值为 27,590,656**，而当前工作集已是 **32,768**。这比退出前最后一次可见工作集峰值还有 4,096 字节差额。原记录的私有提交 **77,824** 是退出后的当前值，且未保留 `PeakPagefileUsage`。它支持终结后取工作集峰值的组件路径，不能据此补出该例的生命周期提交峰值。 [原同柄终结后计数](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G2_R5_MAPPED_WORKING_SET.json)

## 2. R/O 聚合无法区分 W 的出生峰值

考虑已证 R/O 继承的数学模型。W 出生后、加入 I 前，假设两条候选轨迹分别为下表。数值单位为 MiB，共享进程范围和阶段顺序完全相同。其余阶段保持相同。此为纯模型，未启动 Job 或观察到目标内存达到该数值。

| 阶段 | 轨迹 A 的 H/L/W | 轨迹 B 的 H/L/W |
|---|---|---|
| W 尚未出生 | 20/8/— | 20/8/— |
| W 已出生但尚未加入 I | 20/32/8 | 20/8/32 |
| W 加入 I 及其后 | 20/8/8 | 20/8/8 |

两条轨迹对每个时刻、每个 R 或 O 都有**相同的成员提交值多重集**。因此和、最大值、按该范围所计的峰值甚至整个对时间的聚合轨迹都能相同。可是 W 的生命周期峰值为 **8 与 32**。若给 W 的限额为 16，只有轨迹 A 合格。W 加入后当前值相同；若取证者只观察 I 成员期间的值，也不能区分。在依赖真实 I 的历史峰值字段前，仍需独立证明该字段确实覆盖之前不在 I 的区间。本论证没有断言 Windows 会如何补录历史峰值。 [Job 计数字段](https://learn.microsoft.com/en-us/windows/win32/api/winnt/ns-winnt-jobobject_extended_limit_information) · [实际源码中 W 加入的先后](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_W_BIRTH_AND_JOB_ATTACHMENT_BOUNDARY.md)

这限制了正式验收可从哪些输出推导逐角色结果。只有 P 端收到的 `CHILD_SUSPENDED`、R/O/I 的计数和某个最终状态时，须核实是否确实覆盖每个受管的角色。W 如果在归属或身份查询之前已创建但未上报，P 侧没有该角色的实际句柄和可核峰值，就不能给这段生命周期报通过。需要独立、授权的实际持有和查询。真实创建句柄及已经验证的进程身份是前提，不能改用结束后重新按 PID 查找。 [W 的部分创建与缺失报文](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_W_BIRTH_AND_JOB_ATTACHMENT_BOUNDARY.md) · [R62 原收尾关闭阶段](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1038)

## 3. 逐角色峰值与整树峰值是两项证据

若在同一批准范围内有完整记录，令各角色整个合格期间的峰值为 \(u_i\)。对同口径的非负计数，真正的同时合计峰值满足
\[
\max_i u_i \leq \max_t\sum_i x_i(t)\leq\sum_i u_i .
\]
   
单独两个角色的峰值都为 24 与 16 时，若峰值同时发生，合计可为 40；若错开发生，例如两时点分别是 24/1 和 1/16，合计峰值为 25。仅凭这两个独立峰值不能确认整树峰值就是 40，也不能用 40 去证实际超限。总和不超过目标且角色及外层完整枚举时，它可以作为同口径的保守上界。对工作集这种包含共享页的计数，若合同问的是机器唯一页量，还须采用对应的独立口径，不能从角色求和替代。

对完成后的运行，可以用**真实同一进程句柄的生命周期峰值**直接支撑逐角色回顾验收。它不能提供运行前的强制约束。已批准的实际硬限制、W 入 I 前的覆盖、P 和监督者所在的总体控制范围仍须单独证实。若要在原 `cleanup` 到达关闭后继续读回，应预先核定谁持有独立查询柄及何时归还，并计入 R3；不能在最后猜测尚有哪个句柄可用。 [R62 原先的设置及读回](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:625) · [旧 R5 值与生效位审计](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_R5_NATIVE_WIDTH_AND_ROOT_READBACK.md)

下一项是在实际已批准的 R5 与原生资格范围中明确，确认哪些进程的真实生命周期峰值由哪些现存句柄和观察点来记录，并把证据与实际结束、全量聚合及硬限额分别绑定。没有变更工程源码、创建实际 Job、读取正式原件或启动目标。本轮只读本进程及保留证据，另复算纯模型。
