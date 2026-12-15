# FO M1 A+V1 范围合同

2026-11-18。**真表决已登记，A 与 V1 的审查范围已冻结。** A 为 `A_BOUNDED_ATTEMPT_UNCHANGED92`，V1 为 `V1_EXISTING_MONITORS_REF_PLUS_OUTER_ARTIFACT_REVIEW`。范围批准和运行生效是两项独立状态。 [M1 实际审批事件](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-GOAL-APPROVED/evidence/approval/M1_APPROVAL_EVENT.json) · [既有范围说明](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-M1M5-Decision/M1_ORACLE_MODE_AND_VISIT_BOUND.md)

| 层 | 冻结范围 |
| --- | --- |
| 输入 | 同一 92 份原始 JSON，15 F1 + 77 F4，共 241,025 字节，逐项按原清单 SHA-256。没有减小输入族或替换参数。 |
| F1 | 固定已锁的 `f1_model` 转换关系及 `f1_check` 监视器。包含原九项变异和 72 个 KEY 元组，保留原 baseline/mutant 的 12k/8k soft cut。edge replay 复用同一关系并检查终态 monitor。它支持重现证据，独立性限于 monitor 与守卫分离。 |
| F4 | 继续使用原 DP、压缩 DP 与独立 TRACE-REF。包含 COST1 的累计 z+fee、CE5_FULL、G64、实际非法夹具路径、原十个变异对及每例 h=0..2、m=0..20。原策略回放和完整终止/均匀性/费用比较继续保留。 |
| V1 | 只读原始输入、输出、运行资源、stage、变异/参考、退出和清理证据。复核源、输入、执行身份与原件绑定，缺失或不一致产生对应裁决。V1 不调用第二套状态转换或重跑冻结模型。 |

访问计量按原单位归属。F1 每次 dequeue 与监视器共用该次真实预扣，edge replay 的边和末态监视器按原单位收费。每次 DP win 调用含缓存命中，TRACE-REF 每个轨迹 queue pop，输入预验每状态，KEY 每元组。参考、验证、变异及重放分别标明身份，避免重复计入相同访问或漏记真实工作。V1 的只读复核有 CPU、IO、bytes、wall 成本，完整 N_FO 仍未闭合。840,833 是旧 cut 组合的条件包络，实际全域结束和合格总账仍待证。 [既有访问账单位](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FormalOnly-Admission/evidence/VISIT_ACCOUNTING_REVIEW.json) · [92 输入清单](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/FO_INPUT_92_MANIFEST.json)

正式有限通过要求声明域实际穷尽、应有变异正确校准、独立参考依合同通过、资源事实与原始证据及真实退出均完整。预算截断与覆盖缺口保留 INCONCLUSIVE。原件、退出或故障原因未证的轴保持 UNKNOWN。真实失败与某轴 UNKNOWN 可以并存。首次可信 latch 后新增 grant 为零，在途与失败预扣保留，未确认成功的前一阶段阻断后继。失去原始字节时只能保全实有前缀。 [原首失败合同](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-P2-Closure/evidence/FIRST_FAILURE_STOP_CONTRACT.json) · [原保真义务](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-P2-Closure/evidence/LOSSLESS_EVIDENCE_CONTRACT.json)

两次已有探索实验的事实及原件仅用作相同冻结输入的只读对照。正式资格、FO-P2 数值、FO-P3、源码改动和任何新运行均依各自的后续许可。 [现有两次探索证据](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-09/EXPLORATORY_RESULTS.md)
