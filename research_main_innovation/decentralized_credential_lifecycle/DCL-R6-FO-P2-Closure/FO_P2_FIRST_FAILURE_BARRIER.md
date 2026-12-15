# 首次失败停止与collector接管合同

## Material Passport

DCL-R6-FO-P2-Closure；FO-P2-Closure/review-1；2026-11-17，Asia/Shanghai。ANALYZED：冻结源码/92输入只读核验、数学包络及合同决策。本轮模型/参考/变异/重放/WSL/平台查询0，92输入复制或重新物化0，新机制/基础设施代码0。

**停止规范已收敛，实现/资格0。** 正常阶段只能依真实原件逐级进入：预检→监督资格→F1→F1独立复核→F4→F4独立复核→终态封存。[FIRST_FAILURE_STOP_CONTRACT.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-P2-Closure/evidence/FIRST_FAILURE_STOP_CONTRACT.json)

|触发|结果类别|检测者|停止/证据责任|
|---|---|---|---|
|limit|INCONCLUSIVE_LIMIT|meter/kernel/parent|no new grants; no F4; record charged prefix|
|domain/coverage|INCONCLUSIVE_DOMAIN_OR_COVERAGE_GAP|adapter/phase verifier|hold phase token; do not shrink domain|
|mutation miss|FAIL_CALIBRATION|phase verifier|no stage advancement; expected verified mutant CE is separate success|
|oracle disagreement|FAIL_DIFFERENTIAL|oracle/parent|preserve both raw sides; no assumed truth|
|input lock error|FAIL_INPUT_LOCK|parent precheck|deny worker/model entry|
|counter corruption|FAIL_RESOURCE_COUNTER|trusted meter|no reinit/refund/regrant; ambiguity UNKNOWN|
|collector failure|FAIL_COLLECTOR_PLUS_EVIDENCE_UNKNOWN|parent; if dead/hung PID1 and outer controller|stop group; preserve only verified raw prefix|
|output exceeded|INCONCLUSIVE_OUTPUT|prewrite IO owner|deny new artifact bytes and semantic grants; no truncation followed by PASS|
|model abnormal exit|FAIL_MODEL_OR_RESOURCE|parent wait/reap|cause classified from raw,not guessed from return code|
|supervisor abnormal|FAIL_SUPERVISOR_PLUS_UNKNOWN_AXES|ambient PID1/outer verifier|whole-group cleanup; missing own receipt never treated as success|


失败在可信parent锁存后，禁止再发新的grant和后续阶段token；已发或在途工作继续计费，实际指令停止依kernel/manager调度，不假定瞬时停止。最大在途额度与detect/dispatch/kill/reap界仍需资格。

collector组件失败且parent存活时，parent关闭准入、停止确切worker并保存可核验prefix。parent异常/死亡/挂起时，PID1依据事先资格化的unit/group生命周期约束负责清理；外层观察者保存真实unit/exit或UNKNOWN。丢失的raw不被后层伪造。

FAIL对应实际输入/计数/模型/参考/collector/supervisor错误；资源/域/输出超额或覆盖缺口保留INCONCLUSIVE，无法证实退出/原件时保留UNKNOWN。被指定的mutant反例经核验属于校准成功，一致拒绝已知非法输入仅为validation agreement。

旧driver缺口位置已按真实source line/hash锁定：F1 limit/domain结果不立即停、mutation gap累积后才判、F4mutation gap晚判、finally原件可能失败。此次没有修改任何位置。[DRIVER_BOUNDARY_POSITIONS.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-P2-Closure/evidence/DRIVER_BOUNDARY_POSITIONS.json)

FO-P1=USER_APPROVED_SCOPE_ONLY；FO-P2=BLOCKED_NOT_EFFECTIVE；FO-P3=PREPARED_NOT_SUBMITTABLE；FORMAL_ONLY_RESOURCE_GATE=NOT_OBTAINED；FORMAL_ONLY_STATUS=UNRUN_PERMISSION；PASS_FORMAL_ONLY=[]；RESOURCE_GATE_PASS=NOT_OBTAINED；F1/F4=UNRUN_RESOURCE_GATE；B1_BLOCKED_BY_CLOSE_RESERVE；B_reserve/B_B1-close=null；MR_CROSS_INSTANCE_ADMISSION=PROPOSED_NOT_EFFECTIVE；STRICT_SEPARATION_INSTANCES=0；IMPLEMENTATION_GATE=CLOSED。
