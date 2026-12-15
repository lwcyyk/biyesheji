# 三原则正式审议最终裁决

## Material Passport

DCL-R6-FO-P2-Principles-Approval；P2PR/review-1；2026-11-17，Asia/Shanghai。ANALYZED：源文本逐条核验、原则/排除范围审议及一致性检查；同会话审查，外部独立复核和动态资格证据0。正式JSON与呈现Markdown原字节保留，原输入/源码/旧批准状态及历史执行记录保持。历史11885保护基线继承核验，本轮新增锁定上一增量63，保护集共11948；本轮执行写入只触及新研究目录及导航前缀。

**审议结论：三项均APPROVE_RECOMMENDED，仅限绑定的原则范围，当前用户决定全部UNDECIDED。** approved/user_approved/effective/runtime_enabled=false，user_approval_evidence=null。本轮任务书明确尚未作出同意，审议建议尚待真实逐项用户决定。

可直接逐项阅读/签署：[P2_PRINCIPLES_USER_APPROVAL_FORM.md](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-P2-Principles-Approval/P2_PRINCIPLES_USER_APPROVAL_FORM.md)；活动决定记录：[P2_PRINCIPLES_DECISION_RECORD.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-P2-Principles-Approval/P2_PRINCIPLES_DECISION_RECORD.json)。原文、当前状态和审议边界分别保存，原审批文件保持原字节。

|条款|推荐|当前用户决定|完整原文区块SHA-256|
|---|---|---|---|
|P2-7|APPROVE_RECOMMENDED|UNDECIDED|`64e357e3d2d26790095e7b34b776b469717c20a738c2f746a10523e5cc4edf5f`|
|P2-9|APPROVE_RECOMMENDED|UNDECIDED|`fc7c75bb0d20090ffcc301231bbcefae4ba8f669101da5e090a924469a60a209`|
|P2-12|APPROVE_RECOMMENDED|UNDECIDED|`b60d904dca1c0f1540302aafae1a939767767719e893f29bcb6b7b6204257516`|

整份呈现Markdown SHA-256 `b87511855fdca8f0eb15e1d620db7e3e50b20152ba089dbc2c229fa583eb6f02`；正式JSON SHA-256 `2bfe6129c85b0442f8fb81d9b3fa0c7167bc347309d18109086b622c9976f2bb`。区块digest按源Markdown精确UTF8字节（含原换行）计算；JSON对象原字节摘要另列在[EXACT_SOURCE_LOCK.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-P2-Principles-Approval/evidence/EXACT_SOURCE_LOCK.json)，两类摘要含义分别明确。

P2-7保留L01-L06原件及时间/身份/顺序/失败事务/双流/必需轨迹；D01-D03仅在原件和权限条件下支持派生或未来可逆格式证明。记录真实prefix与缺失范围仅是失败分类，输出截断、新journal/压缩/codec与放宽lossless义务均排除。

P2-9覆盖原10类冻结触发和首失败阶段屏障，可信latch后新grant=0，在途保持计费，采集与持久化贯穿停止过程；parent失效需要外层TCB接管。具体实现、权限、持久能力与停止时延均待资格，60秒仅属合同余量，STOP_LATENCY_UNRESOLVED保持。

P2-12区分execution/resource/evidence/exit：实际FAIL与部分轴UNKNOWN可并存。缺原件、超额、覆盖缺口或退出未证都阻断完整成功；真实后续证据只能按另有批准的转换规则更新，并保留历史。M1 A+V1、oracle成本、所有资源建议和默认填充UNKNOWN均排除。

三条按限定原则一致。即使未来三项都获明确原则批准，整体FO-P2仍BLOCKED_NOT_EFFECTIVE，FO-P3仍PREPARED_NOT_SUBMITTABLE。完整N_FO/B/F与停止/外层开销继续未决，合格监督器0；212MiB及256原政策保持，其执行资格仍未取得。

## 20项验收答复

