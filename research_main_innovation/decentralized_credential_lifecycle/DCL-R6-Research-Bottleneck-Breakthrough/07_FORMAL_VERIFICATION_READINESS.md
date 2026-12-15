# 92输入、10类故障与正式验证责任

## 范围与证据标签

DCL-R6-Research-Bottleneck-Breakthrough，2026-11-17。ANALYZED：本会话静态数学/源级/文献分析，外部独立复核、代码实现、模型/REF/变异/重放、WSL/容器/服务、动态计量均0。PROVED仅限明示数学模型或静态数据，所有部署/批准/实际资源结论分别列明。

**验证需求矩阵及抽象失败关系已冻结；完整独立FORMAL_ONLY规格FORMAL_SPECIFICATION_READY=false，FORMAL_EXECUTION_AUTHORIZED=false。** 原F1/F4源级规格可用；新独立oracle语义、计量/phase/raw/exit精化、运行时资源及执行锁继续未就绪。[FORMAL_VERIFICATION_MATRIX.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-Research-Bottleneck-Breakthrough/FORMAL_VERIFICATION_MATRIX.json)

本轮直接读/核验原92JSON，15F1＋77F4，241025bytes，原字节/配方/摘要保持；只用标准数据解析/AST读取，无业务函数导入或执行。每项矩阵包含原路径/hash、failure_class、stage、expected_property/counterexample、oracle/reference、原件、资源、独立reviewer及UNRUN状态。reviewer实际身份null，需求角色不冒充已完成独立检查。

F1沿原INV1–INV8实际monitor定义、固定commit oracle、15params/mutant、12000/8000 soft cut。baseline期待无违例但只有真实穷尽且无domain溢出才能形成限定正结论；mutant需原预期COUNTEREXAMPLE及原trace/replay核验。replay共用successors，guard-independent monitor也不等于第二套转换模型。真实PBFT、密码学/原生全部部署不在该模型结论内。

F4固定77输入、h=0/1/2、m=0…20、压缩/未压缩DP与独立direct REF/策略replay。非法输入的validity agreement与有效博弈安全结论分别标注；COST1累计z+fee、CE5、64G64保留。额外10个F4 mutant pair引用原fixture，72项KEY表也是已有辅助检查，均已在旧访问界计量，不新增输入、不重复费用。

|原10类冻结触发|检测/结果/下一阶段|
|---|---|
|limit|meter/kernel/parent；INCONCLUSIVE_LIMIT；no new grants; no F4; record charged prefix|
|domain/coverage|adapter/phase verifier；INCONCLUSIVE_DOMAIN_OR_COVERAGE_GAP；hold phase token; do not shrink domain|
|mutation miss|phase verifier；FAIL_CALIBRATION；no stage advancement; expected verified mutant CE is separate success|
|oracle disagreement|oracle/parent；FAIL_DIFFERENTIAL；preserve both raw sides; no assumed truth|
|input lock error|parent precheck；FAIL_INPUT_LOCK；deny worker/model entry|
|counter corruption|trusted meter；FAIL_RESOURCE_COUNTER；no reinit/refund/regrant; ambiguity UNKNOWN|
|collector failure|parent; if dead/hung PID1 and outer controller；FAIL_COLLECTOR_PLUS_EVIDENCE_UNKNOWN；stop group; preserve only verified raw prefix|
|output exceeded|prewrite IO owner；INCONCLUSIVE_OUTPUT；deny new artifact bytes and semantic grants; no truncation followed by PASS|
|model abnormal exit|parent wait/reap；FAIL_MODEL_OR_RESOURCE；cause classified from raw,not guessed from return code|
|supervisor abnormal|ambient PID1/outer verifier；FAIL_SUPERVISOR_PLUS_UNKNOWN_AXES；whole-group cleanup; missing own receipt never treated as success|


原源没有给出92×10=920个独立测试的映射。本矩阵按92业务输入、10全局故障合同、10既有F4 mutant overlay、KEY，以及14个跨阶段需求分别登记；总实际run组合数null。14方向覆盖正常顺序、latch/phase/F4拒绝、inflight、raw/双流缺失、supervisor timeout、parent失效、worker未退出、资源超限、oracle差异、exit未知、mutant校准和reviewer冲突。组合执行计划须在未来实际hook/角色锁确定后另审。

P2-7责任为字节/身份/双时间戳/事务/原双流/ref可用/不完整拒PASS；P2-9为阶段/单调latch/原子hand-off/计费/外层接管/无reset-restart；P2-12为四轴及完整成功合取。具体归纳与反例由报告06给出，它们不修改原模型和冻结测试，也不把假想返回状态当作已经观测到的模型结果。

正式执行仍需：P2原则逐项真实决定；M1 oracle/范围与新成本明示；全部实际资源数字/原件与writer配置；单独维护/部署许可和源码/运行时/argv锁；前置整树限制、外层TCB与退出/停止资格；独立有限synthetic资格执行及真实收据；最后专项FO-P3模型执行授权。当前没有任何一步被本研究自动激活。

FO-P1=USER_APPROVED_SCOPE_ONLY；FO-P2=BLOCKED_NOT_EFFECTIVE；FO-P3=PREPARED_NOT_SUBMITTABLE；FORMAL_ONLY_RESOURCE_GATE=NOT_OBTAINED；FORMAL_ONLY_STATUS=UNRUN_PERMISSION；F1/F4=UNRUN_RESOURCE_GATE；RESOURCE_GATE_PASS=NOT_OBTAINED；PASS_FORMAL_ONLY=[]；PASS_BOUNDED=[]；P2-7/P2-9/P2-12=UNDECIDED，四批准/生效标志false；STRICT_SEPARATION_INSTANCES=0；IMPLEMENTATION_GATE=CLOSED。
