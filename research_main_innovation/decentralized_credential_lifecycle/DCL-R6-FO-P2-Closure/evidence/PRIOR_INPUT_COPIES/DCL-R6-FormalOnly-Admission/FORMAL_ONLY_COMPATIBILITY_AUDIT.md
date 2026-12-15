# 执行适配差异与独立实施许可

## Material Passport

DCL-R6-FormalOnly-Admission；FO-Admission/review-1；2026-11-16，Asia/Shanghai。ANALYZED：冻结源码/AST、现有输入文件发现、条件计量/字节式及政策批准记录。本轮模型/夹具导入与调用、F1/F4、WSL、平台查询、基础设施实现均为0。

**六类适配缺口已具体化；本轮新增适配/资源监督代码0。** [COMPATIBILITY_GAP_MATRIX.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FormalOnly-Admission/evidence/COMPATIBILITY_GAP_MATRIX.json)

|缺口|实际原因|必需修改|语义边界 / 代码许可|
|---|---|---|---|
|Import|f1_check6 imports guard.LimitReached; compare8 imports ROOT/write/digest; guard31-42 exact namespace and Unix deps|reviewed isolated compatibility/import facade for mathematical APIs; no successful require_formal_admission stub|function bodies unchanged; dependency binding is reviewable；需要独立代码许可|
|I/O|compare save_input/check_case use old ROOT and write; run_batch old reports/summary paths|new bounded result namespace, exact codec, input bytes and raw completeness mapping|I/O observations only; no changed transition/cost semantics；需要独立代码许可|
|Resource|guard.Budget requires _TICKET/native kernels/watchdog/old ledger; old service memory4GiB vs FO1GiB|qualified independent limits/meter/parent and bounded collector|execution infrastructure only；需要独立代码许可|
|Input lock|92runtime JSON absent; per-test descriptors and recipe hashes are not materialized input SHA|approved materialization then canonical bytes/hash/oracle alignment before model entry|exact frozen domains; no shrinking/extra assumptions；需要独立代码许可|
|Evidence|summary/result report counts exist but no complete lossless byte bound/stream and collector enforcement|bounded prewrite capture, exact required manifest, verifier, failure states|new independent result category only；需要独立代码许可|
|First failure|old driver continues after F1 limit/domain/coverage gaps and F4 mutation gaps|explicit stage barrier; unexpected failure stops, expected mutation counterexample remains calibration success|scheduling only, per-job semantic outcome unchanged；需要独立代码许可|


优先复用原模型函数体与成熟内核机制。现有run_batch必须保留原require_formal_admission；独立类别不通过伪造一个成功的同名native gate进入旧入口。兼容facade仅能为已批准数学API提供明确依赖，新入口有自己的资格门。

当前driver对F1 limit/domain/coverage gap仍会继续循环，F4 mutation未检出也只在末尾合并gap。新调度应在意外baseline失败/资源/域/覆盖缺口时停止推进，F1独立复核通过后才进入F4；预期mutant反例验证成功属于校准成功。这是调度与证据契约差异，不改变各job的原转换和费用语义。[ORACLE_AND_FIRST_FAILURE_RULES.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FormalOnly-Admission/evidence/ORACLE_AND_FIRST_FAILURE_RULES.json)

