# P2-7完整原文与保真义务审议

## Material Passport

DCL-R6-FO-P2-Principles-Approval；P2PR/review-1；2026-11-17，Asia/Shanghai。ANALYZED：逐条源文本审查及三条一致性分析，方法由当前会话执行，外部独立复核与动态资格证据均为0。原JSON/Markdown全文、精确UTF8字节区间及SHA-256已绑定；原条款和历史批准记录保持。本轮新增代码、输入物化、模型/REF/变异/重放/WSL/平台查询、T0和预算账均为0。

## 完整冻结原文

源：[FO_P2_7_9_12_APPROVAL_TEXT.md](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-M1M5-Decision/FO_P2_7_9_12_APPROVAL_TEXT.md)，源文件SHA-256 `b87511855fdca8f0eb15e1d620db7e3e50b20152ba089dbc2c229fa583eb6f02`；UTF8字节区间[803,2200)，源行9至28。

以下区块逐字取自源文件，保留原换行和原表述：

```markdown
## P2-7：lossless证据范围

**原合同：** L01-L06保留输入/源/身份、两时间戳和失败事务、原返回结果、选定oracle以及原始流/资源/退出；D01-D03为可重算视图。

**提交条款：** 仅真实完整原件支持完整证据结论。原件允许有可用性核验的不可变raw引用；可逆codec须证明逐字节恢复。超额或采集失败仅确认实际保存前缀及缺失范围，证据轴记INCOMPLETE/UNKNOWN。

**保持式：** 原字节/身份/访问顺序及失败事务保持；F4原API的policy_records hash仍按原字段保留；新增全trace另审；重新运行模型属于新计量与许可工作

**明确排除的行为：** 丢弃时间戳、stderr、失败事务；以hash替代缺失raw；截断后宣称完整lossless或PASS

**适用范围：** 相同92输入的FORMAL_ONLY未来限定尝试；完整成功保真义务保持。

**信任前提：** 批准源/格式可用，可信collector实际捕获；全故障下完整留存能力另有前提。

**失效条件：** 原件缺失、解码不可逆、临时原件未入账或scope静默减少。

**审批者确认的决定：** 批准成功证据范围与失败前缀/UNKNOWN处理；任何“所有故障下全部已发字节必保留”承诺须另证发射/在途/物理存储界，本条不授予该保证。

状态：READY_FOR_USER_APPROVAL；本阶段未代签。

```

区块SHA-256 `64e357e3d2d26790095e7b34b776b469717c20a738c2f746a10523e5cc4edf5f`。JSON正式源完整文件SHA-256 `2bfe6129c85b0442f8fb81d9b3fa0c7167bc347309d18109086b622c9976f2bb`；该条JSON对象原始字节SHA-256 `dae6905121a6e0ab6a5ed241f985322639fc755f6f13fe10af276a459366af97`。精确JSON对象及全部冻结状态字段见[P2-7.EXACT_OBJECT.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-P2-Principles-Approval/sources/P2-7.EXACT_OBJECT.json)；提取锁：[EXACT_SOURCE_LOCK.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-P2-Principles-Approval/evidence/EXACT_SOURCE_LOCK.json)。


## 独立条款审议结论

推荐APPROVE_RECOMMENDED，仅限[SCOPE_AND_EXCLUSIONS.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-P2-Principles-Approval/evidence/SCOPE_AND_EXCLUSIONS.json)的P2PR-SCOPE/1。当前user_decision=UNDECIDED；approved/user_approved/effective/runtime_enabled全部false，批准证据null。此处“独立”表示先按本条自身义务判断，再与其他两条合成；未声明外部审查独立性。

