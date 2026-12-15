# CC02 四阶段回报传输和资源闭合复核

Probe V5 已实际发布并由普通账户核对同一对象、全量 SHA-256 和保护 DACL。WinCred V6 获得三个候选描述符。本文使用普通进程的公开字节试验和冻结源码复核四阶段入口。目录、凭据、正式角色及试验对象均无写入、登录或启动。 [正式发布回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_PROBE_V5_PROTECTED_PUBLICATION_ACTUAL_V1.json) · [候选摘要](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/GOAL_STATE.json)

## 同一实际写入形状的比较

冻结 Runner 的 `Finish` 先核允许字节数和启动数、等真实 ACK，随后只调用一次面向本机 raw 管道的 `WriteAsync`。冻结 Supervisor 在 BYTE 模式最多四次读取声明长度，再读一次哨兵判断原流 EOF。测试使用成熟 Windows 命名管道接口和与原件一致的 48 字节服务端缓冲配置，比较 BYTE 与 MESSAGE，不增加候选项目实现。正文使用固定公开数据。度量是取得匹配字节所发起的正文读数，以及是否能检测边界不符。 [原一次写入](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_RUNNER_V9.ps1:821) · [原接收与终点](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_SUPERVISOR_V3.ps1:294)

| 公开输入 | BYTE 模式 | MESSAGE 模式 |
|---|---|---|
| 单写 99,168 字节，声明长度一致 | 1 次正文读取，字节匹配，后续 EOF | 1 次正文读取，`IsMessageComplete` 为真，字节匹配，后续 EOF |
| 32 字节拆成 1 和 31 两写 | 2 次正文读取后拼合，后续 EOF | 首次完整消息只有 1 字节，按声明长度拒绝 |
| 声明 96，单写 97 字节 | 本次未取该组 BYTE 样本 | 读到 96 字节前缀，`IsMessageComplete` 为假，拒绝 |

初步拆写控制中，拒收后继续发送超过 48 字节的第二段会发生背压，最后触发公开写方的超时。保留该结果。上表的拆写检查使用可放入已知缓冲的 31 字节第二段。生产路径仍需独立确认拒绝、取消、实际写端退出及 EOF，不能把前缀判断代替这些条件。 [可复现夹具](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_PUBLIC_PIPE_MODE_CHECK_V1.ps1)

两种标准模式在当前同等单写样本上成本相同，未证最强成熟方案存在可测优势。MESSAGE 对由冻结 writer 保证的单写契约可以构造一条较紧的**条件性**上界。接受条件为首读恰好等于声明长度、同一消息完整、之后真实 EOF。把生产的四读上界换成一读可少预留三次正文读。多写样本具有不同的接受语义，其结果不用于宣称等能力性能优势。

## R2 与 R3 的联合边界

原冻结四阶段只含 Probe／Runner／Supervisor，正常上界为 892／896，尾部 128／128。单消息条件方案若满足上述契约，尾部预留可从 128 降至 125。按现有 WinCred 取得路径另预付一次 CredFree 的尾部调用后为 **126／128**。这个数字仍未纳入真实外部入口、独立证据留存和失败停机。现有外层协调者有 64 次尾部守卫，直接按其守卫做保守合账得到 **190／128**，实际可达最大值须以新的生命周期和收尾闭合证明。正常期还须把新活体入口与原 892 的代价合并。 [原 R2 分支证明](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/FINAL_ACCEPTANCE.md:968)

上一轮已实测当前协调者的 17,200 字节接收器在 17,201 字节溢出。Run 模式允许 Supervisor 的 816 字节固定回执加 99,168 字节正文，共 99,984 字节。按现有传输处理顺序，有正文的回执只在 Supervisor 先确认 Probe 阶段已终止后才接收；Supervisor 对 Runner 原柄等待超时仍可输出包含已接正文的 UNKNOWN 回执。独立接收端因此要区分以下两个窗口。 [原判据与发送顺序](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_SUPERVISOR_V3.ps1:294) · [旧完成证据门](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_DESCRIPTOR_ADMISSION_V2_ENTRY_HOST_V6.ps1:268)

- **Runner 原柄终止有证。** 若到此才分配完整接收区，Supervisor 与外层两份最大正文、两个 816 字节固定头和一份 8,193 字节 stderr 缓冲的名义和为 **208,161 字节**。余 53,983 字节，仍须支付实际入口对象、原柄证据和其他同窗缓冲。适用条件是端点身份和原 native 终止均真实已证。
- **Runner 终止未知。** 采用此前的 Probe 终止后旧包络 231,664，直接叠加完整外部正文会超限。从外层独立只保持 16 KiB 正文工作区、816 字节固定头和 8,193 字节 stderr 的条件账为 **257,057 字节**，余 5,087 字节。要保留 99,168 字节不截断，16 KiB 工作区至少需要七次正文读取；若逐块落盘还需至少七次相应写入，另计同步和关闭。该失败分支没有落入已证的尾部余量。已有旧包络只含具名对象，余量不能直接登记为实测工作集。

允许探索的下一条工程路线是在现有独立 Supervisor 的真实终点之后，用已经前置授权和绑定的耐久证据接收完整固定头及正文，减少重复 stdout 接收。它还需证明首次创建或写入、按实际流所有权和原柄退出核证、异常前缀及尾部 R2 明示调用守卫。现有结果尚不足以批准新入口实际启动，和原候选取证或保护副本资格分开登记。 [已知原四阶段闭合缺项](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/FINAL_ACCEPTANCE.md:1022)
