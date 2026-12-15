# CC02 外围双路前缀的同缓冲冻结

## 可证伪的分离声明

取同一活体进程的原 stdout、stderr，各有已确认 4,096 字节及一笔等待填入末尾哨兵的真实读取。旧 V4 的 Snapshot 对两路分别执行 ToArray，至少增加 8,192 字节。这一个输入在当前候选 2,273 字节已知余量内不能同时容纳两份复制。标准的范围冻结可以保留原拥有的两块数组，只把当时已接收的范围交给封存方。候选采用该办法，预测两份快照零新增正文数组，原始两个活体读和晚返仍能结束，任何晚返不得扩大或更改冻结前缀。拥有同样不可复用阅读缓冲的常规实现可达到同样结果。

度量为实际派发的每笔读取、已收完整正文、同一数组及偏移、截止当时的真实 EOF、晚返后确证字节、重复领用、原源终态与封存字节。读取只允许追加到本 Lane 未确认的尾区。冻结后既不能发新的读取，也不能把已经派发的晚返追加到已知前缀。使用只读内存视图传输，继续保持原双路限制和完整记录格式。这一修订先回收快照的额外内存，原外围封存缓冲和缺失终态责任须独立计价。夹具使用本地公开原进程和真实管道。


## 实测与候选绑定

旧 V18 确定性重编与冻结文件原字节一致。新外层 V19 的六项实际编译来源 Pin 和 Supervisor MVID 与 V18 一致。修改范围为原 Lane dispatch 与 freeze 的同步顺序、只读前缀视图、原格式复制入口的 Span 适配。候选保留原 Runner 和正式角色。[新联编件](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_OUTER_FORMAL_ENTRY_CANDIDATE_V19.dll>)

真实同一原进程的双路延迟、已结算和溢出三组对照均通过。每组旧、新各实际发四笔读，原记录 Trailer 字节摘要相同。满载双路冻结时新增前缀正文数组从 **8,192 降至 0**。两笔在途的末字节随后到达各自实际哨兵位置，未扩大或更改冻结前缀。真实 EOF 对照保持通过，溢出和最终不明保持原状态。诊断进程 PID 30244 的原终态和独立双路 EOF 均核。[真实双路回证](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_OUTER_RAW_PREFIX_FREEZE_ACTUAL_V1.json>) · [复现夹具](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_OUTER_RAW_PREFIX_FREEZE_FIXTURE_V1.cs.txt>)

## 条件收尾差额

从当前 V19 的实际编译常量与原 SealCore 路径核对。在终止未证且两个已知前缀均达到 4,096 字节的保守同窗里，原封存仍可能分配：1,024 字节原 arm 和紧凑槽读、8,472 字节扩展区空白校验、8,472 字节扩展记录。其余源仍处候选活动窗时，旧同口径最多已列 286,031 字节。去掉前缀复制后为 **277,839**，仍比 256 KiB 高 **15,695**。这是受支持的尾前缀及在途范围的条件保守组合，不是正式四阶段实测峰值。完整真实路径还需核原进程身份、其余具名缓冲及各阶段互斥。[原封存的实际源码](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_OUTER_TERMINAL_WITNESS_V14.cs.txt>) · [新增联合条件账](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_OUTER_RAW_PREFIX_FREEZE_JOINT_DELTA_V1.json>)

下一处最小问题位于终止不明时的封存原位写与读回。应保留原工作缓冲的已确认范围、原记录格式、同一独占物和旧占用拒绝。若采用小块读写，要逐项核新增尾部调用，保留原 128 次限额及独立持有证据。本轮正式四阶段启动 0 次、唯一额度余 1；正式 R2/R3/R5/R8 与实际无 Job 宿主仍待。
