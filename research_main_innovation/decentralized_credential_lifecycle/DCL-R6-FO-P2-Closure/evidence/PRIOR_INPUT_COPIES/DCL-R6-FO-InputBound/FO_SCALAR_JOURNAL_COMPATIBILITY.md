# 367N下界、条件上界与212MiB关系

## Material Passport

DCL-R6-FO-InputBound；FO-InputBound/review-1；2026-11-17，Asia/Shanghai。STATIC_DATA＋SOURCE_BOUND_ANALYSIS。92份实际JSON已物化；模型、夹具、参考、变异函数调用0，新生成器/adapter/meter/collector/supervisor/journal机制代码0，WSL0。

**完整聚合UNSAT未证明，容量准入仍BLOCKED。** [SCALAR_JOURNAL_BOUND.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/evidence/SCALAR_JOURNAL_BOUND.json)

同一scalar schema中PREPARED/COMMITTED最小行含LF为183/184，故J_min=367N_completed。最大行在counter≤1000000、UUID36、boottime token≤25、UTC_ns token≤20等冻结ABI条件下为238/239，故J_max≤477N_completed＋477（最多一个失败事务尾；COMMITTED行已追加而最终intent失败时，两行均可能遗留）。旧前缀另计；本轮无新账。

|范围|字节|含义|
|---|---|---|
|完整声明计量下界223607|82063769|journal必要下界|
|旧cut语义上界840833|401077818|条件journal上界，不能当实际需求下界|
|输入＋其他已知最小对象|241481|241025输入＋104×2报告下界＋counter24＋intent最小224|
|B_total已知下界|82305250|82305250，未超过政策|
|B_policy|222298112|212MiB保持|
|加原资格100000的journal条件上界|448777818|完整新FO总journal上界仍null|


已知下界低于212MiB，而一个条件上界高于它，当前只能得到“未证明可满足，也未证明聚合不可满足”。以N_max代入367N不能证明真实输入必超额；367N也不能当J_max。原百万scalar前缀367000000字节冲突继续保留为计量前缀见证，没有被改写成某个冻结job已达到该数。

含已知other_min时，累计已完成scalar访问达到605059才由此下界强制超过总政策；没有证明本冻结族必达到这一阈值，因此不能提交具体recipe的聚合UNSAT见证。

另有条件性子池冲突：完整G64 baseline自身计量至少204160，raw journal至少74926720 bytes，超过64MiB raw_result子池。若该单文件按当前raw子池归属保存，则这64个真实输入构成该子合同冲突；journal归属尚需FO-P2明确，这不自动证明212MiB聚合UNSAT。

旧meter累计数据写量还可条件界为1042N（477N journal＋557N两intent替换＋8N counter覆盖），该量对应累计写入工作。保留量按唯一原件、暂存及真实metadata分别计算。

FO-P1=USER_APPROVED_SCOPE_ONLY；FO-P2=BLOCKED_NOT_EFFECTIVE；FO-P3=PREPARED_NOT_SUBMITTABLE；FORMAL_ONLY_RESOURCE_GATE=NOT_OBTAINED；FORMAL_ONLY_STATUS=UNRUN_PERMISSION；PASS_FORMAL_ONLY=[]；RESOURCE_GATE_PASS=NOT_OBTAINED；F1/F4=UNRUN_RESOURCE_GATE；B1_BLOCKED_BY_CLOSE_RESERVE；B_reserve/B_B1-close=null；MR_CROSS_INSTANCE_ADMISSION=PROPOSED_NOT_EFFECTIVE；STRICT_SEPARATION_INSTANCES=0；IMPLEMENTATION_GATE=CLOSED。
