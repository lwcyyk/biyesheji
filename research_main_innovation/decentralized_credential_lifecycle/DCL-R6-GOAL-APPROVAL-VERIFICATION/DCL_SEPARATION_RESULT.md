# 强基线与分离结果

2026-11-18。**`SEPARATION_UNPROVEN`，严格实例 0，`NOVEL_MECHANISM_IMPLEMENTATION_GATE=CLOSED`。** 按同 API、同故障边界、同 Gate/B 见证和同时间能力比较。G* 可使用成熟 BFT 复制、阈值签名、持久日志和工作流、内容缓存及批处理。签名及日志可认证可见事实，无法单独提供服务端隐藏状态。不存在当前可据此实现的新候选。 [冻结原生边界与 G*](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-Closure-Separation/GSTAR_MIMICRY_AND_LITERATURE.md) · [由原文支持的比较与阶段裁决](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/FINAL_RESEARCH_VERDICT.md)

## 可复核的具体代价反例

冻结 COST1 包含同先验观察的两个世界 (w₀,w₁)。先行动作只有 (a,c) 可用。动作 (c) 立即达终态，费用在两个世界均为 15。动作 (a) 的费用为 10、0，二者均返回 `same` 并到未完成态。此时唯有 (b) 可完成，费用分别为 0、10，终止之后没有额外代价。因初态非终态且先行 (a) 一步无法完成，(h=0,1,2) 的可达最优值为不可达、15、10。(h=2) 的下界覆盖所有允许的动作选择，随机混合的每个成功分支仍只能走 (c) 或 (a;b)。最小代价 10 由固定 (a;b) 达到。

按阶段分别取最大值再相加会把 (a;b) 判为 (10+10=20)。实际最坏路径费用为 `max(10+0,0+10)=10)。这是对**丢掉历史世界关联的逐阶段极大化**的有效反例，不能作为对强 G* 的分离。G* 保留相同的世界关联并以同一策略达到 10。原 DP、压缩 DP、独立参考的实际 63 个阈值也与该推导一致。 [冻结 COST1 输入](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/inputs/F4/COST1.json) · [原始比较](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-09/evidence/f4/f4_comparison.json)

## 三个可证伪架构假设的当前范围

| 输入实例及单一度量 | 候选预测 | 强基线或模型反驳 |
| --- | --- | --- |
| 同 epoch、两个已 Admit 的独立槽，度量串行 quorum 提交层数 | 一层而通用全序需两层 | G* 在批处理允许的共同子域同批提交，继续逐槽检查守卫和写入责任，同样一层 |
| 旧 Seal 至 Ready 的两个规范对象，只有一对象更新，度量跨域完整传输字节 | 只传变化对象，G* 重传另一个 | G* 已有同一合法缓存与持久证据，可用相同清单、相同变更传输并在 Ready 前重构完整状态，代价不更高 |
| 隔离时同一未 Release 的新机会槽，度量 fresh 授权往返 | 预委托令零往返放行 | 闸门无法区分远端撤销已提交与未提交的有限前缀。零往返上界会允许错误放行。既有发送权可由两边保留 |

前两项各有对 G* 的等成本见证。第三项拒绝了候选上界。旧 P0 隐藏 handler 证据也给出独立的共同不透明限制。与 AID-Guard、EffectBound 和 RQ 的原文对应仍支持条件分析，尚无能超越最强基线的工程或论文主张。研究价值可落在严格范围内的条件安全、原生不可能性反例和实测有限语义。 [强 G* 原生反证与近邻文本](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-Closure-Separation/SEPARATION_FINAL_DECISION.md) · [三项假设的输入及证明范围](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/FINAL_RESEARCH_VERDICT.md)
