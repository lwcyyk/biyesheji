# R62 晚回执分支的原件物化、归档和共存账

原晚 Receipt 算例在追加终态回执和 PLAN 时钟后，累计写入只余 **14 字节**。该余量已计一次 CC02 归档写入，同时假定 Policy／Approval 原件已在场，未计本案新生成的原件文件。采用两个独立物理步骤，即先在计费期内新写完整两份原件，再把它们写入归档，保持同一具名预留会超出 **127,986 字节**。另写一份完整归档临时副本会超出 **132,082 字节**。本账判定这两种接线无法沿用旧容量证书。晚 Receipt 条件表与 765,099 字节普通 stderr 样本的正式同次可达性仍待证。 [旧一副本表](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_SINGLE_COPY_R6_R7_BUDGET.json) · [旧 14 字节余量](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_OUTER_RECEIPT_LAUNCH_CONTEXT.md)

## 1. 已付款的内容和费用单位

令 S 为 Policy 与 Approval 原件总长，C 为内联记录的空 Hex 上下文宽度，M 为逐案全部归档元数据。旧具名分支取 `S=128000,C=761,M=4096,Q=32,U=0`，沿用完整十四帧、原 stderr 单次直接留存及旧证据宽度。冻结 `SOURCE_AND_PLATFORM_LOCK.json` 的 256,761 字节是 `2S+C`。外部 CC02 的 132,096 字节是 `S+M`，覆盖归档一次落盘。同物暂存及同卷无替换发布保持同一 File ID 时只付一次正文。旧 R7 的 A 共存份额 516,857 已含原输入 S、归档 S、元数据 M 及内联记录 `2S+C`。原八项产物上界、业务帧和外部诊断各付原费用。 [冻结 A 写入和四帧预留](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1103) · [旧单写调度证明](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/EXECUTION_LOG.md:1188)

| 旧具名分项 | 累计写入 R6 | 总共存计费 R7 |
|---|---:|---:|
| 单副本主表，已含具名原 stderr | 2,053,351 | 2,050,795 |
| G4 证据预留 | 35,183 | 23,919 |
| Witness 交错预留 | 7,455 | 7,455 |
| 一次外层终态回执与一次已计 PLAN 的时钟增量 | 1,149 | 1,149 |
| 合计 | **2,097,138** | **2,083,318** |
| 2 MiB 内尚余 | **14** | **13,834** |

R6 以全部参与者的实际接受量累计，审批预留另考虑失效、短写及未知返回。R7 还须逐件核对其获准上限及完整正文。上表这里只看 R7 的总共存部分。两列各自判断。原已付时钟与回执只在同一物理写和授权予以复用时扣减。 [原 R59 资源语义](D:/毕业设计/research_g2_dsat_implementation/2026-11-17_r59/R59_EIGHT_RESOURCE_COST_AND_APPROVAL.json:191) · [G4 证据费用](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_AUTHENTICATION_AND_FAILURE_RESERVATION.json) · [Witness 预留](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_WITNESS_RESERVE_INTERLEAVING.md:39) · [外层回执](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_OUTER_TERMINAL_RECEIPT_HEADROOM.md)

## 2. 两处新增写入的可判定条件

令 `n=1` 表示在本案计费期内把最终 Policy 和 Approval 全文重新写成两份物理原件，之后另行写归档；`n=0` 表示没有这笔独立写入。令 `t=1` 表示又写一份完整归档正文加元数据的临时对象；`t=0` 表示保持旧单写。两项对应不同的实际写调用组。如果最终原件直接作为经核身份及权限的归档对象，物理上仅写一次，应按确切对象和合同重建账，并证明原选择、封存以及阶段读取的原义务均成立。当前没有该正式物化和身份的实证或批准。

在原具名分支两列且无重叠的条件下，扣除 A 后的原定其它预留为 `K6=1708281`、`K7=1566461`。保持这两个预留及其宽度假设，得到

```text
R6 = K6 + (3+n+t)S + (1+t)M + C
R7_late = K7 + 4S + M + C + t·(S+M)  [临时副本尚未释放时]
```

