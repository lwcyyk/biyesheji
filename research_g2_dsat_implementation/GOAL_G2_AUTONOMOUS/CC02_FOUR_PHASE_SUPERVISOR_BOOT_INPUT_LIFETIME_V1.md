# CC02 Supervisor 引导资料的明确生命周期

## 可证伪的分离声明

输入族是原管道许可的 CC02OWR2 装载资料、Supervisor 已核验并持有的实际范围，以及原 Runner 尚待接收的 Binder。具体反例取 Scope 2,923 字节、Proof 1,915、Bootstrap 2,694、Binder 9,216 和原 MasterFrame 112 字节。冻结 V47 的 Material 五个只读数组和存活 JsonDocument 可以在外层协程等待首个 Probe 时保有这些数据。最强常规采用明确的单次所有权移交，在身份、摘要、原物和允许的启动参数完成验证后解除解码容器与已用文档引用，仅让 Binder 原阵列随真实同步送达存活。候选采用同一办法，预测解码容器不再持这五个数组，创建 Runner 之前移除已用文档的源缓冲，原 Binder 成功送达后在下一次控制消息读取前清引用。

度量是原五块数组的可达引用及物理宽度、原 9,224 字节消息和其中原柄值、真实管道请求与读回、期限和未决资源。保留同一对象的 File ID／read-only capability、批准摘要、Scope 参数、真实句柄和 EOF 条件。Binder 未成功观察时保留原引用和既有失效语义，重复转移拒绝。使用相同明确移交的常规方法可得到同样结果。开发验证限实际编译体的受限方法和自有文件、管道，无正式凭据、保护文件或四阶段启动。


## 实测和冻结

| 构件 | 字节 | SHA-256 |
|---|---:|---|
| CC02_FOUR_PHASE_SUPERVISOR_ENTRY_V48.cs | 23,407 | 068c9d6e1bbdea72c558e53fde0cc26f181b0881e50ddb829e8f0b713f0edd3e |
| CC02_FOUR_PHASE_OUTER_ADMISSION_WIRE_V6.cs.txt | 10,582 | d180a9638f6506228aba3f98a27a5ff8f266e82ee631aa771a1b39db6506836f |
| CC02_SYNTHETIC_SLOT_SUPERVISOR_V24.ps1 | 43,922 | 3064b2aeba16a7b64474086906dfa9423b8f74436c434604a9e864c50360d6c7 |
| CC02_FOUR_PHASE_SUPERVISOR_BOOT_INPUT_LIFETIME_CANDIDATE_V1.dll | 123,392 | 5131875cb258d7776a5947268d37c77b47e8d3363f885c0eb9a989600673e8d4 |

现有 Receiver V23 联编件已确定性重建并逐字节吻合。新联编件是保留原 Runner 和已发布 Probe 来源的局部候选。入口从获核解码容器解除五块负载的引用，在创建 Runner 前取定证据 ID、关闭 JsonDocument 并断开已用 Scope 等输入。在原始管道成功返回后，由同一引用参数释放 Binder，控制消息循环之后才开始。超额前置分支仍留 Binder。原身份、期限、摘要绑定、原进程和尾部责任继续执行。[Supervisor V48](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_SUPERVISOR_ENTRY_V48.cs>) · [Receiver V24](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_SUPERVISOR_V24.ps1>) · [接收材料 V6](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_OUTER_ADMISSION_WIRE_V6.cs.txt>)

实际 .NET 9.0.10 夹具保留解码容器，旧五块分别可达，新五块在释放后全部可回收。这组实际原负载为 **16,860 字节**。实际 JsonDocument 持有 2,923 源字节，Dispose 后复核对象可回收。真实本地原消息仍为 **9,224 字节、2 次调用**，原 Binder 和借用后复制的同一自有文件读回一致。预算在发送前拒绝时，零读写、引用仍在。首次夹具因传给反射的 SafeProcessHandle 类型与 SafeFileHandle 形参不符而退出。修正为非拥有包装，并保持实际原进程句柄有效后全部通过。生产 Main 和四阶段均未运行。[真实管道、原物和 .NET 证据](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_SUPERVISOR_BOOT_INPUT_LIFETIME_ACTUAL_V1.json>) · [执行夹具](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_SUPERVISOR_BOOT_INPUT_LIFETIME_FIXTURE_V2.cs.txt>)

## 联合准入的新差额

真实外围 V15 的扩展区从 **89,832** 开始，最多 8,472 字节。后继 Runner V31 与 Native V26 加原目录头后，即使 Scope 只有 1 字节，源末位也到 **91,109**。读入实际 V15 的布局函数确认 89,832 接受、89,833 拒绝，三个新源长度均拒绝。紧凑区最大双路合计 488，489 字节已失败。该输入会留下缺失的外围原文回证，不能直接使用后继版本正式启动。[物理布局和边界结果](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_SUPERVISOR_BOOT_INPUT_LIFETIME_RESOURCE_DELTA_V1.json>)

只压缩 Runner 不动格式以外的原件时，实际 Deflate 实测为 **24,412→7,944** 字节，解压恢复原字节；按 Scope 上限，来源终点可降到 77,563。Native 原件 50,176→24,115，同样验证逐字节。独立验证仍需保留压缩片和解出原件的两重尺寸、SHA，绑定生产 Binder 解码、实际 I/O 及失败窗口。当前只保存常规压缩对照，无新格式接线。下一处可继续修复的是仅压缩 Runner 的来源成员，腾出原 8,472 字节扩展区。

既有 259,871 字节主同窗小计继续供其余拥有者加账。16,860 字节来自本轮刚查明的 Supervisor 源持有，不能从此前已经排除该项的小计再减一次。新 Supervisor 比当前 V47 原生文件多 1,536 字节，正式外围重新绑定时须计实际分块及大数组。完整 R2、R3、R5、R8 和入口仍在验核。正式四阶段 0 次、唯一额度保留。[资源差额](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_SUPERVISOR_BOOT_INPUT_LIFETIME_RESOURCE_DELTA_V1.json>)
