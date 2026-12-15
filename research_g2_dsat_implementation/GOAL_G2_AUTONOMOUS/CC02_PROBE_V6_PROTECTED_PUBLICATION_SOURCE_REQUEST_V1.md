# CC02 Probe V6 保护副本发布器源码申请

**待批准源码范围。** 仅允许新增 `D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\CC02_PROBE_V6_PROTECTED_PUBLICATION_V1.ps1` 并作静态验收。派生自成功发布 V5 所用的单件程序。Probe V6、Runner V10、旧发布器、旧保护稿和回证保持原字节。实际提升启动、保护发布及普通发布后回读在新源码冻结后分别绑定到一次独立执行范围。 [Probe V6 静态验收及签入记录](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/GOAL_STATE.json:20176) · [V5 既有实际回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_PROBE_V5_PROTECTED_PUBLICATION_ACTUAL_V1.json)

## 已复核的唯一待发布对象

- 原路径 `D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\CC02_SYNTHETIC_SLOT_QUALIFICATION_PROBE_V6.ps1`。在同一个拒写、拒删共享的只读数据句柄上核得 **50,281 字节**，SHA-256 `3efd3b4160a00425ed73efbd34179391e554da4ae6d6cbfc3b99c41243786556`，原生卷与 File ID `310941663a4166ea5c561b0000000f000000000000000000`。摘要来自一次请求 50,282 字节的原始读取，末态大小、实际规范名、单链接、未删除挂起和 File ID 同柄复核。用户之前批准新稿作者权限，实际发布权限本次仍待单列。 [原源码批准及锁](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/SOURCE_LOCK.json:22644)
- 唯一拟发布目的 `C:\ProgramData\G2-CC02-SlotQualification-V1\tool\CC02_SYNTHETIC_SLOT_QUALIFICATION_PROBE_V6.ps1`。以四个持有的原目录句柄核实卷、规范名、非重解析、File ID 和 OWNER/GROUP/DACL 摘要均与 V5 发布冻结值一致。尚无目标物，固定名的原生 `OPEN_EXISTING` 返回 **Win32 2**。本次只读工具共 31 个工作调用、73,050 字节请求、5 个明确关闭。测试卷的此轮快照不能替代实际发表前的同柄准入。 [旧发布器原目录表与同柄核对](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_PROBE_V5_PROTECTED_PUBLICATION_V1.ps1:42)
- 旧发布器 `CC02_PROBE_V5_PROTECTED_PUBLICATION_V1.ps1` 为 14,160 字节，锁定 SHA-256 `294fc9d1a9bf976dec33a0905822a805827b7d0f1b5c916a2c12dc9965af3da8`，硬编码 V5 原件、已消耗的旧摘要与旧回执名。需生成一份新稿，V6 发布器的实长和真实摘要留待生成后登记。 [旧发布范围与守卫](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_PROBE_V5_PROTECTED_PUBLICATION_SCOPE_V1.md)

## 允许复用及必须改变的边界

1. 保留 `Work` 的单个目标 `CREATE_NEW`、无覆盖、无重解析、精确源长度、源摘要、同柄写后同步及全量读回。将固定源、目标、长度、摘要、V6 类型名与回证字段改为本申请对象。源回读后增加已有 `Identity` 的同柄末态核验。目的对象由本机已确认管理方创建，权限描述符为 SYSTEM 和 Administrators 管理、普通宿主与合成保管者只读，其他 ACE、继承和额外有效写权均须失败停止。普通回读只在真实发布已完成后比较同一卷／File ID、全量原字节与实际描述符。
2. 保留现有固定普通／提升身份检查及批准文件摘要检查。实际提升命令不得单靠从可写研究目录直接按路径装载发布器。后续执行范围须绑定一段受信启动命令，由实际提升进程对同一只读句柄的完整发布器字节核精确长度和批准时的 SHA，随后使用这份已核字节解析，禁止再按路径取另一个程序。允许新稿适配这种调用方式和新的固定工作目录核验。实现不得增加任意路径、下载、命令注入、新解释器或任选输入功能。最终启动命令、现机管理权、起始进程原柄和是否满足实际加载证明仍在发布执行票前闭合。 [已核研究父链与可信入口缺口](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_SOURCE_PARENT_CHAIN_AND_PUBLICATION_BOUNDARY_V1.md)
3. 发布者的唯一受保护终态回证候选为 `C:\ProgramData\G2-CC02-SlotQualification-V1\tool\CC02_PROBE_V6_PROTECTED_PUBLICATION_ACTUAL_V1.json`。可复用已验证的固定保护 DACL 及原流的独占建、同步模型。实际发布前须核这两个名字都空闲。回证限 4,096 字节，不含任何凭据。先独占预留回执，单次目标创建和失败状态都留痕。实际效果不明时保全确认的对象和前缀，禁止重复创建、封存覆盖和按路径无条件清理。回执及照此区分的外层启动和取证须另计，包括非秘密控制台输出。 [原对象和失败职责](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_PROBE_V5_PROTECTED_PUBLICATION_SCOPE_V1.md:14)

静态验收限 AST、源码差异、内嵌 C# 的无产物语义诊断、路径和打开方式、受信加载前置条件、原失败边界、字节上界及新稿实长／SHA。不可导入或执行发布器、Probe 或 Runner。保留旧 V3/V5 两个真实发布票及原来用掉的一次额度。没有 ACL、系统、槽对象或凭据改动。

## 后续真实发布预算的可复核下界

保持 V5 核心布局时，Probe V6 原文比 V5 多 1,137 字节。将旧同口径一次发布的 126,234 请求加两份正文增量，再加一次完整源末态身份 1,080 字节，条件为 **129,588／131,072 字节**，余 1,484。工作调用为 `41+4=45`，尾部保持六项。普通发布后回读预计 77,146／81,920 字节，对应旧 31 次工作、五项收尾。外层启动、原 Scope 读取、受信装载及新增保护回执均不在这些核心数中，执行申请须逐项分别封账。实际发布目标正文写 50,281 字节，另留一个最多 4,096 字节的受保护回证，只有后续独立票可以授权创建和写入。四阶段运行仍照计它自己的全量验源，预算与本发布分开。 [旧实账与回读](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/GOAL_STATE.json:19481)

以上是现有成熟一次性 Windows 发布和回读技术的限定复用。没有新增候选机制或对同强通用方法的性能优势主张。Runner V10 尚有后续启动、原句柄收尾及独立回证工作，本票只针对已稳定的 Probe V6 副本。正式四阶段、真实两案、Job、凭据和原件都保持原范围。

## 批准格式

```text
SHA-256=<本文件完整原字节 SHA-256>
CC02_PROBE_V6_PROTECTED_PUBLICATION_SOURCE=APPROVE
```
