# R62 嵌套 Job 的角色内存与上限回证

本轮核定完整 Native 的 R5 资格。冻结 R62 写入统一单进程提交限额，`verify_job` 的检查不足以读回这些限额。另给出固定 R/O/I 关系能表达的逐角色限额形状，以及 W 加入 I 前的额外职责。没有修改源码或运行任何原生 Job。 [原 W 出生边界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_W_BIRTH_AND_JOB_ATTACHMENT_BOUNDARY.md)

## 1. 真实源码写了什么，原检查接受什么

冻结 R62 的资源格式接受每角色正整数 `working_set_bytes`、`commit_bytes` 及一个 `tree_commit_bytes`。`Native.job` 将三个 Job 的 `ProcessMemoryLimit` 都设为所有角色额度的最大值，连排除在 R 外的 P 也用于取该最大值。三者的 `JobMemoryLimit` 也都设置为同一份 tree 额度。Windows 将这些字段定义为**已提交虚拟内存上限**，且依相应限制位生效。原代码没有用这两项配置工作集上限。 [R5 原输入字段](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:286) · [三层 Job 的设置](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:625) · [Windows 提交内存限制](https://learn.microsoft.com/en-us/windows/win32/api/winnt/ns-winnt-jobobject_extended_limit_information)

用冻结原函数及替身结构隔离复核，输入 P/H/L/W 分别 **64/32/16/16 MiB**，tree **128 MiB**。R/O/I 依次设置活动数量 3/2/1，但三者均写入单进程 **64 MiB**、整个 Job **128 MiB**、同样的 flags `0x2308`。原 `verify_job` 只判断读回的活动数量数值、kill-on-close 及两个 breakaway 位。它不判断下列替身回证差异：

| 输入给原纯比较的回证 | 实际原谓词 |
|---|---|
| 原预期数量、flags 和两种内存值 | 通过 |
| 活动数量数字正好相同，活动限制位未启用 | 通过 |
| 内存数字存在，两项内存限制位未启用 | 通过 |
| 旗标合格，但两项内存数字与配置不同 | 通过 |
| 结构中必要字段可见，但替身返回长度为 0 | 通过 |
| breakaway 位意外开启，或活动数量不同 | 拒绝 |

最后两种是阴性对照。上述为受控替身比较结果，不主张 Windows 会在成功的真实查询中返回这些不一致字段。它证明只记录 `verify_job` 返回通过，并不能逐项核证实际生效的数量、内存限制位或具体额度。如果另以真实 Set 的成功及受信句柄连续性作为证据，也必须明示该证据和并发写者边界。 [原读回谓词](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:636)

## 2. 固定嵌套关系可表达的额度

设已按实际证据建立子集关系 R 覆盖 H、L、W，O 覆盖 L、W，I 覆盖 W。先只考虑**已经加入**这些 Job 的各角色，其逐进程提交限制分别由已启用的 `p_R,p_O,p_I` 给出。忽略任何额外外层约束时，依 Windows 的嵌套有效限额，H/L/W 的按进程上限分别为：

`p_R, min(p_R,p_O), min(p_R,p_O,p_I)`

因此，若恰好用这些三层 Job 表达精确的逐进程额度，目标 `h,l,w` 必须满足 **h ≥ l ≥ w**。反过来，给三层分别配 `p_R=h,p_O=l,p_I=w` 即能表达任何满足条件的向量。对每项取 1 到 4 的 64 个小整数向量做独立模型检验，恰好只有 **20 个**不增向量可表示。这不要求实际提交达到上限，也不涵盖共享系统进程、工作集或操作时限。 [Windows 逐进程嵌套的有效限制](https://learn.microsoft.com/en-us/windows/win32/procthread/nested-jobs)

若只要求安全上界而明确接受缩窄，最大的分量不增安全包络为 `h, min(h,l), min(h,l,w)`。例如当期望 L 额度大于 H 时，R 的同一进程限额不能同时严格限制 H 并给仍在 R 的 L 更大空间。缩窄包络可能拒绝本来应允许的资源轨迹，不能在原有批准外自动当作等价。当前实际 R62 写的是同一个最大值，本身也没有采用上面的分角色设置。 
   
**从出生开始的约束还要再核。** W 成功创建后才显式加入 I。若 R/O 真实覆盖 L 和这段 W，它们此时共享 R/O 的按进程上限。在只靠这些不变上限的条件下，如果 `l>w`，无法同时在这段时间允许 L 达到 `l`、又以 I 的较小限额控制 W。Windows 的加入操作不追溯先前的内存动作。要么已有独立的 W 出生开销上界，要么须从正式权源证明另一种实际控制覆盖该间隙。这个结论是必要条件，没有观察到实际 W 违反额度。 [加入前内存不会被追溯检查](https://learn.microsoft.com/en-us/windows/win32/api/jobapi2/nf-jobapi2-assignprocesstojobobject) · [本项目的 W 出生与加入顺序](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_W_BIRTH_AND_JOB_ATTACHMENT_BOUNDARY.md)

## 3. P 与整个树的合计

冻结控制器验证 P 在 R 外。若没有另外已核的外层整树约束，即使独立方法已经把 P 限到 `p`，也不能把 R 的聚合额度 `J` 直接用于整个 P+H+L+W。对理想非负模型，若每个后继进程共同的实际按进程限额为 `q`，已核 R 全体可推出子树总和至多 `min(J,3q)`，连 P 的通用合计上限为 `p+min(J,3q)`。O、I 若使用同一个 `J`，在本模型里只约束 R 的子集。
   
在上述 64/32/16/16 例中，合成赋值 P/H/L/W = **64/48/32/16 MiB**。R、O、I 的提交和分别是 96、48、16，都符合当前写入的两种上限；H 和 L 超过目标额度，而四者总和为 **160 MiB**。这是对冻结 Job 限制蕴含关系的反例。它未测得 Windows 的真实并存耗用，也无法覆盖外层其他进程或任何已有更紧限制。 [P 排除在 R 外](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1145) · [两种内存额度独立作用](https://learn.microsoft.com/en-us/windows/win32/api/winnt/ns-winnt-jobobject_extended_limit_information)

下一项是在真实正式外层及每案授权中明确，用户要求的是逐角色精确额度还是经批准的保守上界，再分别核 P、W 出生段及 R/O/I 的实效内存和活动限制。完整 R5 还要核实际工作集、提交和共同的完整进程范围。当前未签发新权限、未创建 Job，也未把任何上面的数值登记为批准额度。
