# 存储与退出见证最终决策

## Material Passport

DCL-R6-B1-StorageWitness-Decision；B1-StorageWitness-Decision/review-1；2026-11-16，Asia/Shanghai。ANALYZED：冻结源码、已保存执行原件、条件代数及合同裁决。本轮目标模块导入、WSL、动态故障、F1/F4执行均为0。历史观测与当前条件推论分别标注。

**唯一路线B：B1_REQUIRES_NEW_TCB_CONTRACT。当前B1_BLOCKED_BY_CLOSE_RESERVE。** 所授权的只读审查、最小需求/故障模型、强G比较和有限合同准备完成；当前合格物理provider为0，B_reserve/B_B1-close及独立Receiver退出留存provider均为null。[PROVIDER_ROUTE_DECISION.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-B1-StorageWitness-Decision/evidence/PROVIDER_ROUTE_DECISION.json)

ENOSPC反例保持为静态source-bound轨迹：main/cursor已完成时，M.abort首先为STOP_REQUEST创建新的private `.publish.<pid>.<32hex>`。零可用inode的具体模型使该open返回ENOSPC；后续Root停止尝试与必要证据留存分别裁决。本轮原生故障执行0。

现有父协调者、Receiver、systemd与host分别具备waitpid、pidfd、单位状态或WSL客户端观察能力。独立于死亡主体的观察能力已找到；覆盖物理压力且在GC/重启前完成持久保存的资格仍缺。父waitpid丢失后的精确状态继续UNKNOWN，payload组空只覆盖对应子树，原native reader的waitpid条件保持。

E域保留59次核心生产尝试/23稳定路径/47暂存创建粗界；健康Receiver串行9稳定路径的编码式新增为7419+2ΣV。T/E/V、见证/索引及实际FS分配参数未实例化，编码式无法直接授予物理保留。完整冻结域212次与normal分支各按其原适用域处理；266752预付累计写量及其中122112 journal没有重复计量。

路线B新增的是物理保留/排他与独立退出留存两项TCB责任，复用现有组件的工程选项可审议，新增资源成本待量化。标准有界WAL、保护物理区与外部observer/receipt的强G可在同条件下匹配候选，全部COVERED_BY_G，严格分离实例0，候选机制代码0。

|序号|验收问题|状态|答复|
|---|---|---|---|
|1|ENOSPC反例|COUNTEREXAMPLE|仍成立于明确的零可用inode输入；静态源码轨迹，本轮原生故障执行0。|
|2|首先缺保障的具体写入|PROVED|STOP_REQUEST首次发布先在root_private创建.publish.<ReceiverPID>.<32hex>；RootIPC106的新inode/目录metadata首先缺保障。|
|3|可信物理provider|BLOCKED|现有RootIPC/BC/预存文件/manager/host具有部分能力；当前合格物理提供者0，实际provider=null。|
|4|数据/metadata保证|UNRESOLVED|完整数据、inode、目录/rename、journal/COW/flush及host backing容量凭据缺席，数值均null。|
|5|主日志耗尽close空间|COUNTEREXAMPLE|现有close物理底线未保护，普通/外部共享写入可耗尽所需资源；主逻辑limit仅限制它自己的事件。|
|6|最小字节总界|PARTIAL|E核心稳定和staging条件式闭合，新增健康串行9路径稳定式7419+2ΣV；T/E/V、索引/见证和物理项仍null。|
|7|独立观察主体|PARTIAL|真实父协调者、Receiver、systemd和host具备不同观察能力；持续独立Receiver退出留存通道仍null。|
|8|Root死亡后的责任|CONDITIONAL_PROVED|Launcher/Root死亡时存活Receiver与kernel/systemd尝试停止；父waitpid丢失后的精确状态继续UNKNOWN。|
|9|Receiver自身退出|PARTIAL|systemd管理STOP服务、coordinator检查其存活、admin后审角色缺席；均欠当前B1独立受保留的postmortem receipt。|
|10|exit/code/group分别证据|PROVED|已逐轴区分exit、raw code/status、PID/start/boot、unit InvocationID、payload组空和持久化；当前缺项继续UNKNOWN。|
|11|ENOSPC/EIO/Root死亡保证|CONDITIONAL_PROVED|ENOSPC破坏共享发布；EIO破坏持久确认；Root死亡需存活外部执行/观察主体。停止、回收、保存与封存各有独立结果。|
|12|新增TCB必要性|PROVED|需要新增物理保留与独立退出留存的TCB合同责任；既有主体可复用的方案须另证，新增常驻进程数量尚未选定。|
|13|资源与信任成本|UNRESOLVED|新增权限/生命周期/身份/故障域责任明确；CPU/AS/任务/FD/IO/fsync/syscall/time各Δ待量化，费用不能默认0。|
|14|最强G覆盖|CONDITIONAL_PROVED|同一backend和故障模型下，预分配WAL/受保护区域+标准observer/receipt的强G可逐项匹配候选保证与资源。|
|15|严格分离实例|PROVED|严格分离实例0，预测严格差距0，全部候选COVERED_BY_G，机制实现门CLOSED。|
|16|实施阻断解除|BLOCKED|当前阻断维持B1_BLOCKED_BY_CLOSE_RESERVE；路线B决定没有授予实际provider资格或源码许可。|
|17|有限合同审批|PARTIAL|可提交scope、保留/见证职责和UNKNOWN边界的有限原则合同；所有含null的容量/部署/运行条款生效仍受阻。|
|18|批准/拒绝/保留|PROVED|建议审议有限工程原则；保留provider及全部数字；当前拒绝缺证生效、源码/服务/权限部署和动态执行；四类实际决定仍null。|
|19|路线终止|PROVED|停止原两文件直接实施与同冻结证据重复审查；选择路线B的合同准备，终止全部B1仅在用户拒绝新增TCB或新证证明不相容时另行决策。|
|20|F1/F4独立准入|BLOCKED|还需完整容量修订及256/257矛盾处置、当批版本/运行时/启动/MR/资源资格证据、300/1800时间与完整资源界、独立源码及动态许可；F1/F4保持未运行。|

本轮交付12份报告、18项证据映射、7候选provider、8类退出对象、6类observer、7类故障场景、3项候选分离审查、25条合同与20项答复。四类批准保持缺席，原256/257及MR14条绑定不变。新增合同和用户决定均为inactive草案。

10750份旧文件（9867历史+883此前交付）、64运行源/输入和4导航旧字节后缀纳入逐件交付核验。源码/机制/补丁/服务/权限改动0，WSL/动态/故障注入/F1/F4执行0，新批次/T0/预算账0。主机研究证据ZIP只承担行政研究交付，独立于runtime native/admin seal。[DELIVERY_CHECK.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-B1-StorageWitness-Decision/evidence/DELIVERY_CHECK.json)

交付后停止相同冻结证据的重复审查，等待实际provider、独立收据/留存、定量profile或明确用户信任范围的新输入。[NEXT_ACTION.md](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-B1-StorageWitness-Decision/NEXT_ACTION.md) [EVIDENCE_INDEX.md](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-B1-StorageWitness-Decision/EVIDENCE_INDEX.md)

RESOURCE_GATE_PASS=NOT_OBTAINED；F1=UNRUN_RESOURCE_GATE；F4=UNRUN_RESOURCE_GATE；MR_CROSS_INSTANCE_ADMISSION=PROPOSED_NOT_EFFECTIVE；STRICT_SEPARATION_INSTANCES=0；PASS_BOUNDED=[]；IMPLEMENTATION_GATE=CLOSED。
