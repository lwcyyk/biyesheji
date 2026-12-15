# M3：原始流保真与采集阈值

## Material Passport

DCL-R6-FO-M1M5-Decision；M1M5/review-1；2026-11-17，Asia/Shanghai。ANALYZED：只读源级/数学/合同审查；当前会话自检，无外部独立审稿或动态资格证据。92原输入、9相关源码、64冻结材料已作一次摘要核验；旧输入内容与业务源码保持。模型/REF/变异/重放/WSL/平台查询0，新增运行机制代码0。旧11,731历史摘要核验继承前序已完成审计，本阶段锁定上一交付154文件，保护基线共11,885文件；本阶段执行写范围仅为新研究目录及导航前缀。

**全运行stdout/stderr产生量max仍null。** 正常显式进度输出有条件上界：102次print、3094bytes，单次最多69bytes；仅适用冻结run_batch:45/62/72，单次运行、ASCII/UTF8及Linux LF。更早失败只减少这组打印；新adapter/解释器启动、非预期异常、finally失败、manager/collector/outer文本另计。[NORMAL_STDOUT_BOUND.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-M1M5-Decision/evidence/NORMAL_STDOUT_BOUND.json)

|流类|已知产生边界|建议采集阈值|责任|
|---|---|---|---|
|worker stdout|上述progress3094；完整worker maxnull|8192bytes|parent collector|
|worker stderr|正常代码显式write为0；异常/运行时maxnull|65536bytes|parent collector|
|parent stdout/stderr|未来实现及自身故障maxnull|各65536bytes|独立外层/PID1支持的采集|
|manager stdout/stderr/transport|外部系统文本maxnull|各65536bytes|需限定实际service/journal源|
|outer stdout/stderr|实际host/provider尚未绑定|max各65536bytes|需独立可核验sink/最终观察|

8个逻辑raw carrier建议共466944bytes，单次read≤4096，采集事件≤2048、每条wire≤256共524288bytes元数据，双缓冲8×2×4096=65536bytes。原始文件framing开销0，事件身份、offset/length/time另存resource carrier。次数阈值也会因短read触发失败；它无法倒推出生产者write次数/单次写大小，这两项仍null。细表：[M3_STREAM_CONTRACT.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-M1M5-Decision/evidence/M3_STREAM_CONTRACT.json)。

采集者在落盘前预留配额，只约束其留存写入。producer的write、pipe内在途字节、parent失效后尚存raw都需独立界和所有者；缓冲区有限或停止请求都不足以证明全部产生字节必保存。原始字节先保存后解码，跨流仅承诺真实采集观察顺序，不推测物理发射总顺序。

配额/collector失败锁存后关闭grant和后续阶段、请求整组停止/reap、保留可核验raw前缀与不完整事实。丢失stderr、只存末尾、hash替代、截断后PASS均被条款排除。新系统若出现额外syslog/transport writer，必须归入M3/M4修订已批准目录，8流配额随即失效。

精确矛盾范围：无约束外部diagnostic schema允许一个222298113-byte raw流，超过总222298112；任意二进制串的lossless压缩也无法普遍保证变短。此为开放故障schema的反例；冻结模型运行确实产生该流的可达性仍待证，冻结族聚合反例保持null。

申请A需确认两项之一：保留完整成功证据范围，同时承认超额/丢失只给部分证据及UNKNOWN，并资格化实际发射/在途界；或要求所有外部故障下全流留存，并先限制外部输出语言/环境或审议存储/证据合同。当前两项均待批准，原lossless范围继续依前序合同。

FO-P1=USER_APPROVED_SCOPE_ONLY；FO-P2=BLOCKED_NOT_EFFECTIVE；FO-P3=PREPARED_NOT_SUBMITTABLE；FORMAL_ONLY_RESOURCE_GATE=NOT_OBTAINED；FORMAL_ONLY_STATUS=UNRUN_PERMISSION；PASS_FORMAL_ONLY=[]；RESOURCE_GATE_PASS=NOT_OBTAINED；F1/F4=UNRUN_RESOURCE_GATE；PASS_BOUNDED=[]；B1_BLOCKED_BY_CLOSE_RESERVE；B_reserve/B_B1-close=null；MR_CROSS_INSTANCE_ADMISSION=PROPOSED_NOT_EFFECTIVE；STRICT_SEPARATION_INSTANCES=0；IMPLEMENTATION_GATE=CLOSED。
