# P2-7、P2-9、P2-12逐条用户决定表

版本：P2PR/form-1；审议日期：2026-11-17；当前尚待用户作出逐项决定。本表为未签署对象。

原文完整保留在各区块，任何APPROVE仅确认其在本表绑定排除范围下的原则。数值、M1模式/oracle解释、实现/权限、动态资格、资源合同生效与正式模型执行均独立。当前user_decision=UNDECIDED；approved/user_approved/effective/runtime_enabled=false；user_approval_evidence=null。空白勾选、空白署名和研究建议均不构成同意。

正式源JSON：D:\毕业设计\research_main_innovation\decentralized_credential_lifecycle\DCL-R6-FO-M1M5-Decision\proposals\P2_7_9_12_APPROVAL.json

文件SHA-256 `2bfe6129c85b0442f8fb81d9b3fa0c7167bc347309d18109086b622c9976f2bb`。

源Markdown：D:\毕业设计\research_main_innovation\decentralized_credential_lifecycle\DCL-R6-FO-M1M5-Decision\FO_P2_7_9_12_APPROVAL_TEXT.md

文件SHA-256 `b87511855fdca8f0eb15e1d620db7e3e50b20152ba089dbc2c229fa583eb6f02`。

绑定范围：P2PR-SCOPE/1；[SCOPE_AND_EXCLUSIONS.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-P2-Principles-Approval/evidence/SCOPE_AND_EXCLUSIONS.json)；SHA-256 `104a6f31d895fd6ff79bc1473e4ddbc31304871288d9e1101c6a07ed814fc9f5`。

## 本表排除的批准效果

- X01：新journal格式、原字段删减、新压缩机制、实际codec选择/部署与任何源码修改。
- X02：输出截断、丢弃stderr/时间戳/失败事务、用hash替代缺失原件，以及以部分原件取得完整通过。
- X03：M1-M5所有建议数值、CAT222/metadata/capture/parent预算、子池重分配、212MiB或256调整。
- X04：A+V1选择、新oracle成本解释/0额外语义访问、V2/V3执行与新的独立性结论。
- X05：八文件实现、原模型/driver/meter/collector/journal修改、新常驻进程、新unit/UID/系统权限。
- X06：60秒关闭已证、具体停止时延值、collector失效持久留存能力已验证、任意故障下全量raw必保留。
- X07：synthetic资源测试/WSL批次、F1/F4/REF/变异/重放、创建T0或预算账、FO-P2生效/FO-P3许可。
- X08：UNKNOWN默认改PASS、新重试/恢复许可、旧账复用/退款/重置或自动重启。
- X09：C09/MR/B1/完整部署/无限状态/原创性通过。

可信latch后新grant=0属于原则保持式；max_inflight=1、60秒关闭保证与资源profile均保持待决。故障prefix只描述不完整事实，输出截断许可及放宽原lossless义务继续排除。所有真实原件/退出/资源要求仍须实际满足。

## P2-7：完整冻结原文及用户决定

原文字节SHA-256 `64e357e3d2d26790095e7b34b776b469717c20a738c2f746a10523e5cc4edf5f`；JSON对象原字节SHA-256 `dae6905121a6e0ab6a5ed241f985322639fc755f6f13fe10af276a459366af97`。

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

审议建议：APPROVE_RECOMMENDED，限P2PR-SCOPE/1；建议与用户决定分别记录。

用户对本条的决定（仅由用户选一项，当前UNDECIDED）：

- [ ] APPROVE：批准源原则及本表绑定范围，所有排除事项保持。
- [ ] REJECT：拒绝本条原则。
- [ ] REQUEST_REVISION：要求修订，并在下方写明具体要求。
- [ ] UNDECIDED：继续保留未决。

具体限制或修订要求：________________

审批者标识/署名：________________

真实决定日期/原始消息或文书引用：________________

## P2-9：完整冻结原文及用户决定

原文字节SHA-256 `fc7c75bb0d20090ffcc301231bbcefae4ba8f669101da5e090a924469a60a209`；JSON对象原字节SHA-256 `f0c56ac708e2c610ff1a42287b1db9b359ea3c218cc93196c6669482da2d79d5`。

```markdown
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

```

审议建议：APPROVE_RECOMMENDED，限P2PR-SCOPE/1；建议与用户决定分别记录。

用户对本条的决定（仅由用户选一项，当前UNDECIDED）：

