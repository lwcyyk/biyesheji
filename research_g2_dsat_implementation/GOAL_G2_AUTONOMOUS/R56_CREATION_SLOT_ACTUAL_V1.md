# R56 H／L／W 创建返回槽的保留与报告

基于 V240，隔离三文件候选让 ROOT 创建 H、H 创建 L、L 创建 W 共用同一个具名 `create_guarded_child` 工程 helper。每个 Native 对象只分配一个创建槽；槽在联合额度预检前建立，记录调用未发出、调用中、明确失败返回、成功返回及两个柄已登记。第二次创建在调用前拒绝。

创建槽保有进程内 `PROCESS_INFORMATION` 结构的对象引用。回执可记录该结构的 **24 个原始字节**，统一标为未受信快照；失败或返回丢失时不把其中数值解释为句柄。只有成功返回已记录时才列出两个返回柄、PID 和 TID，且显式保留 `independent_identity_bound=false`。结构读取失败时，快照和数值分别标为 UNKNOWN，不用空值冒充成功。H 和 L 的回执、ROOT 回执各加入本角色创建槽投影，H 绑定新 L/W 的实际摘要。

## 验证范围

- 18 个内存对照覆盖 H/L/W 三种标签及预检拒绝、返回丢失、失败返回、首／次柄登记异常和完整登记。明确失败与丢失返回即使替身向原始槽填入数值，回执也不将其解释为可用柄；每条后继创建请求均在调用前拒绝。另核结构对象损坏时的 UNKNOWN 回退。
- 三个独立组件分别以 H、L、W 标签调用一次真实 `CreateProcessW`，请求挂起合成子进程；成功返回后注入首次登记异常，取得与本地结构一致的 24 字节快照。每个合成子进程在未调用 ResumeThread 的情况下被一次终止，两原柄均确认关闭。组件自己的原进程终态和双 EOF 已记录。三个标签只是夹具参数，未启动正式 H/L/W。
- 原 21 个 Subject／Oracle／case 节点、14／20 矩阵和 cap、H 的两个准入函数 AST 保持一致；新 H 的 Validator 摘要与新 L/W 原字节相符。链的其他变更范围和源码摘要已静态登记。

## 成本与未闭合项

V3 ROOT 为 **57,565 字节**，SHA-256 `6aea341779401b7c61e25897cc2f3eca2d8928d332a4fe2b650ebd9bbe09aa53`；H 为 61,357 字节，SHA-256 `14fddc883973543f8e6323c4e0cd864e901374aada94e04239de12ff2316e8d5`；L/W 为 77,415 字节，SHA-256 `94740febc89d7aff90e71536f9079b254154cc347665b57d8715cad5c2230883`。若与 V240 比较时三份源码恰各完整读取一次且其他条件不变，正文请求净增 **1,605 字节**。这不是 32 MiB 全局结论。

按紧凑 JSON 与具名最大整数宽度，成功返回的单个 `native_creation_slot` 字段加入已有非空对象为 440 字节，其中新 24 字节原始槽的 Hex 和状态字段相对无快照形状增加 134 字节；失败、其他 pending 信息、同窗缓冲及外层文件仍须分别计费。原始槽快照是内存观测，不能证明失败后已由外部保管：未登记的真实柄可能随进程终止被系统关闭，原柄关闭返回和独立观察仍待证。锁内阻塞、异常回执与完整 R1–R8、2 MiB／32 MiB 仍未闭合，候选未发布。

正式 R56 14／20、原 28／54 和正式 Native 本轮未启动；正式 Native 已记录 0 次、剩余 1 次。V228 与 V234 历史 UNKNOWN 保留，未自动重跑。

- [三文件候选及摘要](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_CREATION_SLOT_CANDIDATE_V3/source.json)
- [18 项槽与回退投影](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_CREATION_SLOT_COMPONENT_V1/projection_v3.terminal.json)
- [三项真实创建及注入登记异常](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_CREATION_SLOT_COMPONENT_V1/real_v3.outer.terminal.json)
- [来源和 AST 范围](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_CREATION_SLOT_CANDIDATE_V3/static_acceptance.json)
