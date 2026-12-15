# CC02 挂起创建的原进程与原线程

## 可证伪的分离声明

输入族为 `CreateProcessW(CREATE_SUSPENDED)` 返回的原进程句柄、原线程句柄、PID 和 TID。具体实例是创建和接收在同一同步程序集内完成，Receiver 得到创建者原样保有的四项。度量为重复发出的查询数、可传入的句柄来源、错误配对的拒绝和是否越过恢复门。

接受任意调用者所供两柄的强常规方法必须实查 `GetProcessId` 和 `GetProcessIdOfThread`。现有 V18/V13 即使持有同一次内核创建的原始四项，也发出这两次再查。候选只让内部已创建入口接收由真实 `CreateProcessW` 构造的同一结果对象。它的实例字段不对外改写，预测正常内部入口省 2 次。外部调用入口仍需两项独立查询，错 PID 和错线程配对仍应拒绝。成熟的有来源约束的创建结果可达到同一效果。若候选能从任意原始值构造已创建对象，或移除了实际出生、映像、主令牌、Job 或双路 PID 检验，则拒绝。

公开对照只创建自有无业务的挂起进程，验证内核返回的四项、不同原线程的拒绝和真实退出。保护区与正式额度不进入对照。

## 结果与计费

用候选的实际 `CreateProcessW` 工厂创建两份自有挂起夹具。额外实查两组 PID 和 TID，与内核创建返回的原始字段相符。已创建路径核验原始对象引用，发出 **0** 次重复查询。同一对柄从普通入口接受时实查 **2** 次、8 请求字节。错线程在两条路径均拒绝，分别计 0 次及 2 次。已创建结果只可领取一次。原句柄核最终实际退出 11 与 12。 [原始回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_ORIGINAL_WORKER_PAIR_ACTUAL_V1.json)

Entry V19 与 Receiver V14 联编，通过不完整范围先拒绝的负例，入口计数 0。只在真实已创建路径消除重复两次，真实出生、映像和主令牌查询、Job 和双路同 PID 核验均保留。沿上一轮已列工作 898 次，扣除这两次后为 **896／896**。实际外围保留 Supervisor 原进程句柄及完整 R1–R8 仍须同次验收。 [Entry V19](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_SUPERVISOR_ENTRY_V19.cs) · [Receiver V14](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_SUPERVISOR_V14.ps1)
