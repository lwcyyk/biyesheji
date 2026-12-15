# CC02 四路批量读取的联合上界与终结顺序

**在四路各 4,096 字节、每路独立确认终结的配置中，若每次非末段读取至少取得 4 字节，且每路只处理一次不足 4 字节的末段，则取数据所需的 Peek、ReadFile 与终结 Peek 共至多 8,196 次。** 在同一 10,000 次额度中，剩余 1,804 次需同时覆盖空轮询、小批等待、进程观测和其他收费动作。只调大缓冲或只提高读取门槛，都推不出这一上界。 [原四路计费](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_STREAM_R2_CALL_BOUND.md)

## 短读对字节数的影响

对于冻结的 V3 内层，正文请求发生在正 Peek 后，EOF 则由单独 Peek 核定。设最终成功收齐某一路的正文为 `b` 字节，数据读取实际请求与返回的差额之和为 `D = Σ(request−returned)`。成功轨迹的正文请求量恰好为 `b+D`。因此，在原 **4,097 字节**请求额度下，满长 4,096 字节的流至多容许 **1 字节**累计差额。一次请求 3、成功返回 1 就产生 2 字节差额。若这种短读在获准故障域内，则即使没有丢原文，完成该满长流也至少请求 4,098 字节。需要另证实际管道和读端语义能排除该轨迹，或按相同合同重新计费。 [原先扣额及短读条件](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RETAINED_PROFILE_SCOPED_WRITER_V3_EXECUTION_SOURCE.py.txt:552)

一个常见的不同改法是每次直接请求「剩余正文上限加一」，接受短读并继续。在允许每次成功仅返回 1 字节的管道轨迹上，若最后还需发一次 1 字节请求确认 EOF，单路的请求序列为 4097、4096、…、1，合计 **8,394,753 字节**。四路共 **33,579,012 字节**，单此分项即超过 32 MiB **24,580 字节**；仍需 **16,388 次**显式读取。这是对该直接读取规则及允许逐字到达的产品域的反例。四路满长和这一到达顺序尚未被认定为两案正式生产者已经可达，原先 Peek 报量的 V3 不走该规则。 [匿名管道完成读的条件](https://learn.microsoft.com/en-us/windows/win32/api/namedpipeapi/nf-namedpipeapi-createpipe) · [旧全案字节和调用额度](D:/毕业设计/research_g2_dsat_implementation/2026-11-17_r59/R59_EIGHT_RESOURCE_COST_AND_APPROVAL.json)

## 现有 Peek 方式能够成立的条件

令 `g≥1` 为实际达到的读取门槛，`q` 为四路总数据读取次数。每笔数据读取对应先前一次有足量待取数据的 Peek。假设每路除可能的最后一读外，实际成功返回量至少为 `g`，最后不足 `g` 时根据独立的真实写端终结和可用量一次取完。对一条长度为 `b_i` 的流，若有不足门槛的尾读，前 `q_i−1` 笔各贡献至少 `g`，尾笔至少贡献 1，故 `q_i ≤ ceil(b_i/g)`。所有读取达到门槛时同界成立。于是 `q ≤ Σ ceil(b_i/g)`。另记 `z` 为没有发起数据读取且没有确认 EOF 的 Peek，含待取数据不足门槛的正 Peek，`c` 为已为其余实际调用保留的次数。成功路径的总需求上界为 `2 Σ ceil(b_i/g) + 4 + z + c`。 [Peek 可用量语义](https://learn.microsoft.com/en-us/windows/win32/api/namedpipeapi/nf-namedpipeapi-peeknamedpipe) · [字节读取完成条件](https://learn.microsoft.com/en-us/windows/win32/ipc/named-pipe-type-read-and-wait-modes)

| 门槛 g | 四路满长时数据读取上界 | 含正 Peek 和四路终结的上界 | 其余各项可用次数 |
|---:|---:|---:|---:|
| 2 | 8,192 | 16,388 | 超 6,388 |
| 3 | 5,464 | 10,932 | 超 932 |
| 4 | 4,096 | 8,196 | 1,804 |
| 8 | 2,048 | 4,100 | 5,900 |
| 16 | 1,024 | 2,052 | 7,948 |
| 32 | 512 | 1,028 | 8,972 |

要同时满足正文请求费用，每路仍须证明 `b_i+D_i ≤ 4097`。例如在固定独占匿名字节管道、快照报量在本次读取前不会被其他读者消耗、实际成功返回所请求全部待取字节的条件下，可按实际待取量定宽，得到 `D_i=0`。Windows 的字节读模式文档给出了成功读的边界。对实际匿名管道和执行器仍要分别核实读模式、独占、待取字节和错误语义。V3 建管请求中的 8,192 是缓冲建议，不能当成确定最低实际容量。请求、短读、错误、阻塞和超时发生时，已发调用和请求字节不能回退，完整原件及终结仍按原要求验收。 [V3 建管参数](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RETAINED_PROFILE_SCOPED_WRITER_V3_EXECUTION_SOURCE.py.txt:393) · [CreatePipe 缓冲参数](https://learn.microsoft.com/en-us/windows/win32/api/namedpipeapi/nf-namedpipeapi-createpipe)

## 可达的收尾顺序冲突

只在冻结 `drain` 上加门槛，且规定「确认生产者退出才可取不足门槛的尾部」，会与冻结 `collect` 冲突。取 `g>1`，让 stdout 最后留 1 字节，stderr 为空且已到 EOF，真实生产者及所有写端已结束。在管道保留这一待取字节的正常模型中，stdout 的 Peek 只给待取 1 字节，按门槛跳过读取，因而还不能确认 stdout 的 EOF。冻结 `collect` 在两路都到 EOF 后才调用零等待来确认进程退出。三项前置形成循环，直到截止或轮询耗尽都不能通过。这个顺序反例只针对原收集循环叠加上述门槛，未运行历史脚本或正式两案。原 V3 无此新增门槛。 [冻结退出观察位置](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RETAINED_PROFILE_SCOPED_WRITER_V3_EXECUTION_SOURCE.py.txt:581) · [匿名管道读写端生命周期](https://learn.microsoft.com/en-us/windows/win32/ipc/anonymous-pipe-operations)

因此，这条路线要用**独立于两路 EOF 的真实进程终点观测**区分正常小批和终结尾部，同时确认所有真实写端均已关闭。确认一次进程退出无法替代同一流上的所有写端结清。活着时需要证明等待至少 `g` 个可用字节仍能让生产者和独立控制协议前进，收尾要对空轮询、少量待取、读失败、取消、线程和资源保全另建有界证书。若数据阶段发生短读，则按实际差额和返回数计，不得删去真实尾部来满足费用。成熟的追加文件及同物末态回读是另一条可比较证据链，其既有普通实测仍需真实生产者写入上限、所有写者终结和成本审定。 [现有文件留存路线](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_W_STDERR_OBJECT_FINALIZATION_AND_CAPACITY.md)

本轮取得的是成功轨迹的条件联合界和原收尾顺序的反例。下一项直接检查已有两阶段监督方案能否独立观测终点并以真实来源界定 `z+c`，再代入上表确定同案可行的批量门槛。Windows 实际读取性质、正式故障全域、R1–R8 批准和两案正式运行仍待验收。 [两阶段既有接线方案](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_EARLY_SUPERVISOR_AND_TWO_FILE_APPLICATION.md)
