# P2-12完整原文与超额/UNKNOWN审议

## Material Passport

DCL-R6-FO-P2-Principles-Approval；P2PR/review-1；2026-11-17，Asia/Shanghai。ANALYZED：逐条源文本审查及三条一致性分析，方法由当前会话执行，外部独立复核与动态资格证据均为0。原JSON/Markdown全文、精确UTF8字节区间及SHA-256已绑定；原条款和历史批准记录保持。本轮新增代码、输入物化、模型/REF/变异/重放/WSL/平台查询、T0和预算账均为0。

## 完整冻结原文

源：[FO_P2_7_9_12_APPROVAL_TEXT.md](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-M1M5-Decision/FO_P2_7_9_12_APPROVAL_TEXT.md)，源文件SHA-256 `b87511855fdca8f0eb15e1d620db7e3e50b20152ba089dbc2c229fa583eb6f02`；UTF8字节区间[3518,4780)，源行49至68。

以下区块逐字取自源文件，保留原换行和原表述：

```markdown
## P2-12：资源超额与UNKNOWN

**原合同：** 资源/域/输出超额给INCONCLUSIVE；输入/模型/差异/collector错误给FAIL；退出或原件缺失给UNKNOWN。

**提交条款：** 分轴报告execution、resource、evidence、exit。真实错误可为FAIL并同时evidence/exit UNKNOWN。任一资源超限、覆盖缺口、原件不全或退出未证即阻断PASS_FORMAL_ONLY；仅完整声明域、变异校准、独立性声明及真实资源/原件/退出都满足时可给相应有限结论。

**保持式：** 保留所有null；UNKNOWN不折叠为成功；有限结果只覆盖冻结模型和输入范围

**明确排除的行为：** 减少输入或reference范围来取得PASS；把qualification通过写成F1/F4通过；传播到C09/MR/B1/部署或原创性通过

**适用范围：** FORMAL_ONLY限定模型；原生门和B1关闭问题继续独立。

**信任前提：** 实际证据可核验，发生证据丢失时如实标明未知。

**失效条件：** 结果轴被混淆、资源违规后完整通过、旧账复用/退款。

**审批者确认的决定：** 批准上述结果分类与成功合取条件；资源数值/供应者资格、代码/执行另行授权。

状态：READY_FOR_USER_APPROVAL；本阶段未代签。

```

区块SHA-256 `b60d904dca1c0f1540302aafae1a939767767719e893f29bcb6b7b6204257516`。JSON正式源完整文件SHA-256 `2bfe6129c85b0442f8fb81d9b3fa0c7167bc347309d18109086b622c9976f2bb`；该条JSON对象原始字节SHA-256 `e8b4594162edcf7bf89552dfb3211f408a8f851f069e3ceba0cffb4ff632da9c`。精确JSON对象及全部冻结状态字段见[P2-12.EXACT_OBJECT.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-P2-Principles-Approval/sources/P2-12.EXACT_OBJECT.json)；提取锁：[EXACT_SOURCE_LOCK.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-P2-Principles-Approval/evidence/EXACT_SOURCE_LOCK.json)。


## 独立条款审议结论

推荐APPROVE_RECOMMENDED，限分轴分类、保守处理与完整成功必要条件。当前用户决定UNDECIDED，四个批准/生效标志false。execution/resource/evidence/exit的事实分别保留，实际错误FAIL可同时伴随证据或退出UNKNOWN。

|条件|原则处理|
|---|---|
|资源超额|INCONCLUSIVE资源结论/关闭准入，成功资格被阻断|
|额度不足|按原计量拒绝新许可；在途/已发额度保持已计费|
|失败事务计费|保留PREPARED/COMMITTED失败尾与原预留，不退款/重置|
|不确定消耗|按冻结保守计费/冻结规则处理，歧义标UNKNOWN；具体算法与数额未新增|
|计量器失效|停止新增准入、保留原件与计量UNKNOWN|
|输出证据不全|evidence轴INCOMPLETE/UNKNOWN，完整PASS被阻断|
|原始记录缺失|hash/默认值无法补回，原件缺口可追溯|
|退出状态缺失|exit轴UNKNOWN；缺实际见证无法报告整树退出|
|collector失败|实际故障FAIL可与evidence/exit UNKNOWN同时出现|
|supervisor失败|外层负责实际停止/见证；缺收据/原件UNKNOWN|
|停止结果不确定|保留exit UNKNOWN与停止资格未取得状态|
|UNKNOWN保存/后续证据|仅凭真实、绑定、另有批准规则的新证据更新，保留历史裁决；当前不存在自动UNKNOWN→PASS许可|


资源/域/输出超额保留INCONCLUSIVE；输入/模型/差异/collector等实际错误保留FAIL；无法确认的原件/退出保留UNKNOWN。具体结果词汇、阶段与保守计量以冻结合同为准，审议没有创建新运行时状态实现。

本条单独批准只建立分类与成功阻断原则。关闭新grant及实际停止依P2-9和既有账规则；失败事务、PREPARED/COMMITTED、已发/inflight及歧义额度按原冻结义务保留。因而独立投票不会隐含批准另一条或新的计量/恢复算法。

“独立性声明”必须与真实、已批准范围及可核验原件一致。M1 A+V1、oracle成本解释、REF实际工作及完整域证明继续独立未决；仅填写声明或默认值无法满足成功合取条件。必要条件列举也无法替代其他FO-P2强制门与FO-P3专项许可。

后续真实证据可按另有批准的状态转换规则更新相应裁决，并保留先前UNKNOWN的来源、缺口与新证据绑定。当前更新程序/新恢复许可尚未批准，UNKNOWN默认改PASS与自动退款/重启均被排除。审查12项条件见[P2_12_UNKNOWN_REVIEW.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-P2-Principles-Approval/evidence/P2_12_UNKNOWN_REVIEW.json)。

FO-P1=USER_APPROVED_SCOPE_ONLY；FO-P2=BLOCKED_NOT_EFFECTIVE；FO-P3=PREPARED_NOT_SUBMITTABLE；FORMAL_ONLY_RESOURCE_GATE=NOT_OBTAINED；FORMAL_ONLY_STATUS=UNRUN_PERMISSION；PASS_FORMAL_ONLY=[]；RESOURCE_GATE_PASS=NOT_OBTAINED；F1/F4=UNRUN_RESOURCE_GATE；PASS_BOUNDED=[]；B1_BLOCKED_BY_CLOSE_RESERVE；B_reserve/B_B1-close=null；MR_CROSS_INSTANCE_ADMISSION=PROPOSED_NOT_EFFECTIVE；STRICT_SEPARATION_INSTANCES=0；IMPLEMENTATION_GATE=CLOSED。
