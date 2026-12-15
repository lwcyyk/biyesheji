# R56 W 引导管道读取的请求计费

V9 的 W 引导读取调用 `sys.stdin.buffer.read` 两次，却未增加 `PRE_IO.read_bytes`。用实际源码语句和合成 8192 字节缓冲流复现时，读取 14 字节帧触发一次 8192 字节底层缓冲请求，读取字节计数仍为 0；该反例不声称正式 Windows 管道的预取大小已测得。[反例](R56_W_BOOTSTRAP_READ_COUNTER_V1/counterexample_actual.json)

隔离 V10 候选将 W 引导读取接到现有直接 `ReadFile` 接口，每次派发前按本次剩余请求量计入读取字节及 I/O／Win32 调用；已确认的短读继续读取，断管返回部分内容供原有完整性门拒绝，未知异常向外传播。候选保留加载器默认关闭状态，尚未受保护发布。[构建清单](R56_W_BOOTSTRAP_READ_COUNTER_V2/build_actual.json)

真实匿名管道对照中，完整 14 字节帧的请求计数为 14；2 字节短前缀后断管的请求为 4＋2＝6；空管断开时请求为 4。另一次人工分两次写入的真实管道对照取得 `abcd`，两次请求分别为 4 和 2 字节，计费 6 字节。六项内存替身对照覆盖分片、EOF、调用异常、异常返回长度和额度不足；这些均不是正式 W 进程或正式引导授权。[真实管道](R56_W_BOOTSTRAP_READ_COUNTER_V2/actual.json) · [真实分片](R56_W_BOOTSTRAP_READ_COUNTER_V2/fragment_real_actual.json) · [故障对照](R56_W_BOOTSTRAP_READ_COUNTER_V2/fragment_actual.json)

源码检查确认现有 L 发送分支按单次写入、核对完整返回、关闭写端、恢复 W 的顺序编排；实际写端唯一性及运行行为仍需现场证明。[发送顺序](R56_W_BOOTSTRAP_READ_COUNTER_V2/sender_actual.json)

若只按函数允许的 4092 字节正文及逐字节返回计算，引导读取最多需要 4096 次调用和 8374288 请求字节；即使给 W 最有利的正数分配、扣除当前 65 项加载前计数及最小 88 项收尾预留，调用仍有 154 项条件差额。该正文长度和分片轨迹在实际单次完成写入后是否可达均未知。[宽条件账](R56_W_BOOTSTRAP_READ_COUNTER_V2/bounds_actual.json)

在实际映像字符串**精确等于**当前受保护解释器路径、nonce 与摘要均为 64 个 ASCII 十六进制字符、PID 与 FILETIME 分别在 32／64 位无符号范围内的条件下，实际发送表达式的正文上界为 318 字节；逐字节返回的条件上界为 322 次读取、50731 请求字节。四角色夹具曾观察到该精确路径拼写，V10 现有 `Path` 等值检查本身仍不足以保证未来进程的原始拼写；其他调用及联合资源尚未计入。[精确路径条件账](R56_W_BOOTSTRAP_READ_COUNTER_V2/packet_bound_actual.json)

V10 尚未完成真实 W 引导、独立发行者、初始化前来源和完整 R1–R8／2 MiB／32 MiB 验收。此前 W 工作负载和 88 项封存 UNKNOWN 均保留、未自动重跑；正式 Native 启动 0 次、剩余 1 次。该修正使用标准管道读取和请求预记，未提出新的研究机制；G2 继续 active。
