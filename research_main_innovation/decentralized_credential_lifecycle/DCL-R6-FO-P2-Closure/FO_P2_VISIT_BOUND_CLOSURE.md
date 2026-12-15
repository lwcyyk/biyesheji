# 完整访问、粗组合界与计量去重

## Material Passport

DCL-R6-FO-P2-Closure；FO-P2-Closure/review-1；2026-11-17，Asia/Shanghai。ANALYZED：冻结源码/92输入只读核验、数学包络及合同决策。本轮模型/参考/变异/重放/WSL/平台查询0，92输入复制或重新物化0，新机制/基础设施代码0。

**F1资源准入访问界仍未闭合。** 本轮新增了条件有限组合界；它解决数学有限性补充，未证明实际访问量≤现有预算。[F1_EXHAUSTIVE_BOUND_REVIEW.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-P2-Closure/evidence/F1_EXHAUSTIVE_BOUND_REVIEW.json)

保持冻结输入和旧12k/8k soft cut。假想研究完整已编码检查关系时，去掉CFG Partition/Restore往返不会改变其他数据、Stop/genesis根或violation判断：online仅禁用动作，没有业务守卫要求offline，monitor也不读online。此投影只用于证明包络，未用于删减实际checker状态。最终可达性向量最多2^C种。

设D≤12C为成功commit数，最后overflow commit至多1。其余非网络事件：Transfer/Fetch/ReadyState/ReadyUse≤7(C−1)，Retire≤C，Recover/Rollback共享单调recovery_done≤C，Consume≤1+D、LateResult≤1+D，首个坏ghost相关至多2。故非网络长度L≤45C−2。每步分支B≤15C＋7(12C＋1)＋19C＋4=118C＋11。

因此U(C)≤2^C×Σ(k=0…L)B^k。坏状态和domain overflow状态由实际checker检查后停止扩展；ready_confusion若移除monitor可无限追加ghost，所以该界严格绑定当前到首个违例停止的checker。[DRIVER_BOUNDARY_POSITIONS.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-P2-Closure/evidence/DRIVER_BOUNDARY_POSITIONS.json)

|输入|Cfg|旧pop+replay上界|L / B|完整checked-graph粗界位数|实际完整访问 / 准入|
|---|---|---|---|---|---|
|SMOKE_UNKNOWN|2|24000|88 / 247|212|null；未证明旧cut内穷尽|
|RELEASE_EMPTY|1|24000|43 / 129|92|null；未证明旧cut内穷尽|
|BRANCH_UNKNOWN|3|24000|133 / 365|342|null；未证明旧cut内穷尽|
|M_double_child|3|16000|133 / 365|342|null；未证明旧cut内穷尽|
|M_drop_rho|2|16000|88 / 247|212|null；未证明旧cut内穷尽|
|M_drop_hist|2|16000|88 / 247|212|null；未证明旧cut内穷尽|
|M_drop_dedup|2|16000|88 / 247|212|null；未证明旧cut内穷尽|
|M_stale_cache|2|16000|88 / 247|212|null；未证明旧cut内穷尽|
|M_reset_budget|2|16000|88 / 247|212|null；未证明旧cut内穷尽|
|M_ready_confusion|2|16000|88 / 247|212|null；未证明旧cut内穷尽|
|M_rollback|2|16000|88 / 247|212|null；未证明旧cut内穷尽|
|M_relabel_origin|2|16000|88 / 247|212|null；未证明旧cut内穷尽|
|POST_TAKEOVER_B|2|24000|88 / 247|212|null；未证明旧cut内穷尽|
|CHAIN|3|24000|133 / 365|342|null；未证明旧cut内穷尽|
|RECOVERY_ABORT|2|24000|88 / 247|212|null；未证明旧cut内穷尽|


Cfg1/2/3的U分别有92/212/342位，精确十进制数和逐job输入SHA在机器证明中。该粗上界很大，不意味着实际需求很大；上界超过预算不能证明必需访问超额。BFS首个反例的最短投影还给出replay行数≤L+1，但寻找它的访问数依然可能超过soft cut。

|原cut工作项|上界|
|---|---|
|F1_baseline_pops|72000|
|F1_mutant_pops|72000|
|F1_all_replays|144000|
|KEY|72|
|F4_baseline_including_REF_validation_strategy_replay|432579|
|F4_mutants_including_REF_validation_replay|120182|
|合计|840833|
|加资格原提案100000|940833|
|新增独立oracle|null|
|N_FO完整max|null|


F4保持552761，已含77比较、10mutant、REF、validation和策略重放；其内建oracle不能再次加入总和。F1原288072也已包含mutant/replay及KEY72。只有真正新增的独立工作才加入。COST1 z+fee、CE5_FULL、G64和h≤2语义保持，未运行解释器。

需要分别审议“资源受控的有限尝试”与“保证整个域在限额内完成”。前者可以在合格硬界下以INCONCLUSIVE结束，仍保留全部92输入域；PASS必须真实完成要求范围。当前两种模式均未获得新的资源资格/执行许可。[EXECUTION_AND_VERIFIER_MODE_OPTIONS.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-P2-Closure/evidence/EXECUTION_AND_VERIFIER_MODE_OPTIONS.json)

FO-P1=USER_APPROVED_SCOPE_ONLY；FO-P2=BLOCKED_NOT_EFFECTIVE；FO-P3=PREPARED_NOT_SUBMITTABLE；FORMAL_ONLY_RESOURCE_GATE=NOT_OBTAINED；FORMAL_ONLY_STATUS=UNRUN_PERMISSION；PASS_FORMAL_ONLY=[]；RESOURCE_GATE_PASS=NOT_OBTAINED；F1/F4=UNRUN_RESOURCE_GATE；B1_BLOCKED_BY_CLOSE_RESERVE；B_reserve/B_B1-close=null；MR_CROSS_INSTANCE_ADMISSION=PROPOSED_NOT_EFFECTIVE；STRICT_SEPARATION_INSTANCES=0；IMPLEMENTATION_GATE=CLOSED。
