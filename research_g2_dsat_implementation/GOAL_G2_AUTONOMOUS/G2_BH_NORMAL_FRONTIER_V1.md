# 当前P的正常类型化费用投影

本轮复用实际发布ZIP P源码2907d7c5ca5c617e27232cf50040effd4044026f9ab6974efddf71e3cc884479的canonical、Bus.send和unwrap，在固定CPython3.12.14中进行纯内存序列化。原Native、Job和main执行为0。

C ABI对BOOL返回保存uint32、DWORD保存uint32、HANDLE保存uint64，void保存None；read_handle仅在ReadFile记录出现。按全部固定API的类型角点，正常无恢复记录最大244字节，来自InitializeProcThreadAttributeList。旧270字节角点混合了不同API才能出现的字段宽度；该旧角点继续保留为更宽的保守计价，不将差额重复扣除。

本次投影假设P native240、H192、L191、W128、每角色96收尾预留，Policy/Approval原文字节和≤12000、上下文≤4096。H的后续读取／relay／resume组至少17次，L在CHILD报告后至最终relay至少10次；正常全轨迹采用78/85/31/95四个前缀角点。调度可达性与全部失败分支继续分列，额度均为候选数值，原八类默认null保持。

| P产物 | 类型化序列化状态字节 |
|---|---:|
| SOURCE_AND_PLATFORM_LOCK.json | 28096 |
| NATIVE_CALL_WITNESS.jsonl | 560671 |
| PROCESS_AND_JOB_IDENTITIES.json | 78541 |
| OWNERSHIP_LEDGER.json | 347889 |
| EXIT_AND_CLEANUP.json | 2421 |
| PROBE_RECEIPT.json | 1586 |
| stdout.raw | 124046 |
| stderr.raw（该正常形状） | 0 |
| P合计 | 1143250 |

十四条协议写入合计177200；正常R6投影在加入S及隐式费用之前为1320450，距2097152余776702。该余量需覆盖同次外层原文、控制发布、自回报、最后关闭、外围观察及隐式费用。各文件局部cap、controller的四条整帧预留和R6跨角色份额须同时通过，当前投影保持full_normal_envelope_proved=false、failure_envelope_proved=false。

投影对Native日志数量、读取分片记录头、handle数值、时间及counter字段采用宽角点。正常清理结构、空错误字段、子进程最终状态及已列字段形成具名形状；实际完整正常上界、未列字段、失败诊断、未完成I/O、原生返回slot恢复、reader应急、终端原文与S费用仍待按真实可达路径核全。完整源码及JSON结果均冻结，保持原证据Codec和原字节义务。

本轮为progress，目标active、G2未完成，正式Native、R56 14/20和原28/54均为0。下一项为在此正常形状上核首失败及晚Receipt终端的准确原文、S尾部和分配门，形成同次容量证书；CC01已证结论继续复用。
