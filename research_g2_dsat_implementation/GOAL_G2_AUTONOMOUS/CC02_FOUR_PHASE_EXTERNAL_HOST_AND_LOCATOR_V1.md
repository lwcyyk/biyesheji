# CC02 合格窗口的只读观察与未知终态定位

恢复后已通过只读原进程句柄核对用户提供的管理员 PowerShell。实际 PID 61200，账户 `小豆子\a1887`，主令牌 `TokenType=1`、提升为 1、`IsProcessInJob` 返回 false，读取时创建 FILETIME 为 `134399776050623241`，退出时间为 0。该证据清除这个窗口的宿主身份类型缺项。实际启动者、按原柄传至正式 Supervisor、单叶保管者和联合准入仍各待证。此只读查询的工具进程没有因此取得该窗口的执行能力。Scope V8、`after.json` 和旧 Supervisor 回执均为 Win32 2。 [原始窗口证据](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_EXTERNAL_WINDOW_READONLY_ACTUAL_V1.json)

## 可证伪的具体输入

输入族为已从认证对端核同一 `after` File ID，Runner 公告一个确切保存片段的范围，最后 Probe 仍有原进程终态未证。具体取原物件已保存 23 字节失败正文、合法偏移零、完整 32 字节 SHA，最后一次原句柄观察仍活或未知。度量是独立回执能否保有位置、长度与完整摘要，是否误记正文已核，以及大读区是否分配。V6 的强常规完整体确认链在该输入上必须拒绝任何大正文。它的当前 `grant=locator?phasesBound:...` 连 32 字节的受限定位摘要也拒绝，外层拿不到该凭据。标准局部消息保全能在同一状态只取小布局。本轮候选采用这个办法，预测完整摘要被保留、接受标志与正文验证分开、无原文读取和无额外持久文件。若读出范围前要求全部实际终态的原约束被改弱、无保护原物件仍接收、消息不完整被登记或任一数据通路自报成功，否决候选。无新系统机制主张。 [V6 末帧条件](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_SUPERVISOR_V6.ps1:354) · [无 ACK 实际原件保全](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_APPEND_NO_ACK_ACTUAL_V1.json)

格式 V5 在原固定 984 字节头中的既有偏移保有 SHA 与位置，增用保留 152 处的长度。位 128 只描述收到经当前原物件绑定和完整帧验明的定位。原位 4 仍专指在旧的全阶段终态、真实 Worker 终止和双 EOF 均证明后从原文件核到具体正文。旧正文长度字段 16 在未知状态保持 0。大区实际分配仍在所有旧门通过后。新有限定位使用原已分配的 32 字节缓冲，成功路径没有增加数据读写次数。未证终态分支原先不收摘要，现在加一次 32 字节读取，去掉的那条大读本来属于单独的可达成功确认分支，因此联合最坏上界不能凭直觉推断，继续逐项核计。

## 公开物件验证和实际候选

| 对照 | 保留定位 | 原件读取 | 结果 |
|---|---|---|---|
| 原最后阶段未证 | 是 | 0 次 | 业务状态 2，正文核验 false |
| 原 Worker 未终止 | 是 | 0 次 | 业务状态 2，正文核验 false |
| 任一路 EOF 未证 | 是 | 各 0 次 | 业务状态 2，正文核验 false |
| 未收到完整定位 | 否 | 0 次 | 保留原默认状态 |
| 所有旧端点条件满足 | 是 | 实际 1 次、24 字节请求 | 同一公开原柄实回 23 字节且摘要一致，业务状态仍为 2 |
| 旧端点条件满足而摘要不符 | 是 | 实际 1 次、24 字节请求 | `JOURNAL_RANGE_DIGEST`，正文核验 false |

使用实际新编译的两个局部方法，七个数据对照均通过；无终态缺项的对照只用公开临时原句柄。保持未验证定位的上下文依赖原已验 File ID 和原控制帧。模板严格要求 locator 模式的合法长度、对端已验原物件和确切完整的 32 字节消息后才复制字段。成功默认仍只可能走原小报告和完整阶段校验。未进入 `Main`、`RunCreated` 或真实受保护写。内存编译构建和 Runner 原协议保持，联合准入缺失仍被拒。 [七项原始回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_LOCATOR_DEFERRED_READ_ACTUAL_V1.json)

| 候选文件 | 字节 | SHA-256 |
|---|---:|---|
| Supervisor Receiver V7 | 26,841 | `6ce9e4834519b4eead1d7b29e5960b6d3a528f9d145c6884015e0416587aef42` |
| Supervisor Entry V11 | 17,786 | `eb79751259679037b915907b64344c2f0131496dca137f3ccd65cb3650e8bd8c` |

Scope V9 仍独立未发布，Runner V17 保持原文件。之前测得的条件尾账上限还需合并原柄接续，保持明确小读取、原物件占位、受限内存和截止。单叶外层所有者与真实交付、实际四阶段受保护来源、联合 R2／R3／R5／R6／R7／R8 仍须闭合。实际四阶段启动、凭据读取及受保护写入均为零。 [Receiver V7](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_SUPERVISOR_V7.ps1) · [Entry V11](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_SUPERVISOR_ENTRY_V11.cs)
