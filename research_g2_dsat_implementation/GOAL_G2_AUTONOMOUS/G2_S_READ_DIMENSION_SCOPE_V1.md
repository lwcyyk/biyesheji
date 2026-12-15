# S来源字节与元数据返回缓冲的口径修复

正式依据为原R59_EIGHT_RESOURCE_COST_AND_APPROVAL.json中R2单位“counts by owner and API operation; source bytes distinct from file write bytes/physical I/O”，及当前P.read_input只把文件内容len(raw)加入read_bytes的实现。原32MiB来源预算保持。原R2所有API调用、R3返回缓冲和全进程费用均继续收费。

现有S把CALL的read参数全部加入read_requests，并用该和执行来源预算守卫。read参数还包括GetProcessId的4字节、FILE_ID_INFO、Token、GetKernelObjectSecurity及路径缓冲，故它同时混合了输入文件字节和元数据返回容量。这一端口计价与P来源字节口径不同。

从V6派生V7，只修复以下原合同落地：

1. 保留read_requests/work_read/tail_read和每条原trace的read_request字段。
2. 新增三个uint64来源请求计数。S的O_READ全在已绑定普通文件的hash/read路径，按ReadFile请求字节收费，包含EOF探测及失败前已发出的请求；源字节守卫使用这三个量。请求量保守覆盖P原来的返回量计价。
3. 元数据返回容量单列为原总量减来源量。所有API调用、状态捕获和时钟调用保持；原缓冲仍完整列入R3。新manifest须显式绑定READFILE_INPUT_REQUESTED_BYTES_V1与R2_API_CALLS_AND_R3_BUFFERS，旧无单位声明输入停止。
4. 原report字段和后缀总费用保留，追加维度说明及后缀来源/元数据分量。新增字段真实增加的R3和R6/R7字节另计。

这是标准计数单位对齐，新增研究候选机制0，性能分离和创新声明0。只新增后继C源码和构建配方；V5/V6及保护副本原样保留。静态构建和原start_call的内存输入对照覆盖边界，真实V7入口、P/H/L/W、Job、正式Native和凭据读取为0。完整G4、B–H、R1–R8资格继续待证。
