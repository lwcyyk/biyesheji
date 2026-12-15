# 八文件维护、复用与实施许可边界

## Material Passport

DCL-R6-FO-M1M5-Decision；M1M5/review-1；2026-11-17，Asia/Shanghai。ANALYZED：只读源级/数学/合同审查；当前会话自检，无外部独立审稿或动态资格证据。原92输入/241025bytes、9相关源码、64冻结材料一次摘要核验保持；历史11731核验继承前序，上一交付154另锁，保护基线11885。模型/REF/变异/重放/WSL/平台查询0，新运行机制代码0。

**八个原目标继续PROPOSED_ABSENT，创建数0。** 目标完整绝对路径、函数、输入输出、依赖、负向规格、回退、版本锁及许可见[EIGHT_FILE_IMPLEMENTATION_SCOPE.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-M1M5-Decision/proposals/EIGHT_FILE_IMPLEMENTATION_SCOPE.json)。输入adapter仅验证并读取既有92JSON。

|文件|分类/函数范围|必须保持的职责|
|---|---|---|
|fo_adapter.py|existing code maintenance adapter,read92only；load_locked_functions / verify_input_manifest / execute_F1_then_F4|no semantic function-body changes；old run_batch remains native-gated；F1 inconclusive/coverage gap blocks F4|
|fo_launcher.py|mature OS/manager integration maintenance；qualify_limits / start_once / stop_and_reap|pre-start tree enforcement；parent+collector resources included；no automatic restart|
|fo_meter.py|mature WAL/predebit maintenance;original budget unchanged；predebit / verify_counter / seal|all semantic/ref/replay/validation work charged；corruption fails closed；no old ledger initialization|
|fo_evidence.py|mature bounded IO/manifest integration；capture_stream / reserve_bytes / commit_result / build_manifest|all sinks covered before write；no trace truncation followed by PASS；archive work shares time/resources|
|fo_oracle.py|independent test/artifact verification,V1 proposed；verify_inputs / replay_and_check / review_complete_scope|F4 reference remains separate；F1 same-relation replay provenance explicit；absence claim requires complete traversal proof/recheck plan|
|fo_regression.py|independent synthetic qualification only；resource_boundary_cases / mutation_coverage / namespace_negative|12resource violations；model functions unchanged；no original native gate PASS|
|FO_RESOURCE_CONTRACT.json|data contract only；data schema only|no mandatory null before effect|
|FO_EXECUTION_LOCK.json|data identity/authority lock only；hash/argv/input/resource/oracle binding only|all actual files exist and hashes recompute|


既有通用能力优先承担kernel/systemd限制、JSON读入、标准WAL、bounded binary IO、manifest/hash及参考解释器。维护适配只处理导入/I/O/身份/阶段/资源门/证据职责，原预算核心、原driver和F1/F4/TRACE-REF函数体保持。parent/collector可合并进程，模块可合并或用合格现成工具替代；职责等价证据仍必需。

独立测试和oracle只能使用批准的synthetic plumbing资格方案，V1外层核验与既有语义独立性按M1披露。要求新的V2图证书/V3二次语义执行时，需新的范围/计量/资源/原件锁。

全部源目标位于DCL-R6-FormalOnly-Infrastructure-PROPOSED；当前hash/actual argv/runtime为null。data/lock2份及Python目标6份都列入独立许可申请，当前代码许可0。未来维护许可与研究候选实现门分别记录；任何新增研究机制先提交输入族/指标/最强G/严格差距/具体必要成本实例。

负向范围继承原12项，加入parent/collector失效、域/变异gap与额外raw情形作为其有限子fixture，仍属M1–M5。具体申请B不导入或运行F1/F4。回退仅撤回新隔离候选版本，保留失败原件与旧账；原生产目录、原门、旧预算与输入保持，预算退款/重置/重启均被排除。

实施前锁actual code/function/input/runtime/argv/resource/oracle/authority；维护实现、部署/权限、synthetic资格执行和FO-P3正式模型执行分别需要明确许可。当前用户授权仅足以完成本研究报告与申请材料。

FO-P1=USER_APPROVED_SCOPE_ONLY；FO-P2=BLOCKED_NOT_EFFECTIVE；FO-P3=PREPARED_NOT_SUBMITTABLE；FORMAL_ONLY_RESOURCE_GATE=NOT_OBTAINED；FORMAL_ONLY_STATUS=UNRUN_PERMISSION；PASS_FORMAL_ONLY=[]；RESOURCE_GATE_PASS=NOT_OBTAINED；F1/F4=UNRUN_RESOURCE_GATE；PASS_BOUNDED=[]；B1_BLOCKED_BY_CLOSE_RESERVE；B_reserve/B_B1-close=null；MR_CROSS_INSTANCE_ADMISSION=PROPOSED_NOT_EFFECTIVE；STRICT_SEPARATION_INSTANCES=0；IMPLEMENTATION_GATE=CLOSED。
