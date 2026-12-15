# R62 创建者退出能证明的宽柄收回范围

**已确认的创建者退出可以证明它自身进程里的句柄已关闭，不能据此认定其他持有者的副本也被收回。** 若将“创建者先退出”用作子角色进入原准入前的宽柄收回条件，三个冻结创建关系都会与 R62 既有成功顺序冲突。P 必须完成根 Job 停止，H_s 与 L_s 则必须各自在 P 的屏障检查中仍活着。该结论不排除在它们继续运行时，通过真正可核的显式关闭收回宽柄。 [微软 Terminating a Process](https://learn.microsoft.com/en-us/windows/win32/procthread/terminating-a-process) · [现有宽柄来源](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_CREATION_RETURN_HANDLE_AND_PHASE_SCOPE.md)

## 使用退出作为独立后置证据

Windows 进程真正终止后会关闭它打开的对象句柄。若实际外层在完整范围内仍持有同一进程的可等待、可核身份原柄，可观察该对象变为终态，再凭独立证明判断创建者的句柄表已经结清。该推论有以下边界。

- 观察的是持有对应宽柄的真实创建者。固定 PID、发出终止请求或收到一次操作返回均不能替代同实体停止。仍需实际退出、边界关闭及失败证据。
- 作用范围是这个已退出进程的句柄表。外层、其他角色及被转交者若仍有宽引用，系统可以保留同一内核对象。要求整个案的宽能力收回时，需要核授权的创建、继承和复制关系。现行冻结边的有界继承信息仍需现场来源复核。
- 进程退出自身也不负责终止全部子进程。将退出证据用作已经发生的关闭事实，和用它代替整体 Job 停止、进程退出及 R3／R8 结清，是不同责任。 [微软进程退出及保留引用](https://learn.microsoft.com/en-us/windows/win32/procthread/terminating-a-process) · [原收尾和旧柄持有对照](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_NARROW_HANDOFF_CLOSE_EFFECT_AND_DURABLE_BINDING.md)

## 三条“退出先于下一准入”的不可行顺序

冻结 `entered_main` 要求角色先返回 `admit`，之后才进入 `child_role`。P 的成功路径需要经过已绑定的 H/L 出生消息、W READY、H 屏障锁存，以及分别对真实 H、L、W 的零等待得到仍未退出。控制器之后才进入能对 R 发停止的根清理。在这些实际源的位置上，分别添加“本创建者退出先于其孩子的准入”得到矛盾：

| 欲用谁退出来收回宽柄 | 原成功路径所要求的已列顺序 | 新条件与之冲突 |
|---|---|---|
| P，H_s 的直接创建者 | H_s 已准入 → P 观察 H_s 活着 → P 自身调用根 Job 停止 → P 才能退出 | 若 P 必须先退出，无法主持原停根与后续 P 取证。 |
| H_s，L_s 的直接创建者 | L_s 已准入并供后续 W 分支完成 → P 观察同一个 H_s 仍活着 → H_s 才可退出 | 要求 H_s 在 L_s 准入前退出，违反 H_s 之后仍活着的条件。 |
| L_s，W_s 的直接创建者 | W_s 已准入并报告 READY → P 观察同一个 L_s 仍活着 → L_s 才可退出 | 要求 L_s 在 W_s 准入前退出，违反 L_s 之后仍活着的条件。 |

用冻结 AST 核 `admit`、三角色分派、屏障、零等待与 `cleanup` 的先后，对三组顺序分别做拓扑检查。每条原成功子图可排程；加入对应的提前退出边后均产生有向环。源中三次零等待按角色分别观测。本证明没有把它们当作一次原子的同时存活快照，也不从某个后续退出码归因真正停止动作。结论只排除把创建者提前退出作为下一角色准入的必要前置。 [R62 阶段入口](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1276) · [原屏障和活体观察](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1202) · [原根停止路径](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:988) · [既有停止归因边界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_TERMINATION_ATTRIBUTION_AND_EXIT_CODE.md)

## 附带的 Job 最后关闭与实际父角色条件

R、O、I 的创建都设置 `0x2000`，即 `JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE`。在正常路径，P 已在恢复 W 前关闭用于 O、I 的两个查询副本。若 H 或 L 当时确实持有对应 Job 的最后一个实际引用，其提前退出会触发正常代码意图之外的最后关闭，可能抢在 P 对 R 的真正停止之前改变成员结局。若为避免这个作用而另留一个 Job 查询或控制柄，必须计入新占用与真实关闭顺序，并按新的保留情况解释原 last-close 观察。保留进程观察柄与增加 Job 柄是独立动作。这项附带后果以实际最后持有者条件为前提；上文三个顺序矛盾并不依赖这一条件。 [微软 Job 的末柄规则](https://learn.microsoft.com/en-us/windows/win32/procthread/job-objects) · [原 Job 标志](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:625) · [P 关闭查询副本](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1185)

如果把 H_s/L_s/W_s 的真实创建工作转给另一个外层进程，冻结代码还会检查 `BOOTSTRAP` 的上游角色、上游 PID 与真实 `os.getppid()`。现有外层演员仅凭文字上使用旧角色标签，无法通过这一真实创建来源。这样的新边应独立审定物理来源、父链、归属和权限，而不能直接套用当前普通诊断或既有阶段读入申请。 [冻结 child_role 的实际父役检查](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:891) · [原守卫和窄交付边界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_NARROW_HANDOFF_CLOSE_EFFECT_AND_DURABLE_BINDING.md)

`R62_CREATOR_EXIT_PROVES_ONLY_OWN_HANDLE_CLOSE_AND_BREAKS_PRE_ADMIT_ORDER`。正式候选必须在自然继续执行和仍活的信任主体边界下，独立核清直接创建所得宽柄、同物窄柄与原宽柄归属。确认创建者退出可用于失败后的部分收口，原正常前置门还须明确授权和原柄关闭证据。现有普通启动申请的范围不变。没有运行 R62、改权限、复制句柄或读取真实原件。 [当前审签范围](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/HUMAN_APPROVAL_BUNDLE_CURRENT_V1.json)
