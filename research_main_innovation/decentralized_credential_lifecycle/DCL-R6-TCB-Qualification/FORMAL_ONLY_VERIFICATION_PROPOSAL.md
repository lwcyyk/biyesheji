# F1/F4独立形式化验证可行性提案

## Material Passport

DCL-R6-TCB-Qualification；TCBQ/review-1；2026-11-16，Asia/Shanghai。ANALYZED＋READ_ONLY_HOST_OBSERVED。新增证据来自8条完整只读采集命令、注册KEY_READ和宿主卷API，另保存1次引导查询观察。本轮Linux exec/发行版启动/DCL业务/故障注入/F1/F4执行均为0。

**有条件可另立FORMAL_ONLY_BOUNDED_CHECK；当前UNRUN_PERMISSION。** 本轮只读源码/AST和代数分析，模型导入、夹具生成、求解、参考枚举及重放均为0。提案SHA-256 `71003d0f8fd710d029f5f073e41d991fcf7fcf9b88878cb7f912f1e273c9956c`。[FORMAL_ONLY_CONTRACT_DRAFT.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-TCB-Qualification/proposals/FORMAL_ONLY_CONTRACT_DRAFT.json)

F1的f1_model/f1_check检查有限应用状态、静态每Cfg提交oracle及独立ghost/历史监视器；F4的DP与参考解释器针对有限数据、策略和累计费用。这些核心计算未查询真实C09/MR。其原生网络、内核停进程、PBFT实现、秘密流、物理存储与故障精化前提仍为ABSTRACTION_GAP。

原run_batch在模型语义import之前调用require_formal_admission；guard513–544要求原FORMAL ticket、完整C00–C12/范围/账、真实C09、MR和startup门。当前入口保持原样。独立类别必须使用经单独批准的新命名空间、资源资格、结果载体和适配器；本轮未绕过或调用原入口。[run_batch.py:4](D:/毕业设计/DCL-R6-isolated-verification/ra01/src/run_batch.py:4) [guard.py:513](D:/毕业设计/DCL-R6-isolated-verification/ra01/src/guard.py:513)

直接复用还存在依赖耦合：f1_check导入guard.LimitReached；compare导入guard.ROOT/write/digest；guard含Unix模块及严格batch14路径身份。复制到另一个目录无法自行满足N.load的固定路径。未来可审最小import/I/O/计量适配，保持原关系、监视器、DP、参考及夹具函数体字节绑定。新适配器及其一致性审查hash当前null，原64源/输入保持原字节。[FORMAL_SOURCE_DEPENDENCIES.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-TCB-Qualification/evidence/FORMAL_SOURCE_DEPENDENCIES.json)

|冻结任务范围|静态计数 / 适用条件|
|---|---|
|F1|15 jobs：6 baseline＋9 mutant；soft pop≤144000，replay另≤144000，认证谓词表72行|
|F4|13夹具＋G64=77输入；h0/1/2，m0…20，baseline DP调用≤9702，参考solve231|
|F4变异|10对，DP调用≤630，参考solve≤30；短路只减少该上界|
|直接策略表|动作4/观察标签4，h0/1/2分别最多1/4/1024策略；参考保证只适用这三个h|
|输入验证预付|≤10593次入口×每输入≤6state，条件预付≤63558访问；其他访问仍另计|
|完整可行性|全scope能否在1百万访问、既定内存与1800秒完成尚未证明|


上述范围绑定当前编码任务表。旧纸面规格中的坏身份25/125组合等域未由这15个job自动穷举；72行KEY表也只检查认证谓词。后续只能对实际声明并完成的编码范围授予有限结果。

可单独申请的小范围为COST1 baseline与stagewise_max变异。对最多6state、2初始项、每动作/状态≤2segment，3个非STOP动作、4观察及h≤2：DP win调用按h的粗界为1、13、157；参考树访问粗界为2、6、14。连同6-state验证预付及策略重放，baseline上界23242，变异对上界18811，总访问条件粗界42053。该计算未执行求解，也未证明实际heap/I/O/墙钟；结果仍需真正独立参考。[FORMAL_STATIC_SCOPE_AND_COUNTS.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-TCB-Qualification/evidence/FORMAL_STATIC_SCOPE_AND_COUNTS.json)

|拟独立资源政策|生效前提|
|---|---|
|total_visits|1000000|
|calibration_visits_within_total|100000|
|wall_seconds|1800|
|calibration_soft_seconds|300|
|prequalification_seconds|120|
|per_process_RLIMIT_AS|1073741824|
|aggregate_worker_memory_bytes|1073741824|
|worker_tree_tasks_max|4|
|CPU_rate_cores|1|
|CPU_total_seconds|null|
|max_FD|null|
|max_output_bytes|null|
|max_kernel_kill_delay|null|


上述数字为新类别待批上限；实际provider/监督器资格尚缺。单进程AS1GiB、worker树memory1GiB、tasks4和CPU速率≤1核需在首条模型指令前由合格内核机制施加。cpu.max的速率约束另有CPU总时长及终止延迟证明责任，CPU_total_seconds仍null；RLIMIT_AS也不能替代进程树总量。宿主/监督者必须有自己的成本和期限。旧失败监督器不会因新类别名称自动获得资格。

baseline、mutant、参考、输入验证、重放和失败共同消耗一个新类别的单调预算，重启/重跑不自动重置。这里的新账只是未来专项授权提案，当前未创建；它无法修改或返还旧batch账。硬内存/CPU/任务/墙钟界、超限停止/回收和输出证据需独立验收。

授予范围仅为完整指定有限job/输入的FORMAL_ONLY结果。F1监视器独立于转换守卫，但重放使用同一关系；F4 DP与direct policy/trace解释器逻辑分离，生成数据和harness来源仍共享。h>2、原生行为、真实故障、部署安全或架构原创性均需另证。达到资源/seq域界须记INCONCLUSIVE_LIMIT/INCONCLUSIVE_DOMAIN；变异未命中记覆盖缺口。

新结果只进入FORMAL_ONLY_RESULTS / PASS_FORMAL_ONLY，当前为空。原RESOURCE_GATE_PASS=NOT_OBTAINED、F1/F4=UNRUN_RESOURCE_GATE及PASS_BOUNDED=[]继续。新类别资源门和执行授权需明确批准，当前FORMAL_ONLY_RESOURCE_GATE=NOT_OBTAINED；缺失可执行隔离条件时也继续UNRUN。

RESOURCE_GATE_PASS=NOT_OBTAINED；F1/F4=UNRUN_RESOURCE_GATE；MR_CROSS_INSTANCE_ADMISSION=PROPOSED_NOT_EFFECTIVE；PASS_BOUNDED=[]；FORMAL_ONLY_RESOURCE_GATE=NOT_OBTAINED；FORMAL_ONLY_STATUS=UNRUN_PERMISSION；PASS_FORMAL_ONLY=[]；STRICT_SEPARATION_INSTANCES=0；IMPLEMENTATION_GATE=CLOSED。