R7 的 S 已经覆盖原件共存。仅变更原件何时生成，不应再增加一份保留的 S。两个阶段都有复制、重写或传递时，按实际对象各自收费。R62 的最终 Policy 含实际外层起点，独立 Approval 绑定最终 Policy 原文。若拟用先授权模板、真实测量后生成完整原件的接线，必须明确新原件由谁、在何时、向哪个对象写入。模板文件、当案完整原件和归档同物各有自身计费依据。 [实际起点与最终原文依赖](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_EPOCH_APPROVAL_DEPENDENCY.md) · [R63 发布和原件恢复](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r63/R63_CC02_QUALIFICATION_AND_RECOVERY_PROOF.json:289)

| 条件 | R6 余量或缺口，取旧 S/C/M | 与晚回执重叠时 R7 的余量或缺口 | 固定 M 与其它预留时 R6 支持的最大 S，C=761 ／ C=4096 |
|---|---:|---:|---:|
| 旧场景，保管单写 | 余 14 | 余 13,834 | 128,004 ／ 126,893 |
| 新写最终原件，再写归档 | 缺 127,986 | 余 13,834 | 96,003 ／ 95,169 |
| 单独再写完整临时归档 | 缺 132,082 | 缺 118,262 | 94,979 ／ 94,145 |
| 同时新写最终原件和临时归档 | 缺 260,082 | 缺 118,262 | 75,983 ／ 75,316 |

第一行即使费用模型容许 128,004，冻结资格仍以 128,000 为界。其余点列是保持上述分支和预留时的精确整数条件，未更改资格域，也不声称存在该长度的正式输入轨迹。将模型中的 C 从 761 改付到 4,096 时，即使两笔新增都没有，旧满 S/M 布局也缺 **3,321 字节**。因此旧具名余额只支持固定 C 的证书，不能用于整个 CC01 输入域。实际较小的授权文件、时钟、外部证据或其它可证缩减可改善这些代价，须重新核验同等条件。 [CC01 冻结资格及份额](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r61/R61_CC01_APPROVAL_DECISION.md)

## 3. 临时副本何时释放只影响共存

若完整副本确实在写 P 的内联 A 之前释放，并且后续分支不重新生成副本，可以用两个阶段核 R7。最早阶段 A 至多占 `3S+2M`，包括两份原始输入的合计、归档及临时归档。之后 A 至多占 `4S+C+M`。需要分别提供早段和晚段其余内容的真实上界，使全程峰值不超过这两段上界的最大值。在旧 S/M 下，含临时副本的早段 A 占 **392,192 字节**，该段其它内容至多可留 **1,704,960 字节**。释放证明须覆盖实际对象和失败后残留。相同的早期释放仍无法减少本轮已接受的 R6 正文。 [原同物累计写入证明及反例](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_APPEND_ONLY_STDERR_ACCOUNTABILITY.md)

冻结驱动另有 `655360 + other_artifact_caps ≤ 2097152`，只检查冻结 `writer.caps` 内的其余产物。沿原分类和无重叠规划，外部费用纳入后的具名其余共存预留 `K7=1,566,461` 比 **1,441,792** 的候选固定份额多 **124,669 字节**。旧条件总和在单写时靠 A 未用余额才能成立。若正式申请要求保持 R61 的独立候选份额，就还要给外部归属及不足项单列证明。总共存留余与通过 P 内部的各文件上限是独立事实。冻结 R6 四条控制帧全长预留与旧表中四条实际控制总量 3,631 的 **111,789 字节**差也保持独立，不能由一副本路线抵销。 [冻结各产物和 payload 门](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1123) · [原分配条件](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_SINGLE_COPY_R6_R7_BUDGET.json)

`R62_LATE_RECEIPT_FRESH_INPUT_AND_COPY_RESERVATIONS_DO_NOT_FIT_NAMED_CERTIFICATE`。下一项固定最终两份原件从实际时钟到允许启动的物理调度和对象身份，逐步标明是否另写、从哪个时点纳入累计费用、临时文件能否在正式失败分支中释放，并在当前资格域重建原件、完整错误证据和四帧预留的合账。晚回执数学分支与两个 7 字节早拒绝正式观测是不同的允许范围，分别核价。本轮只读已有冻结材料及做整数复算。未读取正式原件、修改工程源码或运行任一正式目标。 [当前实际审批与运行状态](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/HUMAN_APPROVAL_BUNDLE_CURRENT_V1.json)