|序号|问题|答复|
|---|---|---|
|1|P2-7原文是什么|EXACT_SOURCE_RETAINED：完整原文逐字保存在本文件下方附录及签署表；精确源区块/JSON对象与摘要均已绑定。|
|2|P2-9原文是什么|EXACT_SOURCE_RETAINED：完整原文逐字保存在本文件下方附录及签署表；精确源区块/JSON对象与摘要均已绑定。|
|3|P2-12原文是什么|EXACT_SOURCE_RETAINED：完整原文逐字保存在本文件下方附录及签署表；精确源区块/JSON对象与摘要均已绑定。|
|4|三条文本SHA-256|VERIFIED：按完整Markdown原区块UTF8字节：P2-7=64e357e3d2d26790095e7b34b776b469717c20a738c2f746a10523e5cc4edf5f；P2-9=fc7c75bb0d20090ffcc301231bbcefae4ba8f669101da5e090a924469a60a209；P2-12=b60d904dca1c0f1540302aafae1a939767767719e893f29bcb6b7b6204257516。正式JSON整文件=2bfe6129c85b0442f8fb81d9b3fa0c7167bc347309d18109086b622c9976f2bb；呈现Markdown整文件=b87511855fdca8f0eb15e1d620db7e3e50b20152ba089dbc2c229fa583eb6f02。|
|5|P2-7保留原lossless义务|PRINCIPLE_SCOPE_RECOMMENDED：在绑定范围内保持L01-L06原字节、时间/身份/顺序、失败事务/双流/结果/反例。prefix仅报告不完整；codec与截断/保真削弱另审。|
|6|P2-9完整覆盖首次失败|PRINCIPLE_SCOPE_RECOMMENDED：12个审查情形覆盖原10类触发、原阶段/生命周期、锁存/零新grant/阻断F4、外层接管及原件/exit分别核验；实际实现和时延未证。|
|7|P2-12超额/UNKNOWN|PRINCIPLE_SCOPE_RECOMMENDED：分execution/resource/evidence/exit；超额、失败计费、损坏/缺失及退出未知按冻结合同保守处理，完整PASS被阻断。|
|8|三条冲突|CONSISTENT_AS_PRINCIPLES_WITH_EXPLICIT_SCOPE：A资源耗尽、Bcollector失效、C超时/exit未证、D部分结果均保留真实原件事实与缺口；全故障留存/准时关闭能力仍待证。|
|9|需要新的资源实现|NOT_AUTHORIZED：前置限制、可信计量/持久预留、raw/配额/writer、阶段/退出与独立复核适配仍需独立代码/部署/资格许可。|
|10|独立TCB依赖|NOT_QUALIFIED：kernel/PID1、parent之外的挂起/死亡检测与整组停止、outer exit/raw见证为前提；parent不能自证自身失效；现合格监督器0。|
|11|仍为null的数值|UNRESOLVED_EXACT：N_FO_max、B_total_max、F_total_max、具体stop/reap时延、有效max_inflight、outer自身完整成本、新代码/runtime/argv/资源效果锁及T0/预算保持null或既有未决状态。|
|12|212MiB/256政策|UNCHANGED：222298112bytes与256文件原政策保持；执行资格未取得，CAT222等建议继续未生效。|
|13|STOP_LATENCY|UNRESOLVED_EXACT：STOP_LATENCY_UNRESOLVED；1740至1800的60秒仅是合同余量，不产生调度/I/O/kill/reap证明。|
|14|能否分别批准|YES_PRINCIPLE_ONLY：可以分别APPROVE/REJECT/REQUEST_REVISION/UNDECIDED；各票限源版本及P2PR-SCOPE/1，不推及其他条款或整体资源生效。|
|15|每项推荐决定|REVIEW_RECOMMENDATIONS_ONLY：P2-7、P2-9、P2-12均APPROVE_RECOMMENDED，限本轮绑定排除范围。|
|16|当前用户是否明确批准|NO_USER_APPROVAL_RECORDED：本轮任务明确尚未作出同意；三项user_decision=UNDECIDED、approved/user_approved/effective/runtime_enabled=false、user_approval_evidence=null。|
|17|未来批准改变哪些字段|FUTURE_CONDITIONAL_ONLY：仅真实明确批准的条款新增APPROVE事件、对应approved/user_approved改值并绑定实际证据；effective/runtime_enabled和FO-P2/P3保持原阻断。原源文件和历史状态保留。|
|18|仍不能授予的资格|NO_NEW_AUTHORITY：M1 A+V1/新oracle成本、所有新数值/format、代码/权限/常驻进程、TCB资源/停止/持久化资格、synthetic/WSL执行及FO-P3模型执行均排除。|
|19|FO-P2/FO-P3阻断|UNCHANGED：FO-P2=BLOCKED_NOT_EFFECTIVE；FO-P3=PREPARED_NOT_SUBMITTABLE；FORMAL_ONLY_RESOURCE_GATE/原RESOURCE_GATE_PASS均NOT_OBTAINED。|
|20|唯一待用户决定事项|AWAITING_EXPLICIT_PER_CLAUSE_USER_DECISION：分别决定三条冻结原文在P2PR-SCOPE/1下APPROVE/REJECT/REQUEST_REVISION/UNDECIDED。当前任务到交付停止，其他资源/实现/执行留待独立授权。|

## 完整冻结原文附录

以下逐字复制源条款，不以审议摘要替代。源中的READY_FOR_USER_APPROVAL及null用户决定为历史原始字段；当前活动记录为UNDECIDED，四个批准/生效标志均false。

### P2-7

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

### P2-9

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

### P2-12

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

唯一待用户决定事项为分别选择三条在P2PR-SCOPE/1下APPROVE/REJECT/REQUEST_REVISION/UNDECIDED。当前静态审议至此停止；新源码、八文件、模型/REF/变异/重放/WSL、T0/预算及动态测试均0。交付核验：[DELIVERY_CHECK.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-P2-Principles-Approval/evidence/DELIVERY_CHECK.json)。

FO-P1=USER_APPROVED_SCOPE_ONLY；FO-P2=BLOCKED_NOT_EFFECTIVE；FO-P3=PREPARED_NOT_SUBMITTABLE；FORMAL_ONLY_RESOURCE_GATE=NOT_OBTAINED；FORMAL_ONLY_STATUS=UNRUN_PERMISSION；PASS_FORMAL_ONLY=[]；RESOURCE_GATE_PASS=NOT_OBTAINED；F1/F4=UNRUN_RESOURCE_GATE；PASS_BOUNDED=[]；B1_BLOCKED_BY_CLOSE_RESERVE；B_reserve/B_B1-close=null；MR_CROSS_INSTANCE_ADMISSION=PROPOSED_NOT_EFFECTIVE；STRICT_SEPARATION_INSTANCES=0；IMPLEMENTATION_GATE=CLOSED。
