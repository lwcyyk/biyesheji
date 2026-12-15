# 原则决定、资源生效与执行许可的边界

## Material Passport

DCL-R6-FO-P2-Principles-Approval；P2PR/review-1；2026-11-17，Asia/Shanghai。ANALYZED：逐条源文本审查及三条一致性分析，方法由当前会话执行，外部独立复核与动态资格证据均为0。原JSON/Markdown全文、精确UTF8字节区间及SHA-256已绑定；原条款和历史批准记录保持。本轮新增代码、输入物化、模型/REF/变异/重放/WSL/平台查询、T0和预算账均为0。

当前三项user_decision=UNDECIDED，approved/user_approved/effective/runtime_enabled=false，user_approval_evidence=null。本轮任务书明确尚未作出同意决定，见[AUTHORIZATION_SCOPE.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-P2-Principles-Approval/evidence/AUTHORIZATION_SCOPE.json)。

若未来用户针对某条冻结版本及P2PR-SCOPE/1明确APPROVE，只新增该条真实批准事件：user_decision记录APPROVE，approved/user_approved由false改为true，user_approval_evidence绑定实际原始消息/文件、条款、源hash、版本与范围；有效时间只按真实可用记录填写。effective/runtime_enabled继续false，整体FO-P2保持BLOCKED_NOT_EFFECTIVE、FO-P3保持PREPARED_NOT_SUBMITTABLE。

若用户REJECT或REQUEST_REVISION，记录对应真实决定与来源，批准/生效仍false；REQUEST_REVISION本身不授予源码/机制实现权限。UNDECIDED保持等待。每条选择独立，批准其中一条无法推及另两条；明确写出全部三条及版本的真实决定可逐项落记录。

旧原始审批文件、旧null用户决定和既有FO-P1政策批准保持原字节。新决定记录的UNDECIDED不覆盖冻结源对象内的null；两者分别是当前活动审议状态与历史来源事实。FO-P1中已存在的policy approved/effective仅限原分类边界，本轮不复制或传播其生效字段。

用户可在[P2_PRINCIPLES_USER_APPROVAL_FORM.md](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-P2-Principles-Approval/P2_PRINCIPLES_USER_APPROVAL_FORM.md)逐条签署。表中建议值始终属于reviewer recommendation，空白选择和署名并非用户同意。未来任何决定都应保留源文、scope及表单版本绑定，并保留追加审计记录。

真实资源合同生效尚需其余强制数值/原件/主体/平台/时延、静态实现审查和独立资格凭据。代码、部署/权限、synthetic动态资格和正式模型各有独立许可；三原则即使全部获批也无法替代。[PROPOSED_DECISION_EFFECTS.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-P2-Principles-Approval/evidence/PROPOSED_DECISION_EFFECTS.json)

FO-P1=USER_APPROVED_SCOPE_ONLY；FO-P2=BLOCKED_NOT_EFFECTIVE；FO-P3=PREPARED_NOT_SUBMITTABLE；FORMAL_ONLY_RESOURCE_GATE=NOT_OBTAINED；FORMAL_ONLY_STATUS=UNRUN_PERMISSION；PASS_FORMAL_ONLY=[]；RESOURCE_GATE_PASS=NOT_OBTAINED；F1/F4=UNRUN_RESOURCE_GATE；PASS_BOUNDED=[]；B1_BLOCKED_BY_CLOSE_RESERVE；B_reserve/B_B1-close=null；MR_CROSS_INSTANCE_ADMISSION=PROPOSED_NOT_EFFECTIVE；STRICT_SEPARATION_INSTANCES=0；IMPLEMENTATION_GATE=CLOSED。
