# CC02 独立退出观察与四路管道的收尾计费

已核对两阶段监督草案。草案允许 S 持续保留创建时返回的同一进程句柄，分别验收进程退出和标准流 EOF。若实际监督按独立的进程观察推进，收尾即有一条可复核的计费路线。在两个 30 秒观察窗、全案至多一个 10 秒失败收尾窗、50 毫秒绝对时槽的样例中，四路取证与进程轮询共预留 **7,012 次**，其余动作余 **2,988 次**。复用 V3 准备包的具名盘点并按相同 R2 口径计入显式路径元数据时，单盘点至少 **3,094 次**，这份预留相差 **106 次**。 [两阶段候选观察柄](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_EARLY_SUPERVISOR_AND_TWO_FILE_APPLICATION.md:30) · [R59 资源口径](D:/毕业设计/research_g2_dsat_implementation/2026-11-17_r59/R59_EIGHT_RESOURCE_COST_AND_APPROVAL.json:40)

## 1. 独立观测与唯一写端

- 每个阶段沿用 S 保有的真实创建返回进程柄。任一获准时槽可先调用 `WaitForSingleObject(handle,0)`，不依赖两路 EOF。对已绑定的进程对象，`WAIT_OBJECT_0` 证明它已退出；可信身份、退出码、实际时间和等待错误继续按各自原条件取证。已退出进程关闭自身全部句柄，其他持有者的副本需要另外结清。 [等待返回语义](https://learn.microsoft.com/en-us/windows/win32/api/synchapi/nf-synchapi-waitforsingleobject) · [进程终止的句柄规则](https://learn.microsoft.com/en-us/windows/win32/procthread/terminating-a-process)
- V3 的每个标准流写端初始由 S 持有，经过确切继承名单交给合成子进程。S 在恢复前按名单关闭本地写端，正式裁决帧记录该事实，原子进程退出和双方 EOF 已另有回证。这一合成轨迹支持两案复用同一持有职责。正式前提仍包括独立核实际 P 和保管写端的继承名单、所有写副本和仍在执行的写入，明确排除由其他进程保留的写端，以及未确认的关闭。一个持有者退出后，若另一个活进程仍保留同一写端，则空管观测可继续发生，单凭前者退出无法进入确定的尾读阶段。 [V3 继承名单](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RETAINED_PROFILE_SCOPED_WRITER_V3_EXECUTION_SOURCE.py.txt:406) · [恢复前关闭](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RETAINED_PROFILE_SCOPED_WRITER_V3_EXECUTION_SOURCE.py.txt:470) · [合成实测回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SCOPED_WRITER_V3_ACTUAL_DECISION.md) · [匿名管道写柄终结](https://learn.microsoft.com/en-us/windows/win32/ipc/anonymous-pipe-operations)

## 2. 写端终结后的三次上界

在已确知全部写端终结、独占读端、待取正文保持在该管道中，且本次正量读取能完整返回已报告可用字节的模型下，终结时的待读字节数固定。先 Peek 完整待取量，检查已收正文加待取量仍在每路 4,096 字节规格内。若有待取正文，按报告的精确长度一次读取，再以 1 字节请求观察 `ERROR_BROKEN_PIPE`。正文为空时省去数据读取。有效写端终结或 EOF 语义不足、短读、其他错误、迟到或超域时沿原证据规则保留前缀和未决状态。特别要区分 Win32 `ReadFile` 的零实返成功与管道终结。前者还可能来自零字节写入。 [Peek 报量](https://learn.microsoft.com/en-us/windows/win32/api/namedpipeapi/nf-namedpipeapi-peeknamedpipe) · [ReadFile 的管道错误及空写语义](https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-readfile)

在这些前提下，每流收尾最多 1 次 Peek、1 次数据读取、1 次终结读取，**四路至多 12 次**。当正文数据读全量实返且只有末次 1 字节终结请求时，每路请求量最多 `b_i+1≤4097`。与只用末次 Peek 的旧方法相比，这个形状用去满长流的最后一字节请求预留；其他短读差额仍按实际累计，不能假定有可用余量。此处只给证据采集；句柄关闭、`GetExitCodeProcess`、`GetProcessTimes`、实际持久化及回读均另计。 [原 4,097 字节合同边界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_BATCHED_PIPE_COMPLETION_AND_R2_BOUND.md)

## 3. 时槽与具名来源检查合账

若每个时槽最多一次零等待、两次 Peek、两次据实报量的数据读取，最多列 **5 次**。每个观察窗按绝对时点派发，漏过的槽不补发，每槽不重复，退出后每路仅进入一次上节收尾。两阶段串行；两段工作各使用不超过 30 秒的观察窗，在一次失败后最多使用一个 10 秒收尾窗并停止新阶段。 `Δ` 毫秒间隔下，可预留的槽上界是 `N=2 ceil(30000/Δ)+ceil(10000/Δ)`，合计 `5N+12`。正常两阶段用 50 毫秒时至多 **6,012 次**，含一个失败补收窗则为 **7,012 次**。这份调用界只依赖每槽最多发起的动作数，非尾读可以接受任意正批量。它不保证所有动作及时返回、生产者及时退出或故障情况下总能完整取证。轮询计时、超时终止、线程与持久化都应按真实接口归入剩余额度。 [原 V3 30 秒工作窗](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RETAINED_PROFILE_SCOPED_WRITER_V3_EXECUTION_SOURCE.py.txt:445) · [原 10 秒收尾窗](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RETAINED_PROFILE_SCOPED_WRITER_V3_EXECUTION_SOURCE.py.txt:674) · [R8 已下发与返回边界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_R8_TERMINAL_WITNESS.md)

已用准备记录复算旧形状的一次完整运行包盘点。目录下有 **184 个文件、10 个目录**，每个对象报告 **4 条 ACE**。旧 V3 对每对象有打开与关闭各一次、真实身份及最终路径四次、DACL 读取与控制标志各一次、ACL 计数两次、ACE 取得四次。每文件另外读正文一次。按选出的这些 API 计，文件至少 15 次，目录至少 14 次，总计 **2,900 次**。每对象再计代码确实发起的路径 `lstat`，得到 **3,094 次**。此处没有计目录枚举、SID 转换、安全信息释放、独立权源和原件读入，旧包盘点通过是本项下界的前提。各调用是否纳入同一 10,000 次账由正式合同冻结。历史 V3 的原批准不按新口径回判。 [实际准备记录](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_EARLY_PREPARATION_RESULT.json) · [原运行包盘点](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RETAINED_PROFILE_SCOPED_WRITER_V3_EXECUTION_SOURCE.py.txt:314) · [实际身份和 ACE 帮助函数](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_EARLY_ARCHIVE_NAMESPACE_SOURCE_DRAFT.py.txt:155)

| 时槽间隔 | 工作及补收槽上界 | 观察与流收尾预留 | 预留 3,094 次盘点后可用的名义次数 |
|---:|---:|---:|---:|
| 50 ms | 1,400 | 7,012 | 超 106 |
| 51 ms | 1,375 | 6,887 | 19 |
| 60 ms | 1,167 | 5,847 | 1,059 |
| 75 ms | 934 | 4,682 | 2,224 |
| 100 ms | 700 | 3,512 | 3,394 |

在保守的独立预留规则下，50 毫秒这组样例即使只加入具名盘点下界也不成立。其余行只给后续盘点的最大名义空间，实际联合调度、未计动作和时间有效性仍待证。下一项对与两案实际 S 有关的目录枚举、权源/文件读取、进程记录和失败收尾计算**同一范围的调用上界**，再与所需响应时限一起决定是否可用该时槽方案。此次为源码及现有证据的静态合账，未运行历史 V3、正式两案、Native Job 或 G2 回归。 [原逐案资源责任](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_PER_ATTEMPT_RESOURCE_LEDGER.md)
