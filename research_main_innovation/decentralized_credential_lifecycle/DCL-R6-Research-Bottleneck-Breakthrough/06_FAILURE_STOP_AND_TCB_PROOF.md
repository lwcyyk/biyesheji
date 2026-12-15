# 首次失败安全归纳、TCB与停止时延反例

## 范围与证据标签

DCL-R6-Research-Bottleneck-Breakthrough，2026-11-17。ANALYZED：本会话静态数学/源级/文献分析，外部独立复核、代码实现、模型/REF/变异/重放、WSL/容器/服务、动态计量均0。PROVED仅限明示数学模型或静态数据，所有部署/批准/实际资源结论分别列明。

**抽象关系的FAILURE_STOP_SAFETY_PROVED为条件性纸面结论；真实部署安全精化未证。STOP_LATENCY_PROVED=false。** [FAILURE_STOP_PROOF_OBLIGATIONS.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-Research-Bottleneck-Breakthrough/FAILURE_STOP_PROOF_OBLIGATIONS.json)

本节grant专指FORMAL_ONLY模型访问额度，phase token专指批次阶段；D1用户业务批准/原生机会槽另有独立状态，本归纳不承担全原生撤销证明。

状态S=(L,P,I,O,C,E,X,V)：单调latch L、原阶段P、已发grant I、在途O、charged C、原件/完整性E、真实exit或UNKNOWN的X、四轴V。Init中L=false、无grant、P=PRECHECK。所有下述为数学转换约束，当前三原则仍UNDECIDED。

EmitGrant只在L=false、阶段许可、ID唯一且预留持久成功时，原子完成C增加、ID归I/O和向已登记有界channel的hand-off。Latch只把L置true并关闭阶段准入。PhaseAdvance只在L=false且上阶段必需证据完整时进入下一阶段。Consume仅处理原O中的唯一grant，charge不减少。没有reset/refund/restart转换。证据健康时append；丢失/无法核验时标不完整。ConfirmExit仅由身份绑定的真实wait/pidfd/group范围事实触发；否则UNKNOWN。

|保持式|内容|归纳保持依据|
|---|---|---|
|FS-1 Latch|L=true remains true in same attempt/epoch;parent loss defaults admission closed|Latch changes false totrue only;no reset/restart rule|
|FS-2 Grant|after trusted Latch,number of fresh grant handoffs=0|EmitGrant has atomic guard L=false and durabledebit+channel handoff;Latch/Emit linearized;other transitions never emit|
|FS-3 Phase|after Latch,no later stage token;otherwise only P+1 after full required prior evidence|PhaseAdvance guard L=false and complete predecessor evidence|
|FS-4 Ledger|issued/inflight reservations remain charged;no duplicate refund|Grant monotonically adds C;Consume/Stop/Reap do not subtract;ambiguous reserves burned under original contract|
|FS-5 Capture|raw prefixes/identity/time/failed transaction preserved under trusted durable-store assumption;missing evidence never complete|Evidence append preserves ordering if storehealthy;loss/uncertainty clears completeness and cannot create raw|
|FS-6 Exit|no confirmed whole-group exit without exact witness;unknown stays unknown until actual authorized evidence update|ReapConfirm guard requires real identity-bound wait/pidfd/group-empty evidence;signal request never satisfies it|
|FS-7 Verdict|PASS requires full scope+validexec+withinresources+completeraw+confirmedexit+all approvals|product verdict conjunction;FAILexecution can coexist evidence/exitUNKNOWN|
|FS-8 Takeover|parent failure does not reopen admission;stop/exit owner outside failed parent|independent manager+outer role required;absence means liveness/exitUNKNOWN|


初态满足全部保持式。唯一产生grant/token的动作有相同原子latch守卫；Latch单调；其余动作均不发新grant或后续phase，charge不减少；E/X更新也无法制造原件或退出事实。对有限事件长度归纳即得latch后零新grant、F4阻断、旧在途保守计费和失败/UNKNOWN保留，证明无需公平性。

线性化边界重要：预先hand-off且计费的grant随后网络到达属于原在途；先读L=false、随后Latch、最后未重验enqueue，则会在latch后创建新grant。这条三事件TOCTOU是削弱原子规则的具体反例。未来实现必须精化hand-off与持久账之间的顺序/在途界；冻结guard/run_batch没有被本证明自动认证，旧driver的domain/mutation gap和finally缺口仍在。

P2-7的raw保持依真实可用原件/持久store；发生丢失时得到的是正确不完整/UNKNOWN分类，无法从安全归纳推出全故障留存。P2-12四轴V=(execution,resource,evidence,exit)允许FAIL与UNKNOWN并存。完整PASS是全范围/校准/真实独立复核/资源/raw/exit和授权的合取，缺任一事实就拒绝。仅声明“已停止”或填写默认值无法补齐X/E。

## 反例FS-T：公平执行仍可超过60秒

在T0+1740锁存并发出stop；worker正在允许的阻塞I/O中，kill处于pending。T0+1800时I/O仍未返回，无法证明整组退出；T0+1801 I/O才返回，随后kill/reap完成。此等待有限，仍满足最终公平；对任意D可选允许等待>D。CPU/AS上限未被违反也可以出现该轨迹。因此纯异步/无I/O时延上界模型无法给统一60秒完成保证。

活性需要存活的外层主体、公平调度、worker最终可中断或I/O最终返回、有限且无escape/restart的树、可用storage/flush/核验。永久外层或storage失效会进一步破坏最终完成。计时硬界还需delta_detect＋delta_dispatch＋delta_manager＋delta_kernel_or_IO＋delta_reap＋delta_flush＋delta_verify≤60s；各项当前null。晚于1740的失败剩余窗更小。上限CPU rate/TimeoutStop配置只约束或请求动作，无法提供最小处理速率或完成见证。

kernel/PID1负责前置限制、parent死亡/挂起的独立检测与group stop；parent/meter/collector存活时负责可信latch、账、phase与capture；outer observer保存parent失败、真实group/exit或UNKNOWN。合并parent角色不产生外部自监督能力，存活、身份和持久性都需资格。当前SUPERVISOR_QUALIFICATION_NOT_OBTAINED、STOP_LATENCY_UNRESOLVED保持；没有新增常驻进程或系统权限。

FO-P1=USER_APPROVED_SCOPE_ONLY；FO-P2=BLOCKED_NOT_EFFECTIVE；FO-P3=PREPARED_NOT_SUBMITTABLE；FORMAL_ONLY_RESOURCE_GATE=NOT_OBTAINED；FORMAL_ONLY_STATUS=UNRUN_PERMISSION；F1/F4=UNRUN_RESOURCE_GATE；RESOURCE_GATE_PASS=NOT_OBTAINED；PASS_FORMAL_ONLY=[]；PASS_BOUNDED=[]；P2-7/P2-9/P2-12=UNDECIDED，四批准/生效标志false；STRICT_SEPARATION_INSTANCES=0；IMPLEMENTATION_GATE=CLOSED。
