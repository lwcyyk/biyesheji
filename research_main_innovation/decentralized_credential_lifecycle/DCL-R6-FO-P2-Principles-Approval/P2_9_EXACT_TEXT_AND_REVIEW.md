# P2-9完整原文与首次失败审议

## Material Passport

DCL-R6-FO-P2-Principles-Approval；P2PR/review-1；2026-11-17，Asia/Shanghai。ANALYZED：逐条源文本审查及三条一致性分析，方法由当前会话执行，外部独立复核与动态资格证据均为0。原JSON/Markdown全文、精确UTF8字节区间及SHA-256已绑定；原条款和历史批准记录保持。本轮新增代码、输入物化、模型/REF/变异/重放/WSL/平台查询、T0和预算账均为0。

## 完整冻结原文

源：[FO_P2_7_9_12_APPROVAL_TEXT.md](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-M1M5-Decision/FO_P2_7_9_12_APPROVAL_TEXT.md)，源文件SHA-256 `b87511855fdca8f0eb15e1d620db7e3e50b20152ba089dbc2c229fa583eb6f02`；UTF8字节区间[2200,3518)，源行29至48。

以下区块逐字取自源文件，保留原换行和原表述：

```markdown
## P2-9：首次失败阶段屏障

**原合同：** 预检→监督资格→F1→F1独立复核→F4→F4独立复核→终态封存；可信锁存后新grant为0。

**提交条款：** failure_latch→revoke_grants→stop_worker→reap→preserve_evidence→terminal_verdict。采集与持久化贯穿整个停止过程；阶段token仅在上一阶段要求证据齐全时发放。在途额度继续收费。parent失效由PID1/group生命周期及外层观察者接管。

**保持式：** 失败后新grant和后续阶段token为0；预期mutant反例经核验可作校准成功；保留issued/inflight/失败预留；无退款、重置、自动重启

**明确排除的行为：** 以sleep或配置超时当停止硬证明；覆盖缺口后继续F4；由parent自证其死亡/退出

**适用范围：** 冻结10类失败；timeout归入limit/supervisor故障，worker异常归入model异常。

**信任前提：** kernel/PID1可信；父级fail-stop/hang由外层检测；调度时延仍待证。

**失效条件：** grant竞争、阶段跳过、幸存子进程或退出身份丢失。

**审批者确认的决定：** 批准阶段/所有者和零新grant安全规则；STOP_LATENCY_UNRESOLVED保留，具体时延/1在途值须独立数值审议。

状态：READY_FOR_USER_APPROVAL；本阶段未代签。

```

区块SHA-256 `fc7c75bb0d20090ffcc301231bbcefae4ba8f669101da5e090a924469a60a209`。JSON正式源完整文件SHA-256 `2bfe6129c85b0442f8fb81d9b3fa0c7167bc347309d18109086b622c9976f2bb`；该条JSON对象原始字节SHA-256 `f0c56ac708e2c610ff1a42287b1db9b359ea3c218cc93196c6669482da2d79d5`。精确JSON对象及全部冻结状态字段见[P2-9.EXACT_OBJECT.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-P2-Principles-Approval/sources/P2-9.EXACT_OBJECT.json)；提取锁：[EXACT_SOURCE_LOCK.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-P2-Principles-Approval/evidence/EXACT_SOURCE_LOCK.json)。


## 独立条款审议结论

推荐APPROVE_RECOMMENDED，限失败责任与阶段安全规则。当前user_decision=UNDECIDED，四个批准/生效标志false；STOP_LATENCY_UNRESOLVED、合格监督器0保持。

首个关键失败为冻结合同范围内首个非预期模型/参考错误，或所需覆盖、输入、资源、原件、退出条件缺失。已正确检出的预期mutant反例，经原有校准规则核验后属于校准成功。此处保持原条件，没有缩小输入、降低覆盖或修改mutant判断。

