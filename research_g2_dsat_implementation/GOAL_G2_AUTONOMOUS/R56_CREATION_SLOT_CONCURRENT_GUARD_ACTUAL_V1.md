# R56 单次创建槽并发准入修订

V241 的 `create_guarded_child` 将槽是否存在的检查放在已有互斥锁之外。对同一个 `native` 对象的两次并发调用，如果两者都在任一方设置槽前完成检查，它们可以随后依次取得锁并各自发出一次创建调用。此项是辅助函数可接受并发调用时的条件性缺口；当前正式调用链是否会出现该并发尚无证据。

在隔离内存夹具中，用屏障明确构造这一交错：H、L、W 三个角色标签分别得到 V3 **两次替身创建调用**。V4 将单次检查、槽登记和原有额度预检统一放入原 `RLock`，同一对象上的竞争调用各得到 **一次替身创建调用**，另一调用以 `R56_CHILD_CREATE_RETRY_REFUSED` 拒绝。第二条对照协调两个线程竞争同一锁；它验证该具名调度与函数返回，不能代替正式线程可达性和真实进程生命周期证明。

原 18 项槽状态投影在 V4 上通过，覆盖无额度、调用返回丢失、明确失败、两处登记异常及成功；损坏槽的 UNKNOWN 回退也通过。测试程序使用独立 Python 进程及内存替身，测试对象没有调用 Windows 创建进程接口。V241 的三项真实挂起合成创建继续作为 V3 的历史证据；本轮未重跑它们，V4 的真实创建表现仍待结合正式资格判断。

V4 ROOT 候选 **57,593 字节**，SHA-256 `9aae429be26a788ce8c59fd147ab5721a825846c85b348db1b0882151c836d5c`；比 V3 增加 **28 字节**。H 和 L/W 的原字节与 V3 分别完全一致。候选只移动锁边界内的单次槽检查及登记；其他顶层函数和类 AST 一致。锁等待时间、失败保管、初始化前来源、发行者、R1–R8 和完整 2 MiB／32 MiB 仍需同一构建的联合证明。源码尚未发布，正式 Native、R56 14／20 与原 28／54 本轮启动次数为 0；正式 Native 上次登记剩余 1 次。

- [V4 ROOT 候选](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_CREATION_SLOT_CANDIDATE_V4/root_provider.py)
- [对照程序](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_CREATION_SLOT_CANDIDATE_V4/verify_slot.py) · [测试结果](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_CREATION_SLOT_CANDIDATE_V4/verify.terminal.json) · [原始 stdout](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_CREATION_SLOT_CANDIDATE_V4/verify.stdout.raw)
