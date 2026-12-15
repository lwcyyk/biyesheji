# P2-7/9/12可单独签署原则文本

## Material Passport

DCL-R6-FO-M1M5-Decision；M1M5/review-1；2026-11-17，Asia/Shanghai。ANALYZED：只读源级/数学/合同审查；当前会话自检，无外部独立审稿或动态资格证据。原92输入/241025bytes、9相关源码、64冻结材料一次摘要核验保持；历史11731核验继承前序，上一交付154另锁，保护基线11885。模型/REF/变异/重放/WSL/平台查询0，新运行机制代码0。

**三项可单独提交：READY_FOR_USER_APPROVAL。** approved/user_approved/effective/runtime_enabled均false，user_decision=null。完整逐条审批对象：[P2_7_9_12_APPROVAL.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-M1M5-Decision/proposals/P2_7_9_12_APPROVAL.json)。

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

## P2-9：首次失败阶段屏障

**原合同：** 预检→监督资格→F1→F1独立复核→F4→F4独立复核→终态封存；可信锁存后新grant为0。

**提交条款：** failure_latch→revoke_grants→stop_worker→reap→preserve_evidence→terminal_verdict。采集与持久化贯穿整个停止过程；阶段token仅在上一阶段要求证据齐全时发放。在途额度继续收费。parent失效由PID1/group生命周期及外层观察者接管。

**保持式：** 失败后新grant和后续阶段token为0；预期mutant反例经核验可作校准成功；保留issued/inflight/失败预留；无退款、重置、自动重启

**明确排除的行为：** 以sleep或配置超时当停止硬证明；覆盖缺口后继续F4；由parent自证其死亡/退出

**适用范围：** 冻结10类失败；timeout归入limit/supervisor故障，worker异常归入model异常。

**信任前提：** kernel/PID1可信；父级fail-stop/hang由外层检测；调度时延仍待证。

**失效条件：** grant竞争、阶段跳过、幸存子进程或退出身份丢失。

**审批者确认的决定：** 批准阶段/所有者和零新grant安全规则；STOP_LATENCY_UNRESOLVED保留，具体时延/1在途值须独立数值审议。

状态：READY_FOR_USER_APPROVAL；本阶段未代签。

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

## 审批效果和其余条款

上述批准若由用户明确作出，仅建立相应原则政策。若旧lossless被解释为“任意故障下所有已产生raw必完整保存”，P2-7包含对失败前缀/UNKNOWN适用条件的明确澄清或合同变更请求；该新解释当前也待批准。P2-9的零新grant规则与停止时延硬保证分别判定，STOP_LATENCY_UNRESOLVED继续保留。

A类为P2-7/9/12；B类P2-1/2/3/4/5/6/8/10/11仍待数值/资格。C类作为正交的独立实施许可维度，原则审批和数值审批都无法代替代码许可。全部12项实际激活仍须真实供应者、锁和资格凭据，整体FO-P2维持BLOCKED_NOT_EFFECTIVE。

[P2_TWELVE_CLAUSE_CLASSIFICATION.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-M1M5-Decision/evidence/P2_TWELVE_CLAUSE_CLASSIFICATION.json)；申请A：[REQUEST_A_CONTRACT_DECISION.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-M1M5-Decision/proposals/REQUEST_A_CONTRACT_DECISION.json)。

FO-P1=USER_APPROVED_SCOPE_ONLY；FO-P2=BLOCKED_NOT_EFFECTIVE；FO-P3=PREPARED_NOT_SUBMITTABLE；FORMAL_ONLY_RESOURCE_GATE=NOT_OBTAINED；FORMAL_ONLY_STATUS=UNRUN_PERMISSION；PASS_FORMAL_ONLY=[]；RESOURCE_GATE_PASS=NOT_OBTAINED；F1/F4=UNRUN_RESOURCE_GATE；PASS_BOUNDED=[]；B1_BLOCKED_BY_CLOSE_RESERVE；B_reserve/B_B1-close=null；MR_CROSS_INSTANCE_ADMISSION=PROPOSED_NOT_EFFECTIVE；STRICT_SEPARATION_INSTANCES=0；IMPLEMENTATION_GATE=CLOSED。
