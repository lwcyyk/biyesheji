# G2-R48：当前Child L0与完整Receipt容量

本轮使用R43当前28项、54个内部变体和55个fixture构造域，按R41实际被选方法推导。原68项作为fixture规范输入，原回归entry/main没有执行；它的13文件、2,000,167B预留无法叠加成当前Child的原生输出。

## 当前Child的八个文件

| 文件 | 冻结cap | 正常Schema界/式子 | 结论范围 |
|---|---:|---:|---|
| STATE_WITNESS.json | 131072 | ≤27798 | 至多54个完成变体快照，失败前完成前缀也适用 |
| TEST_MANIFEST.json | 32768 | 546 | 固定28 ID、manifest与SUT SHA的文法尺寸 |
| RESULTS.json | 524288 | 1400 | 全28项PASS的条件Schema，实际测试NOT_RUN |
| stdout.log | 65536 | 正常45，计数状态通用47 | 仅JSON计数文件 |
| stderr.log | 65536 | ≤26 | failure_present布尔摘要文件 |
| SOURCE_LOCK.json | 16384 | 1430+P | P为实际packet路径JSON宽度，需P≤14954 |
| RESOURCE_LEDGER.json | 32768 | ≤7442 | 与R47配对、counter域及固定operation键范围的条件界 |
| EARLY_FAILURE.json | 65536 | UNKNOWN | 完整异常与traceback尚未定界 |

七个正常原生文件合计有条件上界 `38687+P`。此结果来自独立JSON文法算式，未生成测试结果文件，也没有运行Driver或其快照/formatter函数。计算依据为sources/CHILD_SCHEMA_WIDTHS.json。

STATE_WITNESS每项只有固定test_id/tag、两个SHA、数值/布尔快照和MODEL范围说明。event_index由AMD64的list长度域控制，seq/预算/终止等由原guard及固定fixture控制，采用19位整数保守宽度；原Raw contents在append之前被pop并仅保留SHA。

Ledger计数键按owner/realm/phase/op静态列出121个保守组合。与R47配对时，child limits经positive_int限制为≤2^63−1，正常通过的model/native各计数不超过相应总额度，故可使用19位宽度。没有把这个界套给任意独立Driver packet。ledger还保留全进程未知、OS峰值及自身写入之前的覆盖说明。

八个实际文件cap之和933888B；physical_journal.jsonl虽有65536B保留名，当前没有原生分配，9名cap和为999424B。完整证据的需求上界与这些防越额守卫分别管理。

## 完整L0仍缺什么

R48_CHILD_REQUIRED_L0_CERTIFICATE.json逐项映射R37的37组义务；待批准的九组有损条款全部保持原状态。D24没有在当前28测试中运行，未虚构其实际输出量。原A01状态与68行表属于synthetic测试输入，无法登记为真实68项通过证据。

当前原生witness没有写出全部audit.events逐调用记录、每条arm/fired详情或完整MODEL Journal事件；部分观察仅保留数量、head/总SHA及末态。原始Journal/ACK/错误知识义务与这些引用能否无损对应尚未证明，不能默认摘要等于原内容。

T20单次observe_result的zero-write断言保留，但每测试/每phase的完整持久桥接未实现。ledger写入自身及后续I/O也位于它的快照之后。native child退出由Supervisor观察，父自身退出尾部继续依赖外部责任。

## 失败文本的具体Producer

Driver record_bounded_failure调用TracebackException.from_exception(...).format(chain=True)，保留完整文本，没有本地字节界。一次case错误可同时出现在RESULTS和EARLY_FAILURE；若后续产物发射再次失败，外层failure可能换成第二份descriptor，而原case failure仍保留。需要分别支付这些内容，不能按内存对象别名免除第二次JSON存储。

正常文件中的五个固定尺寸和其他条件界无法约束这类full_traceback、异常链、源行/文件名与类型字段。原R37的完整内容义务继续有效。因此Child全部必需L0正常最大和最坏失败最大均为UNKNOWN。

## 最终Receipt

无primary/cleanup/memory错误且查询完整的子域有 `23495+P` 单行上界；所有正常/失败receipt的全域最大仍UNKNOWN。缺口具体位于error_record的type/message及重复的memory_error/cleanup对象。最终receipt之前cleanup错误对象至多12个，有限数量仍需要各自内容长度界。

正常、拒绝、超时、资源未知、来源冲突和清理不完整分别列证书。来源拒绝可能发生在自有输出创建之前，当前代码没有对应的持久拒绝receipt；不能把缺失Producer的必需需求填写0。

F实际为null，无法由错误自由子域直接选定F。Receipt只覆盖生成之前确认的事实，自身write/fsync/close和父退出保持在边界之外。没有新增临时文件或原子rename；内存中的序列化副本另属RAM口径。
