# 212MiB容量主裁决C

## Material Passport

DCL-R6-FO-P2-Closure；FO-P2-Closure/review-1；2026-11-17，Asia/Shanghai。ANALYZED：冻结源码/92输入只读核验、数学包络及合同决策。本轮模型/参考/变异/重放/WSL/平台查询0，92输入复制或重新物化0，新机制/基础设施代码0。

**主裁决C：FO_OUTPUT_BOUND_UNRESOLVED_EXACT。** 完整字节与文件上界均未取得；本轮没有冻结输入族聚合容量矛盾见证。[CAPACITY_DECISION.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-P2-Closure/evidence/CAPACITY_DECISION.json)

|证据量|值|逻辑含义|
|---|---|---|
|B_policy|222298112|212MiB原值|
|完整声明计量下界N_min|223607|已保存源/数据证明的条件下界|
|J_min|82063769|367N下界|
|B_min|82305250|含92实际输入及已知其他最小原件|
|J_max old-cut条件|401077818|超过政策的上界不证明实际超额|
|N_FO/J_max_complete/B_total_max/F_total_max|null|新执行完整义务未闭合|


367N针对旧scalar两行JSONL原始成功事务。238/239最大行需固定ABI/编码/数字界；最多一个失败事务可在final intent失败前已追加两行，故旧范围条件上界477N+477。初始prefix、qualification及新oracle分别计量，不能当成完整新FO上界。

原G64的64MiB raw子池条件冲突继续只适用于明确的journal归属；212MiB总包络的最低必需字节仍低于cap。未把原百万计量前缀或旧条件上界改写为真实job超额。

逐项输出必须按J＋input＋result＋新oracle＋streams＋metadata＋temporary＋实际archive层相加，不能将已嵌入REF/replay再次计量。未来所有编码字节均须在写入前计费；设置cap本身不等于已实现完整lossless收集。

最小字段/合同限制如下，找到后即停止扩展：

|组|实际生产者|具体未定字段|最小合同义务|
|---|---|---|---|
|M1|fo_oracle.py|certificate_chunks_max / certificate_bytes_max / extra_visits_max|explicitly choose verifier trust/semantic level: approved existing-checker provenance review, independent certificate, or charged full recheck; no unsupported stronger-independence claim|
|M2|run_batch.py summary + new namespace adapter|session_UTF8_bytes_max / relative_path_bytes_max / namespace_depth_max / traceback_repr_bytes_max|fix actual identity/path set and byte-based error profile; overlimit invalidates PASS|
|M3|fo_evidence.py all stream writers|per_stream_bytes_max / total_raw_bytes_max / framing_overhead_max / write_count_max|all streams precharged; overflow stops with raw-prefix/incomplete flag; no accepted PASS|
|M4|fo_evidence.py/fo_launcher.py|writer_set / live_staging_files_max / failed_staging_files_max / sample_count_max / receipt_bytes_max|closed catalogue of every writer; bound first-failure and sealing extras before write|
|M5|fo_launcher.py/parent+manager|parent_CPU_AS_FD_max / manager_response_bound / detect_dispatch_kill_reap_bound / max_inflight_grants|limits precede first instruction; deny fresh grants at latch, charge already admitted work; no instantaneous physical-stop assumption|


新增typed F1 state补充：source业务/证书/cfg节点界512/576/1280；3cfg、37Stop、40ghost等共≤27856节点，取32768节点包络。所有模型state字符串ASCII且hash≤64，JSON token≤66，正常indent2上下文深度<64，每节点256字节给出条件8MiB/state上界。此值属于源级结构推导；实测大小与运行quota分别保持未取得、未变更。异常、session/path、新oracle和parent字段不在该profile内。[F1_TYPED_STATE_WIRE_ENVELOPE.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-P2-Closure/evidence/F1_TYPED_STATE_WIRE_ENVELOPE.json)

合同调整义务限于：锁定M1复核/结果模式；闭合M2–M4的byte/file格式与所有writer；资格化M5的真实强制提供者。若改lossless格式或数值cap，需新的FO-P2精确批准；本轮212MiB和256均未改变。

FO-P1=USER_APPROVED_SCOPE_ONLY；FO-P2=BLOCKED_NOT_EFFECTIVE；FO-P3=PREPARED_NOT_SUBMITTABLE；FORMAL_ONLY_RESOURCE_GATE=NOT_OBTAINED；FORMAL_ONLY_STATUS=UNRUN_PERMISSION；PASS_FORMAL_ONLY=[]；RESOURCE_GATE_PASS=NOT_OBTAINED；F1/F4=UNRUN_RESOURCE_GATE；B1_BLOCKED_BY_CLOSE_RESERVE；B_reserve/B_B1-close=null；MR_CROSS_INSTANCE_ADMISSION=PROPOSED_NOT_EFFECTIVE；STRICT_SEPARATION_INSTANCES=0；IMPLEMENTATION_GATE=CLOSED。
