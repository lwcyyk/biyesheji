# CC02 四路诊断流的字节额度与显式 I/O 次数

**四路流各 4,096 字节的完整采集合同，不能在同一 10,000 次显式 I/O 账中直接复用 V3 外层的逐字节读法。** 完整取证需要 **16,388 次显式读取请求**，单这部分就超 **6,388 次**。结论限定于四流共享这份次数额度、四个独立正文上限均纳入验收域、每次 `ReadAsync` 请求计为一次显式 I/O 的组合。Windows 内核调用和缓存实际次数仍按所选合同独立计量。 [旧逐案四路字节额度](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_PER_ATTEMPT_RESOURCE_LEDGER.md) · [R59 的 10,000 次及单位](D:/毕业设计/research_g2_dsat_implementation/2026-11-17_r59/R59_EIGHT_RESOURCE_COST_AND_APPROVAL.json:40)

## 外层逐字节方法的精确计费

冻结 V3 审签包装的归档文本在每个流上分配 1 字节缓冲，调用 `ReadAsync(cell,0,1)` 前加一，正返回只接受 1 字节，首次零返回才登记 EOF。两路数据并行读仍会分别发起请求。归档中的确切审签包装文本按 UTF-8 为 9,588 字节，SHA-256 `ce6e4e50d126777d99b1f45c14549fca07f08e0faea057a5f41e5de9a5818524`。V3 的历史外层启动一次执行器，对执行器的两路实际分别请求 331 和 1，均有 EOF。以下推广用于审查未来接线，原 V3 成功记录和单次额度不变。 [归档包装](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/GOAL_STATE.json:888) · [V3 实际外层回执](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RETAINED_PROFILE_SCOPED_WRITER_V3_HOST_EXECUTION.json)

对任何完整采集的成功轨迹，设第 \(i\) 路长度为 \(b_i\)，\(k\) 路均需真实 EOF，则该部分恰为 \(\sum_i b_i+k\) 次。每次正返回提供且只提供一个字节，每路还有一个单独的零返回。若已从同一总额固定扣出其他显式 I/O 的预留 \(c\) 次，采用这条读取路线的必要长度域为 \(\sum_i b_i\le10000-c-k\)。若需覆盖四路同一独立上界 `B`，则 `B ≤ floor((9996−c)/4)`。例如在尚未扣任何其他支出时，统一上界最多 **2,499 字节**。这只是必要条件，不能据此缩小已要求的证据域。 [外层原回执及读取配置](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RETAINED_PROFILE_SCOPED_WRITER_V3_HOST_EXECUTION.json)

| 完整轨迹的流长度 | 逐字节读取请求数 | 相对 10,000 次的名义余量 |
|---|---:|---:|
| 四路各 4,096 | 16,388 | 超 6,388 |
| 两路各 4,096，各自 EOF | 8,194 | 1,806 |
| 两阶段共四路，旧具名近似正文 2,713 字节 | 2,717 | 7,283 |

旧 2,713 字节样例由合成写端和预计早拒绝正文给出，尚无正式失败域上界。第一行是四个独立上限同时纳入规格时的条件反例。它不声称正式两个程序已经产生同一次四路满载轨迹。若能证成四路生产者的联合上限更小，按联合上限、字节保真和各自 EOF 复算。外层独立读回、元数据、开始与收尾仍要支付真实费用。 [旧样例和完整四流口径](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_PER_ATTEMPT_RESOURCE_LEDGER.md)

## 内层 `PeekNamedPipe` 与批量 `ReadFile` 的独立界

V3 内层每次先做一次 `PeekNamedPipe`。待取量为正时，计算本次请求并先增加该路已请求字节，再做 `ReadFile`；无可用字节的 Peek 也已经发生。旧 **4,097 字节**界仍是每路累计正文请求量界。Peek 的结果只是当时可用量。正式源仍须核实独占读端、已请求与实返、短读、错误和终结，才能从每路字节量推导调用次数及完整性。 [冻结读取](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RETAINED_PROFILE_SCOPED_WRITER_V3_EXECUTION_SOURCE.py.txt:552) · [PeekNamedPipe](https://learn.microsoft.com/en-us/windows/win32/api/namedpipeapi/nf-namedpipeapi-peeknamedpipe) · [ReadFile](https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-readfile)

- 成功路径若有 \(q\) 次实际 `ReadFile`、\(z\) 次空管 Peek、\(k\) 次取得终结的 Peek，则流读取接口的计次为 \(2q+z+k\)。每次数据读取前各有一次正 Peek。外部等待、关闭和其他动作另计。失败路径改按每次已经发出的 Peek、ReadFile 和等待独立收费，包括 Peek 后因为额度失败而没有发出读取的实际前缀。
- 一个 V3 实例的 `collect` 至多 3,001 轮，`finish` 的收流至多 1,001 轮。每轮至多两次 Peek、两次数据 ReadFile。`collect` 仅在两路已经 EOF 时进行本轮零等待，发生该等待的轮没有数据 ReadFile。因此这两段循环内列明的 Peek、ReadFile、零等待合计结构上界为 **16,008 次**，不含循环外等待、关闭、建管等。实际时限、并发和输入可把该值收紧，这个结构上界未宣称可达。 [正常循环](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RETAINED_PROFILE_SCOPED_WRITER_V3_EXECUTION_SOURCE.py.txt:573) · [收尾循环](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RETAINED_PROFILE_SCOPED_WRITER_V3_EXECUTION_SOURCE.py.txt:674)

正式两案的 R2 证书现在需要分别列出请求字节、流读取及空轮询次数、EOF、已发失败成本和独立收尾。若保留四路 4,096 字节独立域，逐字节包装在本文的共同计费下直接淘汰。若采用已经使用的 Peek 批量方法，则先给出实际生产者及收尾路径的 \(q,z,k\) 联合上界，并与其他显式 I/O 一起对照获批数值。此检查只复核旧源码、接口原文和整数计费，没有执行两案、历史包装、Job 或回归。角色确认、正式授权及八类额度继续独立。 [R62 总次数检查](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:277) · [现有正式角色审签](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FORMAL_ROLE_BINDING_REQUEST_V1.md)
