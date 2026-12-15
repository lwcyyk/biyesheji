# G2-R57：八类资源、证据容量和停止时限

八类完整候选值仍缺足够依据，proposed_limit与approved_limit全部null。本轮完成有限分量复核、一次局部计费纠错和19类失败生产者责任登记。完整正常/失败/ROOT尾部容量继续UNKNOWN。

## 八类资源

| 类别（沿用原名称/单位，完整字段见JSON） | 静态或条件分量 | 尚缺完整界 |
|---|---|---|
| R1 故障/时钟/状态转换 | 14模板、20变体、20原main调用、37受控raise、66合成回调、23格式化尝试、16返回descriptor | bootstrap、trace/clock、H/L/W控制事件、意外故障与ROOT |
| R2 metadata/read/write/flush/fsync/open/close | H成功读取19+K；已知567171字节；正常后段226包装调用；正常Native<=106+8m_H；W后段3901、L后段58包装调用 | 全部来源/control/cache/隐式I/O、物理I/O、失败/ROOT；m_H批准值仍null |
| R3 锁/对象/fixture/stream | H显式O1、直接L1、3pipe、正常owned Native峰值9；L另I1/W1/3pipe；Job句柄继承0 | Python/OS内建锁、对象复制、部分初始化及ROOT对象峰值 |
| R4 新目录 | H2、内层正常22，条件合计24 | ROOT及完整异常/隐式目录责任 |
| R5 整进程RSS/Working Set | 属性表<=65536、image buffer65536、drain chunk4096、pipe hint总69632、raw每流guard<=65536 | ROOT/H/L/W全生命周期内存、Python/JSON/traceback/copies/kernel buffers和执行约束 |
| R6 累计payload写入 | 内层文件cap合计1294336；联合守卫2097152 | 每个producer实际接受字节、pipe/bootstrap、H及ROOT尾部 |
| R7 完整产物 | 正常内层84文件，H7文件；LOCAL_RESULTS条件13196字节、summary51字节 | 全量必需字段宽度、P37逆映射、Witness/Receipt/失败/ROOT |
| R8 监督/停止/清理 | 外层90/115/120，内层20/25/30，无grace/自动重跑 | 阻塞/调度/终止迟滞、pendingIO、最后close、持久化和ROOT自身 |

226分解为：6个一次写文件30次 + Witness打开/4次append/关闭14次 +7文件metadata91次 +目录准备15次 +4份内层证据读取76次。它只覆盖显式稳定路径正常后段。

Native正常界分解为前段32次、monitor最多8m_H、两流最终drain最多66次、正常reap8次，总计106+8m_H。m_H为H794—815实际执行的monitor迭代次数；未来必须有明确批准的host_polls，且正常L在W退出清理后才退出。L先失效而W仍活跃等失败路径有额外GetExit成本，不能直接套用。

失败路径9句柄的reap分量更正为17次，create_launcher属性清理另1次。64个保留credits保持；这项守卫没有成为完整收尾可行性证明。来源、条件及逐调用算式见sources/CONDITIONAL_COST_DERIVATIONS.json。

## 正常证据需求

这里的正常指20个冻结oracle全部观察到各自预期，包括故意subject异常。静态复核结果：20 main、66 callbacks、37注入、23 formatter尝试、16返回descriptor（D1/D2各8）；76次subject artifact尝试、74次完整write返回、72次protocol确认、2份故意空文件、2份已完整可读但fsync确认缺失文件。正常内层8份suite产物加76份subject产物，共84份；H另7份，ROOT另计。

完整需求表达为：20份各subject的字面量加d1/d2编码公式 +完整control-flow/独立oracle/event/Witness + L/W suite/双流/process/cleanup/summary + H派生control/Witness/双流/Receipt +被原度量计入的pipe/bootstrap接受量 + ROOT bootstrap/退出/失败尾部。每个实际复制编码按producer重数计入。

d1/d2定义为完整返回descriptor规范编码不含LF的字节长度。现有记录有公式和复制次数，合法exception/OS/source/frame/context域与所有producer的全宽度尚未闭合。完整异常文本和R37字段保持原合同，未用截断、摘要或变更预期替代。

历史cap合计1,294,336字节。若再假设raw生产131,072和bootstrap4096，条件小计1,429,504，剩余667,648供H/ROOT及未知项。这个数只提供分配算式；完整需求、pipe接受量和原子共存峰值都仍缺证。旧B路线933,888字节child cap与本轮A路线分别管理，未重复相加。

## 失败生产者

R57_EVIDENCE_CAPACITY_CERTIFICATE.json逐项列出19类：ROOT缺证、来源冲突、资源缺批、O失败、L失败、W/I失败、成员未知、Driver加载失败、formatter失败、marker失败、PRE/POST登记失败、RESULTS/EARLY_FAILURE故障、pipe故障、H崩溃/挂起、L/W原生失败、退出未知、超时终止、Writer/Witness/Receipt/close失败、ROOT自身观察不完整。

每项明确原始状态/已完成变体前缀、真实请求与返回、已确认及未知持久前缀、终止/wait/close责任。预检拒绝发生在H writer之前时，完整诊断只能依赖外部ROOT捕获。H finally之后的raw/Receipt写失败还可能逃逸；ROOT须保留真正原异常和尾部事实。当前全部完整失败字节量均UNKNOWN。

必须分别计量原始字节、JSON序列化字节、pipe传输接受量、文件实际write返回、临时副本、protocol确认和未知持久部分。未知部分在同一accepted/charged allocation内保持未知，避免重复累计；每个真实额外写入副本仍独立收费。

H/L/W当前应用代码没有temp/atomic rename，额外此类磁盘副本为0。ROOT发布协议缺失，全域原子峰值仍UNKNOWN；RAM中的str/bytes/JSON/traceback/raw复制在R5另计。

| 完整指标 | 裁决 |
|---|---|
| NORMAL_EVIDENCE_REQUIRED_BYTES | UNKNOWN |
| FAILURE_EVIDENCE_REQUIRED_BYTES | UNKNOWN |
| ROOT_TAIL_EVIDENCE_BYTES | UNKNOWN |
| ATOMIC_PUBLICATION_PEAK_BYTES | UNKNOWN |
| GLOBAL_CAPACITY_MARGIN_BYTES | UNKNOWN |
| GLOBAL_2MIB_CAPACITY_PROVED | false |

当前也未构造出符合冻结异常输入域、能够证明全量2MiB溢出的完整反例。状态维持证明不足，有限cap与未知字段均按其实际范围登记。

## 停止安全、活性、时间

显式安全性质有条件成立：缺来源/额度拒绝；归属失败不发出恢复许可；checked work/read/cleanup分别检查期限；退出与清理未知保留；自动重跑0。实际W/L停止、O/I清空、H退出和ROOT完成持久化仍需平台、外部监督及故障模型。

90秒表示停止发出经检查的新工作并在获得调度时请求停止；115秒表示停止新的经检查收集；120秒表示最后checked cleanup/native/file操作准入。检查与API实际动作之间也可能跨截止。隐式格式化/加载和已在执行的阻塞调用另有责任。

官方TerminateProcess说明退出可能等待pending I/O；WaitForSingleObject在Windows8+的超时不含睡眠时间；QPC的elapsed时间可包含睡眠。CloseHandle减少引用，文件flush/fsync和最后Receipt还涉及存储。以上事实均不能提供严格完成时延。

**STRICT_120S_COMPLETION_PROVED=false**。详细安全/活性/时间分层见R57_STOP_AND_EXIT_PROOF.json；本轮stop/wait/close/Native实际调用全0。
