# NEXT_TWO_SMOKE_AUTHORIZATION

2026-11-18。申请状态：**REVIEWABLE_NOT_AUTHORIZED**。拟议下一轮独立scope：`FAST_EXEC_03_TWO_EXPLORATORY_SMOKES`。本轮仅获单文件静态维护许可，模型调用0。新入口SHA-256为`e22b933c878c4fae9a57dd8f0f96fdcfbd2c552ac583fece302cc5ab8b7c1675`；后续必须逐字节绑定该版本，任何代码更改均须重新审查。

## 两条准确worker命令

下列为Linux原argv，只在外层完成资格化、exec前绑定与隔离设置后执行。本轮执行次数0。资源设置及其资格证据由外层单独提供；缺root凭据或内核事实时入口拒绝。

F1 SMOKE_UNKNOWN，一次顶层实例：

```bash
/usr/bin/python3.12 -I -S -B /mnt/d/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-02/src/exploratory_entry.py --mode f1-smoke --run-id fast02-f1-smoke-01
```

F4 COST1，一次顶层实例：

```bash
/usr/bin/python3.12 -I -S -B /mnt/d/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-02/src/exploratory_entry.py --mode f4-cost1 --run-id fast02-f4-cost1-01
```

原输入分别为`D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/inputs/F1/SMOKE_UNKNOWN.json`与`D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/inputs/F4/COST1.json`；Linux侧固定映射/mnt/d/毕业设计。F1 SHA `6a3e2477c1ef971c3a5be12f97c0a222dd2f9abf1527d19a6bade27bb4809181`；F4 SHA `4937e61aefcd8522991fee5c2487d8011850795158b56b5078d392810b33488c`。完整路径、argv及其hash见[机器可读申请](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-02/evidence/FUTURE_EXTERNAL_BINDING_REQUEST.json)。

F1严格沿原SMOKE参数和12000软访问slice，原monitor随run执行，自动replay0。F4仅COST1，沿check_case的h=0/1/2和m=0…20，包含原DP、压缩DP、三次h对应直接REF.solve，以及可行策略的原REF.interpret核对。这些reference/interpret调用属于申请中的必要既有复核；mutant、其他输入及额外oracle0。F1并非网络级PBFT模型；F4的共同策略/累计费用结论限该冻结游戏。

## 请求批准的有限范围

仅申请最多两次顶层探索模型实例、每模式一次、顺序执行、无自动重试。第一项若出现非预期反例、limit/domain缺口、资源/原件/退出异常，则停止，第二项保持未运行。代码本身不会启动第二项，由外层检查首例终态后再决定是否放行。

用户未来实际表决须明确接受：`EXPLORATORY_NOT_FORMAL_ONLY_QUALIFIED`；本表两条argv/入口SHA/输入SHA；上述F4既有REF/interpret范围；诊断visit回调不视作可信访问计量；下列独立外部限制及退出/原件职责。未来批准原文应按真实消息保留，当前静态授权和此申请文本均不充当执行批准。

## 必须先得到的外部限制

优先使用已安装的成熟systemd/cgroup-v2、RLIMIT和私有有界tmpfs。入口只验证它们；本轮没有部署或创建新supervisor、collector、meter、journal。固定新profile较旧适用上限更严格，拟议值尚待下轮有限批准与实际资格绑定。

|范围|每例要求|
|---|---|
|墙钟|外层start/deadline≤60s；受信管理器RuntimeMax≤60s、SIGKILL/control-group、TimeoutStop0；实际超额与退出/幸存证据独立核验|
|内存|cgroup memory.max≤512MiB、swap.max0、oom.group1；RLIMIT_AS≤512MiB|
|CPU|累计CPU硬限≤60s；cgroup quota≤1核、burst0|
|进程|pids.max1，仅该worker一个进程/线程；RLIMIT_NPROC≤1、独立非root身份、NoNewPrivs、无有效/允许cap|
|FD/core|RLIMIT_NOFILE≤32；CORE0|
|原始流|stdout/stderr各≤8MiB且分别真实常规文件；RLIMIT_FSIZE≤8MiB，原始字节/顺序和错误前缀保留|
|工作空间|新私有tmpfs≤32MiB、inode≤64、0700；只有该挂载可写，其他挂载只读；单结果文件同受8MiB限制|
|来源/身份|原解释器/入口/源码/输入SHA；准确内核argv、当前boot、PID/start、cgroup device/inode与新工作目录绑定|
|输出/退出|资源超额立即由外层停止整组；外层实际wait/reap并审查幸存者、限制事件与原件；worker结果保持待外层审阅|

代码对资源的读取用于拒绝不合格环境；受信监督者的能力须有独立证据。32MiB/64是worker工作区强制界；外层资格文件、原件导出及导出临时对象还须受外层已验证配额约束，全部证据和导出容量仍待实际资格化。原212MiB/256政策及未知完整N/B/F保持。若较严格旧适用限制存在，按较严格者执行。

退出必须由外层root/PID1的真实wait/exit/cgroup-empty及错误事件证据支持。RuntimeMax/SIGKILL配置和实测停止结果不能升级为任意故障下60秒reap定理；STOP_LATENCY_UNRESOLVED保持。tmpfs掉电/主机故障下的持久留存也未由本适配器证明；失败时报告实际保存前缀/缺口与UNKNOWN。

## 外层凭据及缺项

所需root记录的准确路径与绑定字段已写入[FUTURE_EXTERNAL_BINDING_REQUEST.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-02/evidence/FUTURE_EXTERNAL_BINDING_REQUEST.json)。包括provider及能力原件、未来用户执行原文与有限授权、新实例admission。全部由将来经资格化的外层发布主体生成，当前issued_records=0。root拥有文件只证明访问控制；主体资格与真实限制/kill/reap/导出能力仍须独立证据。

外层还须保有一次性launch registry，能在exec前通过成熟工具暂停/绑定准确进程身份，再释放到上列worker argv；工作区.started只是局部防覆盖，无法替代外层跨退出/卸载的一次性约束。精确启动包装、root发布主体、当前Linux/WSL路径及ABI、实际资源readback/负向证据均未在本轮运行或资格化；本申请只锁定所需事实，不伪造现成供应者。

当前缺项为：新的真实有限执行批准，以及针对这一个入口版本的外部限制/退出/输出资格。若成熟工具无法满足其中任一项，保持EXPLORATORY_PREFLIGHT_BLOCKED；需要新监督代码时先提交准确范围变更，随后停止。

## 未来结果分类及保全

worker可保存原模型返回与局部计时，诊断回调计数自报、可信访问数和未证真实峰值保持UNKNOWN。只有外层退出、资源与原始证据都核验后，才可确认EXPLORATORY_EXECUTED/EXPLORATORY_RESULT_MATCH；真实模型违反或DP/参考分歧分别按其来源报告，资源/证据/退出缺口归INCONCLUSIVE/UNKNOWN。任何例子均不授予PASS_FORMAL_ONLY、PASS_BOUNDED或RESOURCE_GATE_PASS。

源码、92输入、历史账、三原则表决、D1/D2、FO-P2/FO-P3、B1/MR和当前NO_GO保持。此次申请不覆盖全92输入、原生系统部署或新候选机制。当前模型结果仍UNKNOWN；本轮交付后停止，等待用户后续实际执行决定。
