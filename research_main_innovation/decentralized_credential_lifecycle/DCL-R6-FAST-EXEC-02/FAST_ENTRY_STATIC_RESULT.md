# FAST_ENTRY_STATIC_RESULT

2026-11-18，Asia/Shanghai。授权：`FAST_EXEC_02_SINGLE_FILE_STATIC_MAINTENANCE`。最终裁决：**A — STATIC_ENTRY_READY**。该状态表示单文件调用适配与静态检查完成，后续两例申请可提交审议；外部资格及动态授权继续独立。

## 交付与范围

新代码严格采用上轮指定路径：[src/exploratory_entry.py](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-02/src/exploratory_entry.py)，334行，21866字节，SHA-256：

`e22b933c878c4fae9a57dd8f0f96fdcfbd2c552ac583fece302cc5ab8b7c1675`

完整新增差异见[exploratory_entry.diff](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-02/evidence/exploratory_entry.diff)。新增运行代码文件1；F1/F4、参考解释器、原driver、guard、92份JSON及其他运行机制文件修改均0。模型/reference/mutant/replay调用、业务模块导入、入口运行/--help、WSL/容器/服务、动态资格测试与资源测量全部0。Python语法编译只生成内存code object，未执行code object、未产生pyc。

## 原阻断与本次处理

旧[run_batch.py:5](D:/毕业设计/DCL-R6-isolated-verification/ra01/src/run_batch.py:5)导入前要求旧正式门，随后遍历整批。[guard.py:513](D:/毕业设计/DCL-R6-isolated-verification/ra01/src/guard.py:513)及其ticket/资格/账不变。数学单实例API的函数体没有内部FORMAL门；其模块顶层导入会连接guard。适配器采用固定源码哈希＋原FunctionDef AST装载，避开模块顶层副作用，创建自己的局部命名空间；没有假guard模块、成功gate stub、sys.path注入或旧gate修改。

此做法复用现有单实例函数，入口中没有复制转换、不变量、累计费用、DP或TRACE-REF算法。原定义逐一绑定16个AST摘要，代码只为它们提供显式全局依赖。详情见[STATIC_CHECK.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-02/evidence/STATIC_CHECK.json)及[原件锁](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-02/evidence/IMMUTABLE_TARGET_LOCK.json)。

|模式|冻结输入与准确API|原始范围|
|---|---|---|
|f1-smoke|SMOKE_UNKNOWN.json → f1_check.run(params,mutant,budget,soft_limit=12000)|O→C、limit1、none mutant；原violations monitor；无自动replay|
|f4-cost1|COST1.json → compare.check_case(payload,budget)|原h=0/1/2、m=0…20，普通/压缩DP、独立REF.solve和原REF.interpret见证检查；无mutant|

F4一次顶层实例内含既有固定参考循环，这些操作均需下一轮执行许可。原check_case本体完整复用。输入读取/结果write和Budget接口属于本次行政调用适配：save_input返回本次原件身份；write只接受既有COST1报告路径并映射至工作区单一文件。原输入字节另以input.json保留。原durable Budget没有被调用或重置；其visit接口绑定标准Counter回调，沿用原validation precharge。该数量仅为进程内诊断，`trusted_visit_count=null`，不构成可信计量或正式资源收据。

## 身份、调度与输出检查

- 参数仅有--mode与--run-id；两种模式与两个固定run slot逐一绑定。任意外部输入路径、模型名或h/m覆盖参数均不在CLI中。
- 每次进入前验证7份源码哈希、所选原JSON的固定路径/字节数/SHA、模型身份与严格类型。被校验的同一份内存字节用于后续AST/JSON解析。
- main只调用一次dispatch_one，其if/else分别只调用一次F1.run或check_case；没有任务发现、fixtures/generated、mutant或自动第二实例。
- .started及输入/结果文件采用固定文件名、目录FD、O_EXCL和O_NOFOLLOW；工作区必须是新的私有有界tmpfs。stdout/stderr必须是该目录内各自新建的真实常规文件FD。
- 原模型返回的PASS_BOUNDED仅留在`engine_result_unqualified`/`engine_report_unqualified`内，外层始终标记`EXPLORATORY_NOT_FORMAL_ONLY_QUALIFIED`、`formal_grants=[]`；外层退出/原件核验保持PENDING，worker自身不签最终资源成功。