|必要证据|冻结依据|保真义务/审查结果|
|---|---|---|
|冻结模型输入原始字节|L01|原92JSON原字节；可用原件引用需核验来源/大小/hash/实际可读性|
|必须模型结果|L03/L04|按冻结API实际返回字段/轨迹/顺序保存，结果保真与整体验证成功分别判定|
|访问计量|L02|顺序journal、counter/intent和真实计费原件；歧义事实保留|
|PREPARED/COMMITTED|L02|两事务行/失败尾、事务身份和顺序保留|
|失败事务|L02|未完成/损坏/失败预留原始字节保留，已修复内容无法覆盖原始事实|
|时间戳与身份|L01/L02/L06|原两个事务时间戳、批次/运行身份与动态观察字段逐字节保留|
|原始stdout/stderr|L06|binary先于decode保存；prefix记为部分证据，缺失raw阻断完整结论|
|变异/REF结果|L03/L04|源API的policy_records hashes本身是原字段；未返回的transient trace不能声称已保存|
|必需反例|L03/L04|原输入/参数、原轨迹state/event顺序及重放结果保留；额外重跑另需计费/许可|
|完整性绑定|L01-L06|原件可用性+身份/源/输入/结果/交易绑定；hash可校验存在原件，不能替代缺失原件|


L01–L06是必须保留的原件范围。原输入/源可用不可变raw引用的前提是原件真实可用并核验绑定；独立hash无法承担缺失内容。F4源API原本返回的policy_records hash仍按原字段保存；原API未返回的transient全trace不会被追认为已经保留，新增trace义务另审。

D01 SHA/size/set/CRC、D02原始结果之上的确定性表格/coverage视图可在原件可用时重算，重算工作量/权限仍须计入对应合同。D03涉及格式变换，只建立逐字节恢复的必要证明条件；本轮排除新journal、新codec、新压缩机制与原字段删减。重新运行模型/REF属于新的业务执行及计量许可。

“超额或采集失败仅确认实际保存前缀及缺失范围”仅描述已发生故障的可见事实；完整证据资格仍要求原范围全部原件。该句不授予主动截断、丢弃stderr、时间戳或失败事务的权限。即使存在可核验prefix，未保存部分的完整性和持久留存仍保留UNKNOWN，完整PASS被阻断。

源上下文精确原文：若旧lossless被解释为“任意故障下所有已产生raw必完整保存”，P2-7包含对失败前缀/UNKNOWN适用条件的明确澄清或合同变更请求；该新解释当前也待批准。对应字节保留于[APPROVAL_EFFECT_CONTEXT.ORIGINAL.md](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-P2-Principles-Approval/sources/APPROVAL_EFFECT_CONTEXT.ORIGINAL.md)。此次范围排除任何削弱原lossless义务的变更。READ1原约定原文为“该条件性结果留存语义未承诺任意故障下必能保存，B1的关闭可用性义务仍独立。”该上下文支持将故障prefix视作不完整事实，完整保真义务保持。

因此本条在当前受限审批范围内保持原义务。若用户希望批准具体格式、输出处理/截断或不同故障留存承诺，需另行明确对象与变更；本签署选项没有包含这些效果。完整10项review见[P2_7_OBLIGATION_REVIEW.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-P2-Principles-Approval/evidence/P2_7_OBLIGATION_REVIEW.json)。

FO-P1=USER_APPROVED_SCOPE_ONLY；FO-P2=BLOCKED_NOT_EFFECTIVE；FO-P3=PREPARED_NOT_SUBMITTABLE；FORMAL_ONLY_RESOURCE_GATE=NOT_OBTAINED；FORMAL_ONLY_STATUS=UNRUN_PERMISSION；PASS_FORMAL_ONLY=[]；RESOURCE_GATE_PASS=NOT_OBTAINED；F1/F4=UNRUN_RESOURCE_GATE；PASS_BOUNDED=[]；B1_BLOCKED_BY_CLOSE_RESERVE；B_reserve/B_B1-close=null；MR_CROSS_INSTANCE_ADMISSION=PROPOSED_NOT_EFFECTIVE；STRICT_SEPARATION_INSTANCES=0；IMPLEMENTATION_GATE=CLOSED。
