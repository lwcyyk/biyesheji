# R62 一次性启动与 PLAN 独占发布的兼容边界

**冻结 R62 的 `RUN_ALREADY_CLAIMED` 无法约束 P 的启动次数。** 它发生在 P 已经初始化并经过输入、来源及时钟准入之后，只检查输出名字的占用。若实际范围允许，标准的独占文件创建可在启动前消费一次许可，并可与同次已计费 PLAN 的真实发布合并。成立的前提是用外层一次许可的稳定身份作键、发布完成早于启动，并在任何不确定后保留占用。上一轮具名 R6 余量只有 14 字节，照现有 JSON PLAN 增加一个消费布尔字段就需 16。 [R62 原 P 入场顺序](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1276) · [原 PLAN 的具名预算](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_OUTER_RECEIPT_LAUNCH_CONTEXT.md)

## 当前目录检查发生得有多早

R62 `entered_main` 先 `admit(args)`，再取 `run_id`、构造 Meter 并检查时间，之后才根据角色进入 `controller`。`controller` 的第一步是建立 `Evidence`，后者查 `root.parent.exists` 和 `root.exists` 才创建输出目录。这可以限制成功形成正式目录的写者。已经发生的 Python 运行、输入和证书读取都早于此检查。提前创建这个 R62 固定目录还会让原运行主动拒绝，不能直接把它改作允许 P 挂起启动的外部占位。 [R62 Evidence 构造](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:394) · [Controller 第一调用](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1089)

只提取原 `entered_main`。同一个输入作用域给定两次内存投影，第一次在控制读取中 `ADMIT → MODELED_CONTROL_READ_REJECTED`，没有进入 Writer；第二次可进入 `ADMIT → METER → TIME_GATE → WRITER_CONSTRUCTOR_REACHED`。两次都没有真实 P 或 Windows 文件操作。这个对照说明若外层把输出目录当作唯一的已消费标志，准入前失败不会留下这个标志。真实一次运行合同按实际尝试及故障处理，不能因目录还未出现就自动启动同一批准。 [R58 原单次及错位时窗](D:/毕业设计/research_g2_dsat_implementation/2026-11-17_r58/R58_BARRIER_AND_TERMINATION_CONTRACT.json)

## 稳定消费键与最终输入是两项事实

若本案独立权源预先批准「同一外层许可可按规则物化一个实际目标起点」，则一次性键 `K` 必须对这一外层许可的所有准许物化保持相同。最终 `Policy` SHA 和其 `Approval` SHA 仍各自绑定本次实物。用同一个外层合成记录及同一个 `run_id`，只给 `external_start_monotonic` 分别取 `100`、`101`，得到两份不同的 Policy SHA。利用这两值生成附有 `fixture_only` 的两份普通审批形状，SHA 也不同，分别为 `6ac93e4ad744c89cb23e0cb8eec7a070f4afe0fa22dd5ab56eda97ea68f60b56`、`594aaa9f1c16e8643ba286de674fc7a299f935d4675b2d4e57c767228ca89904`。外层合成令牌的身份始终为 `4e809bdb42fc9126a5248a1a6d8b7fdb78a9f9f852dca2a9645c2ca7899c3fc7`。如果用内部最终 Approval SHA 作消费键，这两份物化会落到两个不同槽，无法为同一外层许可提供一次性的共同阻挡。此为合成信息依赖反例，未生成任何有效批准。 [R62 原整体 Policy／Approval SHA](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:208) · [原外层授权物化合同](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_EPOCH_APPROVAL_DEPENDENCY.md)

可重用现有字段的条件有两种表述。若经独立授权，一个真正的 `launch_plan_sha256` 同时是这份可消费许可的稳定身份，便可让该字段及其实际前置文件共同提供 `K`。若真实审批原文已经把唯一 `run_id` 和允许的全部物化绑定到这一许可，也可由它提供固定槽。任一表述都要用实际批准、独立读证和签发时序来证实。旧 PLAN 的 `f` 占位符和 R22 离线字段仍不构成该证据；R62 的输入 Approval SHA 持续保留真实最终原文绑定。 [旧 G4 PLAN 结构及字段来源](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_TRUSTED_HOLDER_PREFIX_AND_APPEND_BUDGET.json) · [R22 既有基线的使用边界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_R22_START_APPROVAL_REUSE_BOUNDARY.md)

