# R62 主线程句柄与恢复放行的时序边界

**冻结 R62 的三个创建边都无法保证“主线程首次可执行前，创建者已收回原始宽权限线程句柄”。** 即使另外证明了进程句柄已经缩权，该顺序仍会失败。这里的结论限定于原 `spawn`、`resume`、角色入口和 Windows 公开 API 语义，适用于成功返回旧挂起计数 1 的路径。已核现有源码，正式目标进程本轮未运行。 [冻结创建](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:803) · [Windows 创建返回句柄](https://learn.microsoft.com/en-us/windows/win32/procthread/process-handles-and-identifiers)

## 两个对象与三个时点

1. `CreateProcessW` 返回的进程句柄和主线程句柄分别登记。原调用给进程及线程安全属性均传 `NULL`。微软对创建返回句柄说明为全权访问，并区分默认安全描述符和不可继承性。冻结的显式继承表只含三个标准流。原线程句柄留在创建者一侧。进程观察柄的 `GrantedAccess`、进程 DACL 或标准流继承表，均无法证明单独的线程句柄已缩权或已关闭。 [冻结登记与继承表](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:808) · [CreateProcessW 安全属性](https://learn.microsoft.com/en-us/windows/win32/api/processthreadsapi/nf-processthreadsapi-createprocessw) · [线程对象访问权限](https://learn.microsoft.com/en-us/windows/win32/procthread/thread-security-and-access-rights)
2. 每条边都在原主线程句柄上调用 `ResumeThread`。返回 1 表示旧挂起计数为 1，线程此后可执行。父角色之后才登记 `resumed`、关闭该柄，再发送 `BOOTSTRAP`。父子调度没有额外的先关后执行屏障。H_s 由 P 直接走此函数，L_s、W_s 则分别由 H_s、L_s 响应准许后走同一函数。 [冻结恢复顺序](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:852) · [直接恢复 H_s](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1153) · [H_s/L_s 处理恢复许可](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:920) · [ResumeThread 返回值](https://learn.microsoft.com/en-us/windows/win32/api/processthreadsapi/nf-processthreadsapi-resumethread)
3. 子角色启动后，先执行解析、`admit` 和原 Policy 检查，符合原条件时还会进入 Approval 读取。随后才在 `child_role` 接收并核验 `BOOTSTRAP`。已绑定到原正常路径的真实帧，可以佐证父角色先完成了本地直接句柄的关闭、再发送帧。帧的验收无法把关闭事实提前到解释器执行或 `admit`，也无法证明外部持有者的宽权限副本全部回收。 [角色实际入口](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1276) · [原读入路径](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:182) · [帧验收](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:894)

## 合法调度与故障分支

取任一原成功创建边。父角色完成 Job 检查，使用直接返回的主线程句柄使挂起计数降到零。父角色在调用真正返回后、进入关闭前暂时让出处理器。子角色可先开始执行，进入原 `admit` 读取 Policy，随后父角色再继续关闭。本顺序不需要改变命令行、继承列表、Job 成员身份或现有批准。若要求在首次可调度前收回直接句柄，则必须在恢复生效前关闭；原恢复又必须使用该活句柄，因此原程序上的这两个先后要求不相容。即使选择较晚的“进入 `admit` 前”作截止，合法调度也会让该保证失败。 [恢复原调用](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:852) · [原读入顺序的独立核查](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_APPROVAL_UNREAD_WITHOUT_RESUME.md)

更早的中断也需保留。真实恢复发生后，`native.call` 仍可能在记录返回时点或发送见证时失败。这个分支尚未写本地 `resumed=True`，也未进入名义关闭或发帧，子角色却可能已经在运行。若真实关闭随后发生、关闭记录失败，保留“物理关闭”和“耐久回证”的区别。只有 `ResumeThread` 的记录、没有任何 `BOOTSTRAP`，或只有通用 `CloseHandle=1`，均不足以结清这两个对象的全部权限和失败状态。 [原生效果与记录先后](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:560) · [关闭记录的既有边界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_NARROW_HANDOFF_CLOSE_EFFECT_AND_DURABLE_BINDING.md)

## 正式准入应如何区分范围

| 所承诺的截止点 | 冻结路径可承担的证明 | 尚需的正式证据 |
|---|---|---|
| 首次可执行或首次 Policy 读入前 | 原路径在上述顺序下失败；单独缩窄进程句柄仍留下线程句柄。 | 若合同要求此强条件，需一条经审定、能在实际恢复前结清原主线程宽权限的路径。绑定同一线程的所有者、所属进程、实际掩码、放行以及失败后的清理。若将创建设计为受信者可临时持有宽权，则应单独审批该权限窗口、角色和截止点。 |
| 同一角色接收并接受真实 `BOOTSTRAP` 前 | 在已核准、正确来源的正常分支，原逻辑顺序支持本地直接主线程句柄已关闭。 | 当次关闭及源绑定、外部别名、失败停止、真实 Job 归属和完整取证。该截止只覆盖 `child_role` 的认证，独立的早期原件读门仍沿原合同验证。 |

微软为恢复操作要求 `THREAD_SUSPEND_RESUME`。在继续用原创建接口并采用“先取得一个经核的窄权限线程引用、独立关闭原柄、恢复后关闭窄柄”的条件路径下，相较原只关闭一柄，成功路线上至少增加一次取得和一次额外关闭；先同物核验时至少同时持有两只线程句柄。工件、实际访问及独立返回记录另计。这个局部并存不能直接加到既有全案 R3 峰值，须按与进程窄柄、标准流、Job 引用和观察者的实际重叠复算。尚无正式候选源码或实施批准。 [恢复操作权利](https://learn.microsoft.com/en-us/windows/win32/api/processthreadsapi/nf-processthreadsapi-resumethread) · [原创建者宽进程权限](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_CREATION_RETURN_HANDLE_AND_PHASE_SCOPE.md)

`R62_PRIMARY_THREAD_CLOSE_AFTER_RESUME_STATIC_CONFLICT`。此前 V3 证明范围是一件合成样本的受限身份、进程描述符、同进程终点及安全保管。此前自进程测试只读取了进程句柄权限。本次证据为冻结源码和 Windows 合同的静态推论，未实测 R62 主线程的授予掩码，也未改变 CC02 正式角色审签。后续正式 R62 批准应写明在首次执行、原件读入、协议放行三处中，哪一处是线程宽权限的收回截止点，并列明每条真实创建边的持有人及收回见证。 [V3 合成证据](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SCOPED_WRITER_V3_ACTUAL_DECISION.md) · [自进程权限实测](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_R62_SELF_PROCESS_GRANTED_ACCESS.json)
