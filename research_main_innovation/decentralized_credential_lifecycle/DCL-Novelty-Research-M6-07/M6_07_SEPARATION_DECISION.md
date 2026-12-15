# M6-07 分离裁决

2026-11-18，Asia/Shanghai。**本阶段结果为 `SECOND_FAILURE_DOMAIN_NOT_AVAILABLE`。** 已配置 SSH 别名提供了后续目标线索，当前证据未能验证其中任一真实储存后端可独立失效并获准进行 DCL 实验。完整双故障域对照与正式 `I_AB_EXTERNAL_STORAGE` 尚待建立。M6-06 的 `M6_06_EXPERIMENT_COMPLETE` 指本机实验验收，本机 24 个场景保留原适用域。 [只读故障域审计](<D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-Novelty-Research-M6-07/M6_07_FAILURE_DOMAIN_AUDIT.md>) · [M6-06 本机输入族](<D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-Novelty-Research-M6-06/lab/evidence/I_AB_FORMAL_LAB_PRODUCT_V6.json>)

## 唯一指标与计费资格

`CROSS_DOMAIN_DURABLE_COMMIT_COUNT = UNKNOWN`。只有一条提交同时绑定独立且合格的试验域、原生事务身份、原生回执或审计，以及共同持久合同所需的故障后证据，才能纳入同一 lineage 的计数。同域同事务内合并的状态更新按该事务计一次；满足合同的持久准备和事务式重试照计。

| 层次 | 可采用的证据 |
| --- | --- |
| 本地逻辑提交 | 在对应进程或应用中观察到效果与业务状态。 |
| 数据库事务提交 | 按原生事务或 WAL 序号、提交记录与读回指认边界。 |
| 跨域持久提交 | 将合格域里的原生事务纳入同一双域 lineage，且有共同故障合同所需的确认与恢复证据。 |
| 物理持久化 | 绑定设备、写入确认边界和约定设备故障下的存活状态。保证只覆盖实际证据支持的故障类。 |

历史 7 个逻辑边界和 15 个队列 WAL 批次各依其原件使用。运行时同步刷新或 HTTP 成功未单独满足跨域计费资格。 [M6-06 分离裁决](<D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-Novelty-Research-M6-06/M6_06_FINAL_SEPARATION_DECISION.md>) · [M6-04 计费合同](<D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-Novelty-Research-M6-04/M6_04_FINAL_SEPARATION_DECISION.md>)

## 条件性必要下界与等成本反驳

取一个公开成功的轮换，初态为 A 的旧版本和 B 的旧引用，成功态要求 A 写入真实的新版本以及 B 写入包含该原生写入 ID 的新引用。对双方约定，每个目标状态仅能由其所属独立域的原生事务生成，两个原生效果各自须通过同一持久合同验收。在这些前提下，对任何满足成功合同的正确策略都有 **至少 2 个合格业务提交**，每域至少一个。条件成立性取决于远端真实应用与存储证据，数字 2 是纸面必要下界。额外调度、回执、审计与重试的上界尚待取证。

同一具体输入和相同故障前缀下，若候选仍采用成熟 A 先行路径，G* 可以使用同一 CAS、等待和验证真实 A 回执、同一 B 文件 SHA 前置条件，以及同一复验及重试规则。对两侧的原生非确定性选择建立逐步配对，则对应的原生写入和副作用相同。设 P 为这条成熟路径，在 P 符合新故障合同的范围内，G* 可选的复制策略成本等于 P，因此其最优成本不高于 P。该反构造已在 M6-06 的本机范围支持 `COVERED_BY_G`，新环境的完整实测成本与所有正确策略的更强下界仍待证。仅比较使用不同同步、回执或故障容忍条件的两个流程没有共同计费前提。 [M6-06 分离裁决](<D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-Novelty-Research-M6-06/M6_06_FINAL_SEPARATION_DECISION.md>)

原候选继续为 `COVERED_BY_G`，外部新范围的严格分离待证，`STRICT_SEPARATION_INSTANCES=0`，`IMPLEMENTATION_GATE=CLOSED`。待具名第二故障域验收后推进 M6-08。 [双故障域测试准备](<D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-Novelty-Research-M6-07/M6_07_EXTERNAL_STORAGE_PLAN.md>) · [第二故障域输入表](<D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-Novelty-Research-M6-07/M6_07_SECOND_DOMAIN_REQUEST.md>)
