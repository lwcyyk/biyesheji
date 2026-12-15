# 三原则一致性与四种交叉情形

## Material Passport

DCL-R6-FO-P2-Principles-Approval；P2PR/review-1；2026-11-17，Asia/Shanghai。ANALYZED：逐条源文本审查及三条一致性分析，方法由当前会话执行，外部独立复核与动态资格证据均为0。原JSON/Markdown全文、精确UTF8字节区间及SHA-256已绑定；原条款和历史批准记录保持。本轮新增代码、输入物化、模型/REF/变异/重放/WSL/平台查询、T0和预算账均为0。

**结论：CONSISTENT_AS_PRINCIPLES_WITH_EXPLICIT_SCOPE。** 证据范围、阶段屏障、未知分类职责互相约束；当前容量、停止和留存能力继续待证。[THREE_CLAUSE_CONSISTENCY.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-P2-Principles-Approval/evidence/THREE_CLAUSE_CONSISTENCY.json)

|情况|可保留事实|未知/不完整处理|排除的错误推导|
|---|---|---|---|
|A 资源耗尽与原件保留|已实际保存且能核验的原件仍是原件；当前原件/额度事实可保留|超额新写被拒；缺失/采集/flush事实保留UNKNOWN，完整保真保证待真实界/资格|资源耗尽后无限写入、截断后完整PASS、把逻辑reserve当物理保障|
|B 停止中collector失效|存活parent/外层可保留真实停止请求与已知prefix|parent失效由PID1/外层负责；退出、证据各自核验，任一缺失分别UNKNOWN|把停止成功直接视为原件完整，或由失效parent自证退出|
|C 停止时延超出合同或退出未证|有真实时钟/身份/exit证据时如实记实际违规或退出事实|仅有stop请求/配置超时则退出UNKNOWN；60秒为资源余量且STOP_LATENCY_UNRESOLVED|用sleep/SIGKILL请求或估计补成60秒关闭证明|
|D 仅产生部分模型结果|真实完成局部的源API输出按raw保存，来源/输入/状态不可覆盖|未完成/未启动性质按真实原因保留未完成或INCONCLUSIVE/UNKNOWN；第一失败后阻断阶段推进|以局部结果替换全域覆盖，或把API内部PASS_BOUNDED写入全局PASS_FORMAL_ONLY|


A中继续履行原件保真义务，同时拒绝超额新写/新访问。资源已耗尽或collector故障时，能陈述的事实限于实际可核验的原件/账/停止信息，缺失范围UNKNOWN；本原则不作任意故障持久留存保证，也不允许无限输出穿越cap。

B中停止、退出、证据完整分别核验。kernel/PID1/外层见证属于parent之外的真实TCB前提；主体同时失效或收据不全时保留对应UNKNOWN。原则选择不会授予新常驻进程/权限或B1物理保留能力。

C中观测到实际超限应保留超限事实和成功阻断；只有停止请求或配置超时而缺真实退出时，退出仍UNKNOWN。60秒是余量，末段故障可能剩更短窗口，STOP_LATENCY_UNRESOLVED保持。

D中原API对已检查局部给出的内部输出逐字节保留，包含可能出现的局部PASS_BOUNDED标签；局部输出不进入全局PASS_FORMAL_ONLY或PASS_BOUNDED。未完成性质按真实原因留存，后续阶段依首次失败屏障保持未启动；完整聚合成功只在所有范围/资源/独立复核/raw/退出要求真实满足后另行授予。当前没有模型执行，所列为合同情形审查。

三条可分别作原则决定；批准其中一项不补齐另外两项，也不触发整体FO-P2/P3状态变化。审批范围P2PR-SCOPE/1作为签署表必要组成，任何更宽的lossless变更、数值、实现或执行决定均需单独对象。

FO-P1=USER_APPROVED_SCOPE_ONLY；FO-P2=BLOCKED_NOT_EFFECTIVE；FO-P3=PREPARED_NOT_SUBMITTABLE；FORMAL_ONLY_RESOURCE_GATE=NOT_OBTAINED；FORMAL_ONLY_STATUS=UNRUN_PERMISSION；PASS_FORMAL_ONLY=[]；RESOURCE_GATE_PASS=NOT_OBTAINED；F1/F4=UNRUN_RESOURCE_GATE；PASS_BOUNDED=[]；B1_BLOCKED_BY_CLOSE_RESERVE；B_reserve/B_B1-close=null；MR_CROSS_INSTANCE_ADMISSION=PROPOSED_NOT_EFFECTIVE；STRICT_SEPARATION_INSTANCES=0；IMPLEMENTATION_GATE=CLOSED。
