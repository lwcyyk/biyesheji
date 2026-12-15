# 绑定的审批范围与明确排除事项

## Material Passport

DCL-R6-FO-P2-Principles-Approval；P2PR/review-1；2026-11-17，Asia/Shanghai。ANALYZED：逐条源文本审查及三条一致性分析，方法由当前会话执行，外部独立复核与动态资格证据均为0。原JSON/Markdown全文、精确UTF8字节区间及SHA-256已绑定；原条款和历史批准记录保持。本轮新增代码、输入物化、模型/REF/变异/重放/WSL/平台查询、T0和预算账均为0。

**P2PR-SCOPE/1是签署对象的一部分。** 当前三项建议批准均仅限原则范围；用户当前决定UNDECIDED。[SCOPE_AND_EXCLUSIONS.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-P2-Principles-Approval/evidence/SCOPE_AND_EXCLUSIONS.json)

|编号|排除范围|原因|
|---|---|---|
|X01 journal/codec|新journal格式、原字段删减、新压缩机制、实际codec选择/部署与任何源码修改|P2-7只确认证据范围和逐字节恢复要求，格式与实现另审|
|X02 raw stream|输出截断、丢弃stderr/时间戳/失败事务、用hash替代缺失原件，以及以部分原件取得完整通过|记录实际prefix仅用于报告不完整；执行截断许可单独排除|
|X03 resource caps|M1-M5所有建议数值、CAT222/metadata/capture/parent预算、子池重分配、212MiB或256调整|当前数值继续独立审议；212MiB/256保留原政策但执行资格未取得|
|X04 M1 independence|A+V1选择、新oracle成本解释/0额外语义访问、V2/V3执行与新的独立性结论|P2-12成功合取条件只要求真实满足已批准的独立性，模式和成本待决|
|X05 implementation/privileges|八文件实现、原模型/driver/meter/collector/journal修改、新常驻进程、新unit/UID/系统权限|P2-9所有者陈述仅为责任要求，实际TCB与权限资格另审|
|X06 stop/retention guarantee|60秒关闭已证、具体停止时延值、collector失效持久留存能力已验证、任意故障下全量raw必保留|STOP_LATENCY_UNRESOLVED与全故障留存前提保留；原则审批无法生成能力证据|
|X07 execution|synthetic资源测试/WSL批次、F1/F4/REF/变异/重放、创建T0或预算账、FO-P2生效/FO-P3许可|本轮只形成未签署原则决定|
|X08 recovery|UNKNOWN默认改PASS、新重试/恢复许可、旧账复用/退款/重置或自动重启|真实新增证据需按另有批准的状态转换规则处理；本轮没有新转换程序|
|X09 native/novelty|C09/MR/B1/完整部署/无限状态/原创性通过|有限模型原则边界隔离；STRICT_SEPARATION_INSTANCES=0，IMPLEMENTATION_GATE=CLOSED|


|条款/片段精确原文|本轮解释|需单独批准的效果|
|---|---|---|
|P2-7：原件允许有可用性核验的不可变raw引用|PRINCIPLE_CONDITION_ONLY|须真实原件可用及完整性绑定，具体存储/引用布局和availability提供者资格另审|
|P2-7：可逆codec须证明逐字节恢复|PRINCIPLE_CONDITION_ONLY|仅为未来格式候选的必要保真证明条件；本次不批准codec、压缩机制或journal变更|
|P2-7：超额或采集失败仅确认实际保存前缀及缺失范围，证据轴记INCOMPLETE/UNKNOWN|FAILURE_CLASSIFICATION_ONLY|描述已发生失败后的证据事实；本次排除输出截断许可、降低保真义务或全故障留存保证|
|P2-7：若旧lossless被解释为“任意故障下所有已产生raw必完整保存”，P2-7包含对失败前缀/UNKNOWN适用条件的明确澄清或合同变更请求；该新解释当前也待批准。|EXCLUDED_HYPOTHETICAL_CONTRACT_REVISION|源文件审批效果上下文；任何减少既有原件/扩大允许丢弃的合同变更单独审批，本次范围只保留原义务|
|P2-9：parent失效由PID1/group生命周期及外层观察者接管|RESPONSIBILITY_ONLY|确认需有parent外存活的停止/见证责任；不批准特定unit实现、权限或合格TCB|
|P2-9：具体时延/1在途值须独立数值审议|EXPLICITLY_RESERVED|时延与max_inflight=1建议继续未决；zero-new-grant逻辑保持式另行区分|
|P2-12：仅完整声明域、变异校准、独立性声明及真实资源/原件/退出都满足时可给相应有限结论|NECESSARY_PRINCIPLE_CONDITIONS_ONLY|独立性必须按真实、已批准范围核验；不选择A+V1、oracle成本或授予执行资格|


需区分规范保持式与操作数值：可信latch后新grant=0是P2-9原则本身；max_inflight=1、CPU/AS/FD等资源profile保持待批。下表中任何值都未因本次审议生效。

|仍独立的建议|原待批值|
|---|---|
|CAT222|222文件|
|metadata|2221594bytes|
|8流capture|466944bytes|
|parent AS|128MiB|
|parent CPU|119–120s|
|parent FD|64|
|parent buffer|64KiB|
|M1模式|A+V1，仍待决定|

N_FO_max/B_total_max/F_total_max均null；具体停止时延、outer/collector自身完整成本、真实供应者与执行锁继续未决。212MiB=222298112bytes与256文件原政策保持，执行资格仍未取得。

源上下文涉及“合同变更请求”的假定分支完整保留在[APPROVAL_EFFECT_CONTEXT.ORIGINAL.md](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-P2-Principles-Approval/sources/APPROVAL_EFFECT_CONTEXT.ORIGINAL.md)。本签署排除任何放宽既有保真义务的效果；若需要更宽解释，应选择REQUEST_REVISION或另行精确提出，原冻结文本仍保持。

FO-P1=USER_APPROVED_SCOPE_ONLY；FO-P2=BLOCKED_NOT_EFFECTIVE；FO-P3=PREPARED_NOT_SUBMITTABLE；FORMAL_ONLY_RESOURCE_GATE=NOT_OBTAINED；FORMAL_ONLY_STATUS=UNRUN_PERMISSION；PASS_FORMAL_ONLY=[]；RESOURCE_GATE_PASS=NOT_OBTAINED；F1/F4=UNRUN_RESOURCE_GATE；PASS_BOUNDED=[]；B1_BLOCKED_BY_CLOSE_RESERVE；B_reserve/B_B1-close=null；MR_CROSS_INSTANCE_ADMISSION=PROPOSED_NOT_EFFECTIVE；STRICT_SEPARATION_INSTANCES=0；IMPLEMENTATION_GATE=CLOSED。
