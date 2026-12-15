# CC02 四阶段同柄直接封存的预算复核

试验覆盖现有 Probe V5、WinCred V6 候选描述符、Runner V9 四阶段主体及 Supervisor V3 的明示动作。现阶段只建立可复查的直接证据路径和条件预算。原四阶段验收继续需要探针角色实际依次通过、真实退出与两路 EOF、同物发布证据和所有失败回证。 [上一轮通道研究](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_TRANSPORT_AND_RESOURCE_STUDY_V1.md) · [Probe V5 实际发布](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_PROBE_V5_PROTECTED_PUBLICATION_ACTUAL_V1.json)

## 公开包络的同柄写入与回读

输入族固定为 816 字节头、至多 99,168 字节已允许正文。用冻结上界实例 99,984 字节，观测临时独占 CREATE_NEW 文件的公开夹具。它用一个 99,985 字节工作区，保存写前摘要，依次发出写入、同步、回零、同柄回读和关闭各一次。请求读取 99,985 字节，实际精确取回 99,984 字节并匹配摘要。同名 CREATE_NEW 拒绝已占用测试路径。临时文件关闭后消失。此次没有实际项目阶段、权限、凭据或角色操作。计量口径为应用发起的具名操作，FileStream／OS 内部动作仍属旧独立记账项。 [公开夹具原文](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_PUBLIC_DURABLE_REPORT_CHECK_V1.ps1)

在要求通过另一进程接收后再按同样五步耐久保存的策略族中，成熟 Windows 机制也至少支付一次报告发送和一次独立接收。对上述最大包络，直接由已经独立于 Runner 的 Supervisor 保存，可以去掉这两次中转，同时保留同一最终证据和原句柄监督义务。条件是原验收的独立角色就是 Supervisor，后端读取不参与运行期间的证据真实性。最强可用的成熟直接文件 API 与拟议方法相同。本段给出对有限中转策略族的可证伪差额，不作全通用算法优势主张。

## 四阶段的具名工作预算

下列为冻结源码的累计上界。线程任务、声明的各读请求和实际控制与关闭都在原口径中，各项按一次按序前缀计。前三个已通过阶段 stderr 均为空，因此最多一个最后失败阶段需要另付四次 stderr 读取。Writer 的原进程和令牌后移关闭，逐项入帐。 [实际 Launcher](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_RUNNER_V9.ps1:996) · [主流程](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_RUNNER_V9.ps1:1309)

| Runner 工作项 | 上界 | 核算 |
|---|---:|---|
| 至第一个 Probe 的原前置 | 99 | 初始管道 8、监督柄 3、提升角色检查 4、服务观察 1、普通令牌 8、八目录 40、解释器 13、Probe 6、九空名 9、journal 3、首封存 4 |
| 四角色与已发失败前缀 | 160 | 每个完整阶段最多 39，至多一个失败分支对 stderr 增加四读。39 内含创建、原柄、接线、身份、回执、读取、终点和该角色所留后继关闭 |
| before / writer / restart 记录 | 12 | 每件创建、写入、同步及关闭 |
| 单叶 DACL 发布与回证 | 21 | 含同物两次事实、只读候选、实际设置、有效位核查及三项例行关闭 |
| 三目录同步 | 9 | 每项 File ID、DACL 与同步 |
| **合计** | **301** | 原 313 为守卫值 |

原 Supervisor Run 工作 60 可分成前置及双管 21、首 HELLO 2、四个报告原柄及 ACK 24、前三个已结束 Probe 的终态与关闭 12、最后请求 1。用同一初始留存的 worker 原柄校验 PID 一次，可消去对该同柄重复查询的三项净成本。直接使用真实启动返回的原柄可消去旧的重新 OpenProcess 一次。这两项的可复核预测仅覆盖持有并锁定同一 Windows 对象的输入域。 [原柄接受与观察](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_SUPERVISOR_V3.ps1:158)

修正后的基础工作上界为 **301 + 519 + 56 + 1 = 877**。1 为 WinCred 读取，CredFree 另计尾部。896 以内余 **19 次**供新真实启动、普通宿主身份、实际源与准入、证据文件首次创建和批准绑定的具名动作。该 19 次为准入条件，尚无完整外层逐项闭合回证。不得套用此前描述符入口的工作或尾部守卫。

## 尾部、内存与同物验收条件

1. 原四阶段的最大尾部组合为 Probe 82、Runner 26、Supervisor 20。单消息正文在一读且消息完整的同一域内把 Supervisor 的正文读预留 4 次降至 1 次。CredFree 增加 1。原最大回报链为取 stdout 句柄及头和正文两写三次。以同一独占报告文件替换成单写、Flush、Close 三次，最后增付回零和复读两次，组合尾部上界为 **82+27+19=128**。仅头或正文未完整的分支仍按一读上界和真实 EOF、关闭、失败前缀累计。原角色退出与两条管道的责任保持。 [原尾部核算](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/FINAL_ACCEPTANCE.md:968) · [原发送](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_SUPERVISOR_V3.ps1:352)
2. 复读最多请求 99,985 字节。按原尾读取 231,072 字节合账，条件上界 **331,057／524,288 字节**。Supervisor 的原本地读取限为 100,000；直接封存须重新分配其本地限额，包含同柄复读，合并上界保持。不能在原本地守卫下宣称就地可执行。
3. 正文完整工作区可在已有的 Probe 终止与实际允许正文之后创建，仅在现有 Supervisor 的 99,168 正文工作区上多计 816 字节头和一个长度哨兵。固定小头与管道按原角色保留。在条件旧包络 231,664 上组合为 **232,481／262,144 字节**。当 Runner 尚无终态时只依所知数据和真实 buffer 借用状态保存前缀。仍须规定报文取消、文件回读和失败闭合的拥有者。未验证 CLR 或实际工作集峰值。
4. 报告文件须在作用域启动且授权成立后以 CREATE_NEW 预持有原柄。同柄 SHA、精确字节数、同步与最后关闭在尾部分别记数。外层流水线没有随启动增加本次大正文读回或未记数的发布。若正式范围保留额外终点读、溢出支路、尽力取消或需发出的额外尾部动作，现有尾部上界没有余量，须重新证明。

下一步以具名 19 次工作清单和尾部 128 的实际实现边界为准。当前普通态下的公开文件夹具支持同柄报告原语，不构成受信角色启动或任一四阶段实测通过。
