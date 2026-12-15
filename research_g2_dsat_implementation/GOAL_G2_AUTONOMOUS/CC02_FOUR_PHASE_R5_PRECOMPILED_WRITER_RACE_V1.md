# CC02 Writer 竞争的低驻留候选对照

## 可证伪的分离声明

输入族为本机 Windows PowerShell 5.1 上两个同时到达的同卷 CREATE_NEW、一个真实临时叶和固定的创建掩码。具体实例取当前四角色同窗 V2 样本。Probe 用接近正式的一次 -File 编译，工作集在竞争前为 95,444,992 字节，运行两个 PowerShell Runspace 后为 120,688,640 字节。四角色保持活体时总计 293,978,112，超 268,435,456 字节 25,542,656。强常规实现用预编译的两条短线程与 Barrier，仍需同一原生双提交、各自发起／胜负和有界归属，但无需运行时构造两个 PowerShell 管线与运行空间。预测在确切相同的 NTFS 自有叶、其他三个固定源和单次编译 Probe 接线中，预编译线程路径能使该竞争局部的工作集增量小于旧 25,243,648 字节。由于竞争前已略超，局部下降不预设四个角色可以整体通过。相同语言和原语的成熟预编译方法可达到同样结果，没有算法优越性主张。

度量为同一四角色输入在 READY、竞争后、原柄终态的工作集及提交，两个 CREATE_NEW 的发起和唯一胜者，已预占叶的双方拒绝，过期前未发与在途句柄保有。旧掩码、同一叶、双线程屏障、禁止重复派发与原句柄所有权保持。候选只组入公开夹具，使用工作区自有临时叶。生产 Probe、保护副本、正式入口和限额均保持。若竞争退化为串行、丢掉已发未知、证据改变或工作集降幅无法复现，则不将该候选用于正式入口。 [当前直接过限样本](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_R5_CURRENT_ROLE_OVERLAP_ACTUAL_V2.json>) · [真实 Writer 胜负和保有](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_PROBE_VERIFIED_WORK_CLOSE_ACTUAL_V1.json>)

## 实际对照结果

Windows .NET Framework 编译器生成 6,144 字节的公开候选，固定同一 CreateFileW 参数，使用两个短线程和同一 Barrier。实际新鲜叶两次发出，一胜一负；已占用叶两次均拒绝；输入到期发 0 次；各重复调用均不派发，已返回的原句柄由夹具负责释放。此处未制造原生 I/O 长期不回的情况，待定句柄只按源模型保有，生产 R2 及异常完整性尚待验证。 [真实争用与失败对照](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_R5_PRECOMPILED_RACE_SEMANTICS_ACTUAL_V1.json>)

四角色实测复用同一 CLR 和实际入口、V41、Runner V27／Native、同一次 -File 编译的 Probe V11 前缀。仅公开 Writer 局部改成预编译双线程。各过程原柄及两个实际 EOF 通过，临时物件全部回收。工作集同窗从 293,978,112 降至 282,554,368，实测少 11,423,744 字节，仍超 14,118,912 字节。工作集生命周期峰值合计 288,317,440，仍超 19,881,984；私有提交生命周期峰值合计 144,076,800。测量构成一个公开候选的残余过限证据，不能批准生产发布或将正式额度视为已执行。 [同次四角色原始对照](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_R5_PRECOMPILED_WRITER_RACE_ACTUAL_V1.json>)

保持现有正式限额和保护副本。当前与正式相关的最小内存责任仍需从宿主加载或其他同窗开销中取得真实的额外减额，并覆盖完整成功和失败生命周期。仅将这份线程候选接入生产不足以闭合 R5。
