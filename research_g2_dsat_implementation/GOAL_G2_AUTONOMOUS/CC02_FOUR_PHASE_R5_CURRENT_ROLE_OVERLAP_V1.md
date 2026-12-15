# CC02 当前四宿主的同窗 R5 实测

## 可证伪的分离声明

输入族为固定机器上实际装载本轮外围、Supervisor、Runner 和 Probe 的四个重叠进程。具体取上一版已经实测的三个被动宿主工作集 204,025,856 字节，再用同一机器上的 106 MiB 级管理员控制台作为第四个角色。三角色的旧观测无法判断加入第四角色后的 256 MiB 约束。最强常规取证在同一控制窗使用 Windows 原进程引用，观察四个具名角色当前工作集和提交，并取得各自生命周期内核峰值。候选夹具沿用该方法，在两个轻量 .NET 进程中装载实际已冻结的外围与 V41，Runner 使用实际 PowerShell 7 和 V27／Native，Probe 使用实际 PowerShell 5.1 并解析保护 V11。所有实际进程达到屏障前保持活体，采样后再释放。第二个观测点在自有临时对象执行实际 Writer 竞争局部，以覆盖该真实运行空间生命周期。预测同窗结果能区别某个已观测布局过限与尚无过限证据；不以分时历史样本相加推定实际同窗值。采用相同原柄和屏障的通用方法可得到相同证据。

度量为四个进程真实重叠、各原引用身份、工作集、私有提交、终态和两路 EOF，以及 Windows 峰值数据。原固定上限为 268,435,456 字节。夹具用已知可安全解析的真实冻结源码，不调用正式主入口、不加载凭据、不写入保护槽。若局部通过，只证明此公开样本未超，正式四阶段的加载前缀、失败分支和全时段完整峰值仍不能据此登记 VERIFIED。若观测已经过限，同一测量口径下这一具体部署或采样布局必须出具反例状态。 [原轻量三角色实测](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_PROTOCOL3_AND_R5_ADMISSION_V1.md>) · [当前外围构建](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_OUTER_FORMAL_ENTRY_BUILD_V1.json>)

## 排除测量夹具自身的编译开销

初步四宿主测试用九次独立 ScriptBlock 载入选定 Probe 函数，并在真实 Writer 局部执行前观测。其当前工作集峰值已达 356,642,816 字节。随后在单个真实 Windows PowerShell 5.1 原柄上逐段观测，源码与 AST 后为 91,856,896，独立装入各函数后跃升至 142,299,136，实际 New-NativeMethods 返回后为 147,230,720，JSON cmdlet 后为 158,601,216。独立声明这个夹具动作增加了 50,442,240 字节。正式 Probe 一次从原文件加载完整脚本，不能把夹具的九次独立编译算作正式必需资源。

新的对照保留真实 V11 的所有顶层声明与初始化原字节，使用冻结 AST 边界移除整个正式 try 和后续正式退出，再追加只含公开屏障与自有竞态的夹具。用同一个 Windows PowerShell 5.1 的 -File 入口编译一次，其他三角色和两个同窗观测保持相同。若仍超过 256 MiB，超额便不能仅归因于九次独立装入。若明显下降，则保留原过限结果作为已观测布局的事实，正式余量只采用更接近真实加载边界的新对照，仍不能以两个采样点证明正式上界。 [原四宿主样本](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_R5_CURRENT_ROLE_OVERLAP_ACTUAL_V1.json>) · [原柄启动分段](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_R5_PROBE_INIT_TRACE_ACTUAL_V1.json>)

## 单次编译口径的实测

新版公开样本保持两个轻量 .NET 加载器、实际 V27／Native、仅替换正式主块的 Probe V11 前缀及实际 Windows PowerShell 5.1。四个原柄覆盖两个实际活体同窗以及原终态。一次 -File 编译后、执行竞态前的四者工作集 268,734,464，超限 299,008。竞态后同窗工作集 293,978,112，超限 25,542,656，私有提交 154,189,824。四者原柄的生命周期工作集峰值合计 298,422,272，私有提交峰值合计 173,514,752。四原进程退出 0，两路真实 EOF，临时对象清理完成。正式业务、凭据和保护槽的操作均为 0。 [单次编译原始回证](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_R5_CURRENT_ROLE_OVERLAP_ACTUAL_V2.json>)

结论是实际所测加载与竞态布局已过 R5 工作集门。正式四阶段从未运行，正式 R5 仍为 UNKNOWN。上限原样保留。 [预编译线程的直接对照](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_R5_PRECOMPILED_WRITER_RACE_V1.md>)