|拟议文件（当前均缺席）|目标函数 / 职责|保持式与回退|
|---|---|---|
|D:\毕业设计\research_main_innovation\decentralized_credential_lifecycle\DCL-R6-FormalOnly-Infrastructure-PROPOSED\src\fo_adapter.py|load_locked_functions / materialize_inputs / execute_F1_then_F4；Import/I/O/failure-stage scheduling|no semantic function-body changes；old run_batch remains native-gated；F1 inconclusive/coverage gap blocks F4；withdraw isolated candidate namespace/version; retain all failures, old closed ledgers and evidence; never resume old budget|
|D:\毕业设计\research_main_innovation\decentralized_credential_lifecycle\DCL-R6-FormalOnly-Infrastructure-PROPOSED\src\fo_launcher.py|qualify_limits / start_once / stop_and_reap；resource binding and independent lifecycle|pre-start tree enforcement；parent+collector resources included；no automatic restart；withdraw isolated candidate namespace/version; retain all failures, old closed ledgers and evidence; never resume old budget|
|D:\毕业设计\research_main_innovation\decentralized_credential_lifecycle\DCL-R6-FormalOnly-Infrastructure-PROPOSED\src\fo_meter.py|predebit / verify_counter / seal；trusted monotonic visit accounting|all semantic/ref/replay/validation work charged；corruption fails closed；no old ledger initialization；withdraw isolated candidate namespace/version; retain all failures, old closed ledgers and evidence; never resume old budget|
|D:\毕业设计\research_main_innovation\decentralized_credential_lifecycle\DCL-R6-FormalOnly-Infrastructure-PROPOSED\src\fo_evidence.py|capture_stream / reserve_bytes / commit_result / build_manifest；bounded raw IO/byte/file/temp handling|all sinks covered before write；no trace truncation followed by PASS；archive work shares time/resources；withdraw isolated candidate namespace/version; retain all failures, old closed ledgers and evidence; never resume old budget|
|D:\毕业设计\research_main_innovation\decentralized_credential_lifecycle\DCL-R6-FormalOnly-Infrastructure-PROPOSED\src\fo_oracle.py|verify_inputs / replay_and_check / review_complete_scope；independent raw/evidence checks|F4 reference remains separate；F1 same-relation replay provenance explicit；absence claim requires complete traversal proof/recheck plan；withdraw isolated candidate namespace/version; retain all failures, old closed ledgers and evidence; never resume old budget|
|D:\毕业设计\research_main_innovation\decentralized_credential_lifecycle\DCL-R6-FormalOnly-Infrastructure-PROPOSED\src\fo_regression.py|resource_boundary_cases / mutation_coverage / namespace_negative；isolated qualification tests|12resource violations；model functions unchanged；no original native gate PASS；withdraw isolated candidate namespace/version; retain all failures, old closed ledgers and evidence; never resume old budget|
|D:\毕业设计\research_main_innovation\decentralized_credential_lifecycle\DCL-R6-FormalOnly-Infrastructure-PROPOSED\inputs\FO_RESOURCE_CONTRACT.json|data schema only；exact approved numeric/profile policy|no mandatory null before effect；withdraw isolated candidate namespace/version; retain all failures, old closed ledgers and evidence; never resume old budget|
|D:\毕业设计\research_main_innovation\decentralized_credential_lifecycle\DCL-R6-FormalOnly-Infrastructure-PROPOSED\review\FO_EXECUTION_LOCK.json|hash/argv/input/resource/oracle binding only；execution lock|all actual files exist and hashes recompute；withdraw isolated candidate namespace/version; retain all failures, old closed ledgers and evidence; never resume old budget|


八文件位于独立PROPOSED目录，现SHA均null，created_now=false。新增launcher、meter、IO、oracle和负向测试各有独立实施许可入口。测试包含12资源边界、语义函数体hash一致、input/输出namespace、native门隔离及首失败stage barrier。资源增量保持null，版本manifest/精确锁和回退保留失败义务已定义。[INFRASTRUCTURE_CHANGE_REQUEST.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FormalOnly-Admission/evidence/INFRASTRUCTURE_CHANGE_REQUEST.json)

本轮任务书明确“本轮禁止直接写入新的执行适配或资源监督代码”，当前据此只完成reviewable差异申请。[TASK_REQUEST.txt](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FormalOnly-Admission/evidence/TASK_REQUEST.txt)

FO-P1=USER_APPROVED_SCOPE_ONLY；FO-P2=BLOCKED_NOT_EFFECTIVE；FO-P3=PREPARED_NOT_SUBMITTABLE。FORMAL_ONLY_RESOURCE_GATE=NOT_OBTAINED；FORMAL_ONLY_STATUS=UNRUN_PERMISSION；PASS_FORMAL_ONLY=[]。RESOURCE_GATE_PASS=NOT_OBTAINED；F1/F4=UNRUN_RESOURCE_GATE；PASS_BOUNDED=[]；B1_BLOCKED_BY_CLOSE_RESERVE；B_reserve=null；B_B1-close=null；MR_CROSS_INSTANCE_ADMISSION=PROPOSED_NOT_EFFECTIVE；STRICT_SEPARATION_INSTANCES=0；IMPLEMENTATION_GATE=CLOSED。