|审查情形|冻结触发归属|原则处理|
|---|---|---|
|模型错误|model abnormal exit|非预期baseline反例/错误报告触发阶段失败；已核验预期mutant反例按校准规则处理|
|覆盖不足|domain/coverage|domain/覆盖缺口保留INCONCLUSIVE并阻断后续F4|
|mutation未检出|mutation miss|校准FAIL，缺口保留而非继续搜索其他性质|
|oracle不一致|oracle disagreement|保留两侧原件，差异FAIL|
|resource limit|limit|额度不足/资源命中关闭新grant；旧inflight继续计费|
|counter损坏|counter corruption|保留损坏原件、冻结准入；歧义UNKNOWN，无重置/退款|
|collector失败|collector failure|存活parent负责准入关闭/停止；共享进程失效由PID1/外层接管|
|parent失效|supervisor abnormal|外层存活TCB停止确切group并见证；缺失raw/exit分别UNKNOWN|
|worker异常|model abnormal exit|真实wait/identity/reason用于分类；返回码无法自证完整退出|
|超时|limit/supervisor abnormal|保留STOP_LATENCY_UNRESOLVED；实际超过合同/未知退出分轴记录|
|输出超额|output exceeded|拒绝新增写和语义准入，保留真实已存事实，完整成功资格阻断|
|输入锁错误|input lock error|语义入口前拒绝；维持原十类冻结触发范围|


12个审查情形映射到原10类触发，冻结触发定义保持。原阶段为PRECHECK→SUPERVISION_QUALIFIED→F1→F1_INDEPENDENT_REVIEW→F4→F4_INDEPENDENT_REVIEW→TERMINAL_SEAL。源生命周期为OPEN、FAILURE_LATCHED、ADMISSION_CLOSED、STOP_REQUESTED、EXIT_CONFIRMED_OR_UNKNOWN、EVIDENCE_COMPLETE_OR_PARTIAL、TERMINAL_NO_RESTART；这些名称均来自冻结合同。

动作链严格按原文failure_latch→revoke_grants→stop_worker→reap→preserve_evidence→terminal_verdict。采集/持久化贯穿过程，最后的preserve_evidence动作不会暂停或延后停止期间的raw保护。撤销的是新授权；已经发放/在途额度按原账保留，不退款、不重置、不自动重启。

零新grant的线性化点为可信failure_latch。物理故障发生到检测/锁存的时延、信号到实际停止及reap时延仍待证；原则无法赋予瞬时物理停止能力。失败后阶段token被拒，后续F4保留未执行事实。

collector组件失败且parent存活，由parent关闭准入并停止worker；parent死亡/挂起/共享故障由存活PID1/group生命周期和外层观察者接管。该角色要求不授予新unit、系统权限、额外常驻进程或实际监督器资格。parent自己的异常收据无法代替独立退出见证，缺失raw/exit分别保留UNKNOWN。

T0+1740至T0+1800只表示60秒合同余量。实际证明需调度、I/O、signal/kill/reap、flush/核验及末段失败的剩余窗；STOP_LATENCY_UNRESOLVED保持。具体时延与max_inflight=1都被单独排除；逻辑零新grant安全规则仍可原则审批。完整映射与原10类原文见[P2_9_FAILURE_COVERAGE.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-P2-Principles-Approval/evidence/P2_9_FAILURE_COVERAGE.json)。

FO-P1=USER_APPROVED_SCOPE_ONLY；FO-P2=BLOCKED_NOT_EFFECTIVE；FO-P3=PREPARED_NOT_SUBMITTABLE；FORMAL_ONLY_RESOURCE_GATE=NOT_OBTAINED；FORMAL_ONLY_STATUS=UNRUN_PERMISSION；PASS_FORMAL_ONLY=[]；RESOURCE_GATE_PASS=NOT_OBTAINED；F1/F4=UNRUN_RESOURCE_GATE；PASS_BOUNDED=[]；B1_BLOCKED_BY_CLOSE_RESERVE；B_reserve/B_B1-close=null；MR_CROSS_INSTANCE_ADMISSION=PROPOSED_NOT_EFFECTIVE；STRICT_SEPARATION_INSTANCES=0；IMPLEMENTATION_GATE=CLOSED。
