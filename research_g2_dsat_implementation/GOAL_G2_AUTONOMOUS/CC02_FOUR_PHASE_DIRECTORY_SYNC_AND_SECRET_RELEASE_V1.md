# CC02 三个同柄目录同步与末阶段前的凭据释放

## 可证伪的分离声明

输入族为 Runner 已经核过 卷号、File ID 和 DACL 并连续保有原句柄的三个同步目录，以及 Recovery 已按原合同确认、随后进入 ObserverAfter 的路径。具体输入是同一个普通 NTFS 公开目录创建的可同步读写引用，启动阶段查得 24 字节身份，文件系统没有关闭和替换该引用，随后原柄同步。冻结 Native V23 在这一输入上实际源码路径必须再次调用一次 File ID、一次 DACL 和一次 Flush。同一原文件对象可在同一次工作实测中提供该实例。句柄初始身份不可因以后按名访问而改变。最强常规的打开时身份固定、使用时动态描述符复验能用一次实际 DACL 和一次同步完成，当前通用再查询路径多一次。不同句柄、不同计量归属、已关闭原句柄或错预期 ID 必须走真实验证或拒绝。描述符有变化仍必须在同步前报出。度量是每目录的显式调用、请求字节与实际 Fail-Closed 行为。

第二个具体输入是 Recovery 已真实完成、随后 ObserverAfter 返回可定位失败。Native V23 只在 Writer 和 Recovery 读取 SecureString，ObserverAfter 走独立普通主令牌。当前 Runner 收尾要释放该 SecureString。采用最强常规的最后使用后释放，在 Recovery 验证结束、进入 ObserverAfter 之前预付并完成这项关闭，预测该路径少 1 次尾调用、多 1 次正常调用，早失败继续持有并照原计费。若调用效果不明，停止进入 ObserverAfter 并保留既有失败状态，禁止重复关闭。跨三目录的合计预测为正常少 2 次、尾部少 1 次。两项同时闭合时，沿冻结条件账正常由 896 到 894，未付两项外围首次身份时为 896，定位失败尾部由 129 到 128。真实外围和未列费用仍待实际联合核算。

只用自有公开 NTFS 目录和自建 SecureString 复核，候选不读取系统凭据，不启动四阶段，不处理保护目录。现有源码原字节保留。 [目录同步原码](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RUNNER_V23_NATIVE.cs.txt:526>) · [此前条件账](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_TAIL_LOCATOR_CORRELATION_V1.md>)

## 实际对照

- Native V23 在同一个公开 NTFS 目录上同步实计 3 次、读取请求 344 字节。Native V24 复用同一个实际已钉住、仍有效且同一计量归属的原句柄，实计 2 次、320 字节。另开的同一对象句柄和不同计量均恢复到 3 次。错原 File ID 拒绝且不发请求，错描述符实发一次描述符查询后拒绝同步，错文件对象实发一次身份查询后拒绝。测试未修改保护目录。 [七项目录实测](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_DIRECTORY_SYNC_ACTUAL_V1.json>)
- Runner V25 的 AST 确认只有 Recovery 的消费判据通过后发起释放。公开 SecureString 确认已关闭，计入正常 1 次、收尾 0 次。工作截止挡住派发时对象仍归原尾部路径，实测可关闭并记尾部 1 次。注入释放异常仅派发 1 次，报告 `CREDENTIAL_CLOSE_UNCONFIRMED`。Entry V30 接纳实际 Runner 的源码宽度和摘要，拒绝 V24 的摘要。该对照只调用提取的释放函数、预算与来源守卫。 [释放与来源实测](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_SECRET_RELEASE_ACTUAL_V1.json>)

目录夹具先纠正反射路径值的运行时类型，再为自建空目录在创建时提供符合原 320 字节合同的简明测试 DACL。两次诊断都未进入正式阶段。原始目录 JSON 保留七个具名结果和 PowerShell 对 void 反射返回生成的四个 null，null 未作为用例。释放夹具用实际方法调用确认对象已关闭，区别 PowerShell 属性访问对异常的空值投影。目录同步和凭据释放分别验证，任何启动、凭据库读取和保护写入均未发生。

## 候选和条件资源账

| 项目 | 前一条件账 | 本轮变化 | 当前条件账 | 上限 |
|---|---:|---:|---:|---:|
| 正常段 | 896 | 三个 File ID 查询省 3，提前释放加 1 | 894 | 896 |
| 正常段含此前未付的两项外围首次身份 | 898 | 净省 2 | 896 | 896 |
| 内联成功收尾 | 128 | 关闭前移省 1 | 127 | 128 |
| 定位失败收尾 | 129 | 关闭前移省 1 | 128 | 128 |

在任何能够启动 ObserverAfter 的路径中，三个同步都已完成，且释放已确定完成。若同步、Recovery 或提前释放在此前失败，停止进入 ObserverAfter，原早期分支归还仍持有的资源。不会把尚未发出的目录查询或关闭计成已经节省。三个目录的最大请求节省为 72 字节，工作与收尾切分沿原边界。描述符仍在每次目录同步点读取并核对。大失败正文的定位回读保持一笔，真实终态、双 EOF 和封存均用原义务。 [前项分支账](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_TAIL_LOCATOR_CORRELATION_V1.md>)

Native V24 DLL 为 46,592 字节。Runner V25 为 23,626 字节，实际范围输入的长度和摘要绑定已在 Entry V30 复核。汇集运行范围的 8,192 字节上限、Runner、Native 后合计 78,410 字节，加目录头 136 字节为 78,546，保持 81,920 字节来源区容量。联编候选为 76,800 字节，SHA-256 为 `d3463ddb06e8792cf4bb2b183e99442588df896b22da68f31e40fd8bece8247f`，MVID 为 `2797b271-62bd-4bc3-ae32-ab8ab7464452`。 [Native 源码](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RUNNER_V24_NATIVE.cs.txt>) · [Runner 源码](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_RUNNER_V25.ps1>) · [联编候选](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_DIRECTORY_SYNC_CANDIDATE_V1.dll>)

条件计数已回到原限。实际外围的双流、异常收尾、三进程并存及联合 R1–R8 仍待现场。已有管理员窗口 PID 61200 仍可见，单次只读派发和回证尚未生成。未修改保护目录和旧版源码，正式四阶段启动 0 次，额度保留 1 次。
