# 旧driver必要阶段屏障与故障责任

## Material Passport

DCL-R6-FO-InputBound；FO-InputBound/review-1；2026-11-17，Asia/Shanghai。STATIC_DATA＋SOURCE_BOUND_ANALYSIS。92份实际JSON已物化；模型、夹具、参考、变异函数调用0，新生成器/adapter/meter/collector/supervisor/journal机制代码0，WSL0。

**审查PASS_STATIC；屏障尚未修复。** [FIRST_FAILURE_BARRIER_AUDIT.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/evidence/FIRST_FAILURE_BARRIER_AUDIT.json)

|触发|实际旧路径|必需独立路径|
|---|---|---|
|F1 baseline INCONCLUSIVE_LIMIT|append result, continue later F1/F4; final FINISHED_WITH_GAPS|STOP before F4; no full-domain PASS|
|F1 baseline INCONCLUSIVE_DOMAIN|same final-gap treatment, no immediate stage barrier|STOP advancement; explicit uncompleted domain|
|F1 mutant not COUNTEREXAMPLE_FOUND|coverage_gaps append then continue|calibration gap stops advancement|
|F1 unexpected baseline CE|save result/replay then returns4|preserve this stop and classify source/model/protocol before new execution|
|F4 baseline mismatch|check_case report then returns5|preserve stop; complete raw input and both implementations retained|
|F4 mutation not detected|append and continue; only final gap flag|STOP and no accepted PASS|
|model LimitReached|except LimitReached returns124; finally write summary and budget.close(pass)|independent parent must deny/reap, bounded collector retains prefix; no retry|
|model/oracle exception|except sets MODEL_ERROR/traceback then finally write|all bounded raw/trace obligations; trusted parent confirms exit|
|exception in finally output|can escape final status persistence|collector/parent failure record independent; no self-reported closure|
|collector failure|no independent FO collector or persistence fallback exists|named parent must terminate scope, keep evidence incomplete/UNKNOWN; actual implementation absent|


意外baseline反例应保存完整输入/轨迹并在剩余预算内重放后停止。资源、域、未命中mutation及oracle/collector错误都不能静默推进到F4。被指定且独立核验的mutant反例是校准成功；已知非法输入一致拒绝只属于输入校验一致。

模型结束后的关闭应由独立parent/manager、真实子进程等待和scope identity承担。旧budget.close为pass、finally输出还可能失败，现代码未提供FO collector死亡后的独立保存者。当前不修改driver、不运行测试。

FO-P1=USER_APPROVED_SCOPE_ONLY；FO-P2=BLOCKED_NOT_EFFECTIVE；FO-P3=PREPARED_NOT_SUBMITTABLE；FORMAL_ONLY_RESOURCE_GATE=NOT_OBTAINED；FORMAL_ONLY_STATUS=UNRUN_PERMISSION；PASS_FORMAL_ONLY=[]；RESOURCE_GATE_PASS=NOT_OBTAINED；F1/F4=UNRUN_RESOURCE_GATE；B1_BLOCKED_BY_CLOSE_RESERVE；B_reserve/B_B1-close=null；MR_CROSS_INSTANCE_ADMISSION=PROPOSED_NOT_EFFECTIVE；STRICT_SEPARATION_INSTANCES=0；IMPLEMENTATION_GATE=CLOSED。