## 标准独占发布的条件证明

在明确采用此种批准语义的计划中，`CREATE_NEW` 对外部私有根下、由 `K` 唯一确定的同名文件执行创建。标准 Windows 接口在对象已经存在时拒绝创建。要用于本案，须确保真实合法启动者共享**同一个**稳定、除合法证据保存外受保护的命名空间。实际准备角色在最终输入和真正批准（含使用此文件消费授权的明示条款）就绪后，独占创建并确认授权作用域、同一 File ID、真实签名、写入和同步。只有**亲自成功完成这次创建**的实际持有者，才可在原窗口启动一次。后来读取或验证存在的旧文件只证明存在既有消费或未知状态，沿真实观察和清理收尾，不重新启动。 [Microsoft `CREATE_NEW`](https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-createfilew) · [已有一次性消费模式](D:/毕业设计/auth-lifecycle/src/auth_lifecycle/online_state/dsat_authority_live.py:387)

证明如下。若同一个 `K` 有两个合法实际启动，它们分别须在启动前成功独占创建该唯一对象。第二次创建之前，第一次对应的同物槽在合同要求的恢复模型下仍存在。第二次因标准 create-new 语义不能成功。这与两个启动均持有效新消费相矛盾。在槽可能半写、签名未确认、启动调用回执丢失或 effect 未观测时，仍保留该槽并登记 `UNKNOWN`。合法恢复可以调查已存在的进程和同物证据，不能重新消费或清除迹象来改变结果。此证明条件还包括跨批准故障模型的持久保存、无回滚或替换，以及实际所需的外部保护权限。没有证明这些实际事实时不能登记当次可用。 [原 CC02 的消费与终态恢复义务](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/EXECUTION_LOG.md:608)

编译和执行衔接有一条必要前提：此具体 PLAN 的独占发布必须发生于**最终实际批准就绪之后、启动 P 之前**。若静态 G4 PLAN 原已因准入准备被签发或写入，就不能把它追认为后来真实批准的消费。若同次故障导致保护槽存在但最终启动前无法核定完成，状态仍按未执行或不确定保留。已有日志或文书无法为自己提供不存在的物理权限。 [实际起点与先批原文的时序](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_EPOCH_APPROVAL_DEPENDENCY.md) · [原真实唯一启动规定](D:/毕业设计/research_g2_dsat_implementation/2026-11-17_r58/R58_BARRIER_AND_TERMINATION_CONTRACT.json)

## 同一具名预算的净成本

沿已有 960 字节的未来 PLAN 算例及 14 字节的当前 R6 余额。若真实批准的同一正文、签名原来就将包含稳定 `K`，且明确将那一份独占发布用作本次一次性消费，兼用该事实不增加正文。新增实际文件调用、身份、权限、锁、同步、权源和失败报告仍按原预算单位各付。以下是用旧 `canonical` 和完整同阶段字段精确计得的另外两项变动。 [原 960 字节条件表](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_OUTER_RECEIPT_LAUNCH_CONTEXT.md)

| 相同 PLAN 的布局 | 条件新增正文 | 14 字节余量结果 |
|---|---:|---:|
| 现有已授权字段已经可证稳定身份，且同物发布正式消费 | 0 | 余 14，其他费用另计 |
| 额外加 `consumed:true` | 16 | 缺 2 |
| 额外加 `authorization_sha256` 的完整 64 字符值 | 90 | 缺 76 |

一个字段自身的合法语义由该次授权和实际文件保护决定，字段短或省略都不产生资格。若两份同物原证据不允许兼用，当前具名容量无法直接容纳原 R22 的独立 391 字节初始行，必须按新真实分支合账。未部署候选或重写任何旧审批，同时保留实际可失败的时钟、ACK、源和故障全域责任。 [原 R22 初始行价格](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_R22_START_APPROVAL_REUSE_BOUNDARY.md)

`R62_ONE_SHOT_REQUIRES_STABLE_AUTHORITY_KEY_BEFORE_P_OUTPUT`。下一项核定实际外层权限是否允许在同一新 PLAN 签发阶段绑定唯一消费身份，并证明停机或回执丢失后仍保留跨进程槽。此证明只涉及现有标准抽象和纸面预算，没有实现候选、创建正式文件、签发权限或运行正式项目。 [当前统一状态](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/FINAL_ACCEPTANCE.md)