- [ ] APPROVE：批准源原则及本表绑定范围，所有排除事项保持。
- [ ] REJECT：拒绝本条原则。
- [ ] REQUEST_REVISION：要求修订，并在下方写明具体要求。
- [ ] UNDECIDED：继续保留未决。

具体限制或修订要求：________________

审批者标识/署名：________________

真实决定日期/原始消息或文书引用：________________

## P2-12：完整冻结原文及用户决定

原文字节SHA-256 `b60d904dca1c0f1540302aafae1a939767767719e893f29bcb6b7b6204257516`；JSON对象原字节SHA-256 `e8b4594162edcf7bf89552dfb3211f408a8f851f069e3ceba0cffb4ff632da9c`。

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

审议建议：APPROVE_RECOMMENDED，限P2PR-SCOPE/1；建议与用户决定分别记录。

用户对本条的决定（仅由用户选一项，当前UNDECIDED）：

- [ ] APPROVE：批准源原则及本表绑定范围，所有排除事项保持。
- [ ] REJECT：拒绝本条原则。
- [ ] REQUEST_REVISION：要求修订，并在下方写明具体要求。
- [ ] UNDECIDED：继续保留未决。

具体限制或修订要求：________________

审批者标识/署名：________________

真实决定日期/原始消息或文书引用：________________

## 原源文件审批效果上下文（逐字复制）

```markdown
## 审批效果和其余条款

上述批准若由用户明确作出，仅建立相应原则政策。若旧lossless被解释为“任意故障下所有已产生raw必完整保存”，P2-7包含对失败前缀/UNKNOWN适用条件的明确澄清或合同变更请求；该新解释当前也待批准。P2-9的零新grant规则与停止时延硬保证分别判定，STOP_LATENCY_UNRESOLVED继续保留。

A类为P2-7/9/12；B类P2-1/2/3/4/5/6/8/10/11仍待数值/资格。C类作为正交的独立实施许可维度，原则审批和数值审批都无法代替代码许可。全部12项实际激活仍须真实供应者、锁和资格凭据，整体FO-P2维持BLOCKED_NOT_EFFECTIVE。

[P2_TWELVE_CLAUSE_CLASSIFICATION.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-M1M5-Decision/evidence/P2_TWELVE_CLAUSE_CLASSIFICATION.json)；申请A：[REQUEST_A_CONTRACT_DECISION.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-M1M5-Decision/proposals/REQUEST_A_CONTRACT_DECISION.json)。

FO-P1=USER_APPROVED_SCOPE_ONLY；FO-P2=BLOCKED_NOT_EFFECTIVE；FO-P3=PREPARED_NOT_SUBMITTABLE；FORMAL_ONLY_RESOURCE_GATE=NOT_OBTAINED；FORMAL_ONLY_STATUS=UNRUN_PERMISSION；PASS_FORMAL_ONLY=[]；RESOURCE_GATE_PASS=NOT_OBTAINED；F1/F4=UNRUN_RESOURCE_GATE；PASS_BOUNDED=[]；B1_BLOCKED_BY_CLOSE_RESERVE；B_reserve/B_B1-close=null；MR_CROSS_INSTANCE_ADMISSION=PROPOSED_NOT_EFFECTIVE；STRICT_SEPARATION_INSTANCES=0；IMPLEMENTATION_GATE=CLOSED。
```

本表中P2PR-SCOPE/1明确排除该上下文内任何放宽lossless义务的假定变更效果。用户若希望更宽范围，应逐项要求修订或另立决定，当前原文继续冻结。

## 记录实际决定的边界

用户随后明确批准某条后，新增该条决定事件并绑定本版本、源hash、scope及真实批准证据；对应user_decision记APPROVE、approved/user_approved可按真实批准改值，effective/runtime_enabled继续false。拒绝/修订同样保留真实证据和历史版本。原冻结文件保持，未明确批准的其他条款继续UNDECIDED。

即使三条均获原则批准，FO-P2=BLOCKED_NOT_EFFECTIVE、FO-P3=PREPARED_NOT_SUBMITTABLE仍保持；FORMAL_ONLY_RESOURCE_GATE=NOT_OBTAINED、FORMAL_ONLY_STATUS=UNRUN_PERMISSION、PASS_FORMAL_ONLY=[]；原RESOURCE_GATE_PASS=NOT_OBTAINED，F1/F4=UNRUN_RESOURCE_GATE，PASS_BOUNDED=[]。B1、MR、STRICT_SEPARATION_INSTANCES=0与IMPLEMENTATION_GATE=CLOSED保持。
