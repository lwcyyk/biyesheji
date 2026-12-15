# G2-R54：八类资源正式审批准备表

本表用于直接审阅每类责任。当前没有任何完整资源额度获批；结构分量与候选guard分开列示。已有R52内部候选的完整字典见R54_EIGHT_RESOURCE_ADMISSION_MATRIX.json，均保持原值和null批准字段。

当前唯一活跃的下一项申请为R53路径接口修复；本表不构成运行申请，也不请求研究者凭候选数字直接批准未知成本。

## R1 — fault injection/clock-transition arms total

- 单位：vector: injected raises, variants, clock reads/transitions and host control actions; distinct dimensions。
- 当前批准额度：`null`。
- 已证静态分量：37注入/20变体/66 callback；virtual transition0。
- 候选值/依据：内部37等结构数字PROPOSED；H时钟/控制联合UNPROVEN。
- 监督方式：冻结分发、身份计数及异常源事件。
- 超额处理：超限拒绝，不复用37覆盖其他单位。
- 附加条件：H实现、时钟类型和owner分配。
- 研究者审批：PENDING；完整额度状态UNPROVEN。

## R2 — metadata/read/write/flush/fsync/open/close call ceilings

- 单位：counts by owner and API operation; source bytes distinct from file write bytes/physical I/O。
- 当前批准额度：`null`。
- 已证静态分量：target source操作374；正常suite文件操作40；已知precheck每owner173调用。
- 候选值/依据：原10000显式/4096 Native只是内部候选；全树UNPROVEN。
- 监督方式：源码/文件独立观测、未来Win32进程IO计数。
- 超额处理：按owner拒绝并留unknown；物理IO无默认保证。
- 附加条件：小runtime闭包、cache/linecache/loader和H成本。
- 研究者审批：PENDING；完整额度状态UNPROVEN。

## R3 — lock objects and in-memory fixture/stream counts

- 单位：counts: created totals/live peaks, streams/handles/Job/processes, byte buffers。
- 当前批准额度：`null`。
- 已证静态分量：目标FileIO76；source Native句柄集合峰值9等有限分量。
- 候选值/依据：原内部16等guard保留；含stdio/H的联合峰值UNPROVEN。
- 监督方式：所有权及生命周期账本。
- 超额处理：未确认close隔离，禁止数字句柄重试。
- 附加条件：birth O/内I、继承表和H所有对象。
- 研究者审批：PENDING；完整额度状态UNPROVEN。

## R4 — maximum newly created directories

- 单位：new directory count; retained coexistence。
- 当前批准额度：`null`。
- 已证静态分量：内部22目录；无内部失败附加目录。
- 候选值/依据：内部22；另提H私有2目录，联合24为条件计数。
- 监督方式：exclusive mkdir ledger。
- 超额处理：存在即停，保留本轮已建前缀，不删历史。
- 附加条件：H命名空间与跨owner目录批准。
- 研究者审批：PENDING；完整额度状态UNPROVEN。

## R5 — whole interpreter RSS/working-set budget and enforcement

- 单位：bytes: per-process peak Working Set/RSS, private commit and Job commit distinct。
- 当前批准额度：`null`。
- 已证静态分量：可见Raw内容131072、pipe hint69632等分量，非RSS。
- 候选值/依据：内部128/256MiB仅配额提案；H/完整峰值UNPROVEN。
- 监督方式：未来H/L/W PeakWorkingSet与Job commit分别观测。
- 超额处理：commit守卫与RSS证明分别核准；采样不冒充硬RSS。
- 附加条件：ROOT保障、完整缓存/str/bytes/traceback/OS峰值。
- 研究者审批：PENDING；完整额度状态UNPROVEN。

## R6 — actual total cumulative payload write-byte ceiling

- 单位：bytes returned/accepted by payload write calls, cumulative across all owners。
- 当前批准额度：`null`。
- 已证静态分量：inner file cap1294336；有假定pipe/boot时1429504。
- 候选值/依据：完整Native累计上限UNPROVEN；2MiB保持。
- 监督方式：实际requested/returned/unknown账本及独立文件。
- 超额处理：超额停止；完整数据缺失不得PASS。
- 附加条件：内核Pipe已接受量、H控制/输出/收尾分配。
- 研究者审批：PENDING；完整额度状态UNPROVEN。

## R7 — complete normal/failure evidence demand within each artifact cap

- 单位：canonical serialized bytes per required artifact/record; completeness separate from guard。
- 当前批准额度：`null`。
- 已证静态分量：LOCAL_RESULTS正常schema13196；逐文件cap保持。
- 候选值/依据：完整normal/failure/Witness/Receipt需求UNPROVEN。
- 监督方式：完整canonical编码、字段逆关系和独立readback。
- 超额处理：拒绝过大产物但完整义务继续，禁截断/摘要。
- 附加条件：L/W/F、错误域、全部17失败路径和H/ROOT尾部。
- 研究者审批：PENDING；完整额度状态UNPROVEN。

## R8 — 120s external supervision/abort/cleanup contract

- 单位：seconds from authoritative epochs; attempts/polls and confirmed exits/cleanup。
- 当前批准额度：`null`。
- 已证静态分量：外90/115/120、内20/25/30接口可列。
- 候选值/依据：完整严格完成UNPROVEN；无grace。
- 监督方式：ROOT起点、身份、截止与实际exit/close。
- 超额处理：超时终止owned树；未知wait/exit保持UNKNOWN。
- 附加条件：覆盖H初始化的时钟映射、外监督及收尾证明。
- 研究者审批：PENDING；完整额度状态UNPROVEN。

## 测量与审批顺序

1. 先关闭当前已证的路径输入接口缺口，保证未来来源和control读取受范围约束。
2. 再独立实施并静态审查H/ROOT接口、birth Job/身份、所有权及资源计数，保留未知硬保证的拒绝门。
3. 如需测量，单独冻结bootstrap/来源/观察器工作量与a priori保护限额、写入/时长/身份/清理范围。没有先测量整套20变体的授权。
4. 完整上界或明确获批的测量证据齐备后，逐类审批实际数值及适用域；证明来源、正常/失败容量、Receipt和2MiB条件。
5. 最后才可独立审议单次局部动态执行；本轮APPROVED_RUNS=0、AUTO_RERUNS=0、argv=null。
