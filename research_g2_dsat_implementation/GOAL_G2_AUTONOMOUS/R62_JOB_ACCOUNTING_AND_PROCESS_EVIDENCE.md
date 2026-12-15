# R62 Job 累计计数、缺失出生与终态查询

本轮核定 Job 的累计计数在正式资格中能补什么证据。微软文档明确，因限额导致的加入失败也可能增加 `TotalProcesses`。因此累计数和空集可以作为核对项，不能独立证明 W 已成功加入、确切身份或已取到终点。另通过原 R62 的内存投影验证其两次查询的非原子边界。 [W 未上报的真实源码顺序](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_W_BIRTH_AND_JOB_ATTACHMENT_BOUNDARY.md)

## 1. Windows 字段与现机读证

在本轮普通读证进程，用 `IsProcessInJob` 确认当前对象处于某个 Job。两次只读空句柄的基本计账查询均返回 **48 字节**，计数均为 **TotalProcesses=3、ActiveProcesses=3、TotalTerminatedProcesses=0**。未读取成员 PID、创建或改变 Job，也没有启动任何正式进程。若存在嵌套，这只描述当前最内层。不能据此预案激活方面的 H、L、W 成员变化。 [空句柄范围](https://learn.microsoft.com/en-us/windows/win32/api/jobapi2/nf-jobapi2-queryinformationjobobject) · [旧只读外层观察](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_W_BIRTH_AND_JOB_ATTACHMENT_BOUNDARY.md)

| 字段或观察 | 可支持 | 不能独立推导 |
|---|---|---|
| `TotalProcesses` | 该 Job 生命周期的累计计账，含某类因限额失败的加入 | 一切已成功加入的确切进程身份、父链或严格的总创建数 |
| `ActiveProcesses` | 当前计账的成员 | 每个非零成员仍可运行。在文档所述的限额失败中，计数可临时升高，在进程退出且引用释放后才减回。 |
| `TotalTerminatedProcesses` | 因限额而终止的进程数量 | 全部退出数，或者“因限额而加入失败”的数量 |
| PID 列表 | 查询时的已关联列表，嵌套时包含后继 Job 成员 | 两次查询之间短暂出现的成员，以及每个 PID 的可信生命周期和具体角色 |
| Completion Port 出生／退出通知 | 可辅助独立观察及计数核对 | 无通知即未发生。微软对一般消息没有保证交付；限定的通知限额类型例外不能泛化到所有出生/退出。PID 亦须绑定真实原进程对象。 |

[R/O/I 基本计账的文档语义](https://learn.microsoft.com/en-us/windows/win32/api/winnt/ns-winnt-jobobject_basic_accounting_information) · [当前 PID 列表](https://learn.microsoft.com/en-us/windows/win32/api/winnt/ns-winnt-jobobject_basic_process_id_list) · [完成端口差异及 PID 复用](https://learn.microsoft.com/en-us/windows/win32/api/winnt/ns-winnt-jobobject_associate_completion_port)

## 2. 累计能够发现差额，无法修复角色证明

对独立核定的新建 R，初始累计值为 \(T_0\)。只有把**观察同一 Job、实际封住后继创建和加入、无跨域或回绕**证明齐备后，最后的 \(T_1\) 才能与本案计账核对。把已独立证明进程身份和该 Job 关联的不同对象数记为 \(k\)，则 \(T_1-T_0-k\) 是尚待解释的**计账差额**，不是可直接命名为 W 的已证出生次数。大于零时不得结案为各角色均已核；若为负，所见资料不一致，更不能报成功。即使等于零，早先创建而未进入 R 的对象也不受该账覆盖。

一个简化模型可见该歧义。已知 H、L，并有两个历史：
 
- W 已成功加入 R，随后因限额终止。
- W 的加入因限额失败，该尝试也进入累计计账且实际引起终止。

在文档计账语义容许的这两个模型里，最后可同为 **3 / 0 / 1**，分别是累计、当前、因限额终止。成功成员数为 3 与 2，直接减掉限额终止数不能求出成功成员数。该示例未试图复现 Windows 的目标故障。R62 正常范围在真正提交三项角色身份、其真实归属、无未核加入且源已封住的条件下，才有新 R 的三项一致性检查；一个计数不能代替这些前提。 [原上报和归属顺序](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1172) · [加入受限后的终止语义](https://learn.microsoft.com/en-us/windows/win32/api/jobapi2/nf-jobapi2-assignprocesstojobobject)

## 3. 原快照的非原子投影

提取冻结的 `Native.snapshot`、结构与空集谓词，使用纯内存替身。原函数先查询 basic accounting，随后查询 PID 列表，并将 `atomic_snapshot` 固定为 false。下列条件不假定真实 Stop R 已经完成，只用于验证**快照单独作为观察**时的含义。 [原两次查询](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:642) · [原空集检查](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1047)

| 纯投影 | 原返回 `active,total,limit_terminated,pids` | 替身第二次查询时计账 | 原空集检查 |
|---|---|---:|---|
| 稳定二项已终结 | 0, 2, 0, [] | 2 | 通过 |
| 两查询之间一项已开始又结束，第一次未见 | 0, 2, 0, [] | 3 | 通过 |
| 已知存在限额终止，但当前空 | 0, 3, 1, [] | 3 | 通过 |

前两条原观察逐字段一致，替身最终累计不同。第三条表明该空集谓词只判断当前样本。其它原谓词仍分别验收终止和进程证据。不能把这个纯例宣称为已经核定的 Windows Stop R 之后还能真实加入新成员。真正使用它时要同时核定关停结果、是否还有能够加入的调用和参与者、实际观察时点以及计数稳定。 [原总清理判定](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1055)

## 4. 对 R5 观察柄与 Job 终结的排序

完整逐角色峰值需要仍可用的同一进程句柄。在文档明确的限额加入失败情形中，真实进程已经退出，仍保有额外引用可以推迟相应活动计数的减少。因此检查顺序须把以下动作分开留证：已取得并核对准确身份、进程终结、读取有效的带身份峰值、关闭获准的观测参考及其它必须释放的参考、在封住后继加入时另取最终计账。不能用活动计数未归零独立判断进程一定还活。也不能为了得到空集而先丢掉唯一可证的实际进程身份和 R5 数值。原 R62 在 Job 快照之前尝试关闭非 Job/查询柄，正式外部额外持有者及异常仍须纳入同一 R3/R8 顺序。 [原句柄清理阶段](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1038) · [同柄 R5 现有组件](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_R5_LIFETIME_AND_PREJOIN_PEAK_EVIDENCE.md)

下一项是为正式外层定义真实的 R 账起点、封闭点和出生身份取证责任。累计只能核对实际逐进程证据，不能成为从未见出生或无法核定 W 身份的替代。当前只读现机及纯内存验证，没有改变 Job、源码、Grant 或测试次数。
