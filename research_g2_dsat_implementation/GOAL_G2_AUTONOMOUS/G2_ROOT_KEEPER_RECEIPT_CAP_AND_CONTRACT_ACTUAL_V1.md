# V199：Root／Keeper 报告份额与字段接收候选

隔离候选让 Root 报告门和 Entry 中实际调用的 `g2_keeper_join_claimed_receipts` 共用 **131,072 字节**常量；原 2 MiB 和 32 MiB 总限保持。旧的 `g2_keeper_join_protected_receipts` 保留 107,520 字节，当前候选调用链没有调用它。候选未发布，正式资格门继续关闭。

边界对照使用两份独立新建的合成文件：131,072 字节文件被完整读取、核对内容并请求 1 字节 EOF，共 **131,073 字节来源请求**；131,073 字节文件在正文读取前拒绝。两份文件准备共写入 262,145 字节，属于本次组件费用。该对照验证长度、内容和 EOF，不验证合格 JSON、保护 ACL 或完整正式回证合入。

基于当前 Root 编码器的宽字段夹具重新计算：在 704 条报告前 trace、160 槽、18 条同物状态行以及 V196 路径与其余假设成立时，条件上界为 **131,072 字节**，包含原模型内置的 64 字节余量。更大 trace 假设仍高于该份额；真实完整路径、停止／异常和全生产者 2 MiB 账尚未证明。

Keeper 的隔离后继在同一原件摘要和保护读回声明核验后，增加成功 Root 回证字段检查：要求路径收集失败项为空、trace 门未拒绝且计数一致，并核对已完成的同物状态。24 份内存输入中，3 份有效形状接受、21 份错配或损坏形状拒绝；其中允许成功 NTSTATUS 携带非零 `LastError`，并检查时间和对象数字字符串的宽度。该解析对照尚未覆盖真实受保护报告的完整读取与合入，也未证明附加解析的时间上界。

重绑后的发行候选：S 为 263,168 字节，Root 为 240,640 字节，Entry 为 246,784 字节；Entry 相比 V198 增长 2,048 字节，SHA-256 `6db90daaff34e758046f82e8175edb1d9ec380315e16cf657382c82bcbd9a1fd`，PE 映像范围 1,454,080 字节。诊断与发行构建及入口自检通过；新映像的真实来源、File ID 和映射资源需重新绑定。

若旧来源账各包含一次 Root、S、Entry 正文读，且包含一份旧上限报告读回，其余项目不变，则三个映像净减少 51,712 字节，替换报告读回增加 23,552 字节，旧 4,733 字节条件余量变为 **32,893 字节**。其他清单、发行者、重复读回、失败与系统费用仍待计，不能将该余量用于证明 2 MiB 写入或共存。正式 Native 启动 0 次、剩余 1 次。

- [共享份额构建](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ROOT_KEEPER_RECEIPT_CAP_CANDIDATE_V1/builds.json)与[边界回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ROOT_KEEPER_RECEIPT_CAP_CANDIDATE_V1/verify.terminal.json)。
- [新增字段解析对照](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ROOT_TRACE_RECEIPT_CONTRACT_COMPONENT_V2/result.json)，SHA-256 `aaa3bc10ef200de23426b021de138fe1b2bfcbd2f6c3333cdffaffb9a1c0d07d`。
- [Keeper 后继构建](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ROOT_KEEPER_RECEIPT_CONTRACT_CANDIDATE_V1/builds.json)与[入口自检](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ROOT_KEEPER_RECEIPT_CONTRACT_CANDIDATE_V1/verify.terminal.json)。
