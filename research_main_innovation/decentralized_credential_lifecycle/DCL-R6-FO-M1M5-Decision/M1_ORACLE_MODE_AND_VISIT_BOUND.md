# M1：复核模式、计量去重与拟决策

## Material Passport

DCL-R6-FO-M1M5-Decision；M1M5/review-1；2026-11-17，Asia/Shanghai。ANALYZED：只读源级/数学/合同审查；当前会话自检，无外部独立审稿或动态资格证据。92原输入、9相关源码、64冻结材料已作一次摘要核验；旧输入内容与业务源码保持。模型/REF/变异/重放/WSL/平台查询0，新增运行机制代码0。旧11,731历史摘要核验继承前序已完成审计，本阶段锁定上一交付154文件，保护基线共11,885文件；本阶段执行写范围仅为新研究目录及导航前缀。

**建议提交A＋V1；effective模式仍null。** A表示相同92输入和全部既定覆盖要求的一次受控尝试，超限保留INCONCLUSIVE。V1保留冻结monitor/REF的既有语义独立性，外层核验源/输入/结果/计数/原件/退出；它的声明范围限定于这些检查。完整二次状态图或第二套F1转换实现归V2/V3，成本与许可另审。[M1_MODE_DECISION.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-M1M5-Decision/evidence/M1_MODE_DECISION.json)

|检查|真实位置|原计量归属/独立性|
|---|---|---|
|F1同模型edge replay|f1_check.replay:76–85|在144000 replay包络内；复用successors，末态重算monitor|
|F1实际monitor|f1_check.violations:9–48；run:56–65|pop时执行；谓词独立于guard，故障域仍同worker；其CPU/分配计入总资源|
|F4 direct interpreter|f4_reference.interpret:17–54|独立DP实现；BFS微步/成本/观察一致性；已含于552761|
|DP与TRACE-REF|compare.check_case:87–116|h=0,1,2，m=0…20，压缩/未压缩及策略REF replay均保留|
|Mutation|F1的9个mutant；compare.mutant_case:118–138的10对|F1 mutant72000加已含replay；F4 mutant120182；预期反例需核验|
|反例重放|F1 replay；compare:100/128|已包含内部成本；任何额外重跑重新计费|
|外层原件核验V1|未来fo_oracle.review_complete_scope/outer verifier|明确选定后新增语义访问可为0；身份/完整性reader CPU/IO继续收费|

旧cut分项：72000＋72000＋144000＋72＋432579＋120182=840833；F4=552761；加原资格100000为940833，离拟百万尚59167。该余量仅属旧工作边界，完整新N_FO_max=null。

F1条件组合界继承[F1_EXHAUSTIVE_BOUND_REVIEW.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-P2-Closure/evidence/F1_EXHAUSTIVE_BOUND_REVIEW.json)，Cfg1/2/3粗界有92/212/342位。有限状态域和巨大有限上界不能证明百万内完成。F1原12k/8k cut、原92输入、REF h≤2、COST1 z+fee、CE5/G64及全部mutant保持。

新增复核实例为原92输入/104结果引用及原件集合；V1只读已保留原件，共享原业务实现的语义信任范围按上表披露。V1待批reader最多两遍artifact及一次64原件引用读取的算术界见[V1_READER_PROFILE_PROPOSAL.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-M1M5-Decision/evidence/V1_READER_PROFILE_PROPOSAL.json)；源/运行时、外层CPU/AS/FD、ZIP解码计费仍须资格，实际完整成本null。验证读预算本身无法证明真实性能。

任何输入锁、覆盖、超限、差异、原件/exit失败立即关闭下一阶段token。V1的0仅填写在“若明确批准且无新增语义重算”分支；当前有效N_oracle仍null。原P1是否要求更强F1 absence独立证明须由此次模式决定明确确认，V2/V3要求可按原范围保留。

FO-P1=USER_APPROVED_SCOPE_ONLY；FO-P2=BLOCKED_NOT_EFFECTIVE；FO-P3=PREPARED_NOT_SUBMITTABLE；FORMAL_ONLY_RESOURCE_GATE=NOT_OBTAINED；FORMAL_ONLY_STATUS=UNRUN_PERMISSION；PASS_FORMAL_ONLY=[]；RESOURCE_GATE_PASS=NOT_OBTAINED；F1/F4=UNRUN_RESOURCE_GATE；PASS_BOUNDED=[]；B1_BLOCKED_BY_CLOSE_RESERVE；B_reserve/B_B1-close=null；MR_CROSS_INSTANCE_ADMISSION=PROPOSED_NOT_EFFECTIVE；STRICT_SEPARATION_INSTANCES=0；IMPLEMENTATION_GATE=CLOSED。