## 外部限制的fail-closed边界

[external_admission](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-02/src/exploratory_entry.py:131)只读取和验证，不设置资源、不发信号、不创建监督进程。目标执行环境固定Linux CPython3.12.3、原解释器摘要、-I -S -B及准确内核argv；Windows直接运行会在模型进入前被拒绝。Linux固定/mnt/d映射当前未部署或动态核验。

模型进入前必须同时有外层已资格化root发布主体、当前boot的能力证据、**未来实际用户执行批准原文**、新PID/start/boot/cgroup/源码/输入/工作目录绑定的admission。root路径及文件须root所有、group/other不可写且无symlink。单有root-owned JSON仍不足以证明限制能力；代码对资格发布主体的信任须由后续独立审查建立，本轮未签发任何凭据。

代码还直接读取cgroup memory/pids/cpu、RLIMIT、NoNewPrivs/caps、只读挂载、tmpfs空间/inode与双流FD事实。墙钟停止、root launch一次性注册、实际kill/reap、原件导出与外层成本/配额由外部主体负责。缺少任一前提即拒绝；没有环境变量或测试参数关闭检查。提出的更严格profile见下一报告，当前未安装、未生效、未资格化。STOP_LATENCY_UNRESOLVED及全故障留存边界保持。

## 静态检查与原件核验

|检查|本轮结果|
|---|---|
|Python语法/AST|Python3.12 grammar解析；内存compile通过，执行0|
|真实依赖|16个冻结定义AST一致；符号表所需全局全部已绑定；函数内import0|
|输入白名单/哈希/类型|两固定模式/原JSON；hash和类型guard在dispatch前|
|单实例/无自动调用|一次main至一次dispatch；模块顶层仅stdlib/常量/定义及__main__保护|
|输出隔离|固定sink/排他新建＋外部tmpfs/只读namespace/FD检查；实际运行尚未验|
|正式入口保全|run_batch/guard冻结摘要一致，无stub/patch|
|原源码和92输入|6份直接源＋guard保全；92/92原JSON的size/SHA一致，241025字节|
|执行资格|当前NOT_OBTAINED；静态审查不构成平台或停止/峰值证明|

所有原件在创建前后逐项复核；范围限本次源码/92输入及已用审批/研究来源，未重扫全历史。静态依据、完整diff、后续外部绑定请求和最终状态均在evidence。当前A仅为静态准备结论，动态绑定/ABI、负向拒绝路径与OS限制实际生效尚未测试。

## 保持状态

F1/F4结果UNKNOWN，模型运行0；FORMAL_ONLY_RESOURCE_GATE/RESOURCE_GATE_PASS=NOT_OBTAINED；FO-P2=BLOCKED_NOT_EFFECTIVE；FO-P3=PREPARED_NOT_SUBMITTABLE；PASS_FORMAL_ONLY/PASS_BOUNDED为空；P2-7/9/12继续UNDECIDED，批准/生效false；COVERED_BY_G、CURRENT_CANDIDATE_NOVELTY_NO_GO、STRICT_SEPARATION_INSTANCES=0、IMPLEMENTATION_GATE=CLOSED。原D1/D2条件结论、212MiB/256、未知完整资源数值及B1/MR边界保持。此文件属于成熟调用适配，不授予原创机制实施资格。

下一步仅审议[两次探索执行申请](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-02/NEXT_TWO_SMOKE_AUTHORIZATION.md)并取得真实外部限制资格。本轮按要求停止。
