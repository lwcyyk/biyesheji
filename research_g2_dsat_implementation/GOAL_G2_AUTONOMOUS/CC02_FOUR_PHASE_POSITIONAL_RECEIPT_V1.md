# CC02 监督器定址回执验收

## 可证伪的分离声明

输入族是已由原柄预留 16,384 字节、至少含 23 字节尾部证据的公开文件。具体实例的共享游标为 15,360，预留区及尾部的字节可逐字节区分，监督器提交长度为 12,768 字节。度量为恢复正确偏移所需的显式文件调用、写入后的原 File ID、回执 SHA-256，以及回执终点以外字节是否逐一保持。

现有 `FileStream.Write` 在具体的非零游标实例中需要增加 `Seek(0)` 才能覆盖正确的回执区。若沿用最强的通用流接口做法，即取得游标独占后 `Seek`、`Write`、同步，已知游标下需要至少三次显式文件调用。标准 Windows 定址 I/O 已能把显式写与同步合计为两次，候选直接复用 .NET `RandomAccess`。预测在原柄上的零偏移写与同步共两次，最大片段止于 12,768，卷号和 File ID 不变，后接预留和尾部全字节匹配。若实际写错位置、越界前触发写入、相邻字节改变或原 File ID 不同，则拒绝候选。与成熟定址 I/O 持平。

验收只允许自有公开夹具。原 Entry 的 Job、来源、联合证明和回执对象来源门保持。测试检查对象身份和字节内容的读回独立计量，生产既有尾部预算只保留写与同步。

## 已核结果

PowerShell 语法和 Receiver V8、Entry V13 的内存联编通过。公开夹具五项均取得预期结果。该联编仅运行实际定址写方法及不全联合证明的拒绝判据。 [原始回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_POSITIONAL_RECEIPT_ACTUAL_V1.json) · [可复核对照](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_POSITIONAL_RECEIPT_EXECUTED.ps1.txt)

| 输入 | 原柄实测结果 |
|---|---|
| 顺序写，游标 15,360，写 12,768 字节 | 文件增长到 28,128 字节，零偏移回执缺失，外层预留与尾部改变。 |
| 定址写，游标 15,360，写 12,768 字节 | 长度保持 16,407。零偏移回读摘要与提交值相同，外层预留、尾部及其余字节相同。 |
| 定址写，游标 16,407，写 984 字节 | 长度保持 16,407。零偏移回读摘要与提交值相同，其余字节相同。 |
| 定址写，拟写 983 或 12,769 字节 | 各在写入前拒绝，整个文件仍为原字节。 |

五项都在同一原柄上核对 24 字节卷号和 File ID。夹具原物件均由各自保有的柄在关闭时回收。回执仍为 984 字节固定头和原长度字段。`SealReceipt` 使用现有缓冲的只读 span，零偏移写至多 12,768 字节，距外层预留起点余 2,592 字节。生产本地尾计保持两次明示操作，即写和同步。`receiptFlushed` 仍在两项均返回后置位。公开回读另有一次请求，生产只保留原同步语义，独立回读需在真实外层合账。联合 R2 仍为条件 891／896，完整 R3 仍待证。 [Receiver V8](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_SUPERVISOR_V8.ps1:262) · [Entry V13](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_SUPERVISOR_ENTRY_V13.cs:224)

旧定位说明的 Receiver V7 表格摘要存在笔误。原始 26,841 字节与历史来源锁一致，SHA-256 为 `6ce9e4834519b4eead7d0e784c77e3b68c689f06417f0866650b9fc2dfca0af7`。旧说明留存原字节。 [历史来源锁](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/SOURCE_LOCK.json:23702)

## 四阶段准入

PID 61200 的独立管理员 PowerShell 窗口仍在。先前的原柄观测已保存其主令牌、提升、无 Job 及创建 FILETIME。当前仍需接通实际创建链和外层终态原柄，保留三进程与失败收尾证明。Entry V13 仍创建独立的 `four-phase-supervisor.bin`。下一项接线须在释放 Worker 前把真实保管方的 `after.json` 原物件交付给 Supervisor，并把一次附加权接纳接入可信 ACK。保护 V11 范围、Runner V18、Native V18、`after.json` 和独立监督回执按名只读观测均缺席。四阶段 0 次，凭据读取 0 次，保护写入 0 次，额度仍为 1。 [已有宿主原柄观测](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_EXTERNAL_WINDOW_READONLY_ACTUAL_V1.json) · [接纳前置](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_APPEND_ACK_ADOPTION_V1.md)
