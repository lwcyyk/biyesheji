# 固定 Runner 命令集合的工作集对照

## 可证伪的分离声明

输入为 V37 Runner 与 V11 Bootstrap 原文，以及同一已核验 PowerShell 7.6.9／.NET 10.0.14 的 JSON 往返、Secondary Logon 状态读取和四阶段命令生成。实际 AST 中，脚本自定义函数之外的命令只有 Set-StrictMode、Where-Object、ConvertTo-Json、ConvertFrom-Json 和 Get-Service。最强通用宿主可用固定的初始命令集合运行这一已知程序。当前默认初始状态实测含 234 项命令和 6 个 Provider，在单个具体输入上仍要保留该通用初始表。候选只注册脚本需要的命令，维持 FullLanguage 和同一类型与来源。

度量为启动到公开 Ready、作用域测试和退出后的原进程工作集及私有提交峰值。预测固定命令集合减少 Runner 生命周期工作集至少 3104768 字节，这一预测可由实际相同工作负载的两次互为对照测量推翻。Bootstrap 和 Runner 的已核命令若有未能执行、类型或输出差异、解析或原退出变化，也拒绝此候选。诊断会明确标注任何只用于测量的命令，不将其作为正式运行负载。

本轮先在公开宿主对比状态和功能，正式 Runner 载体与派发包保持现有 V25。使用当前签名锁和原 TPA，局部只执行普通 JSON、服务状态只读、Where-Object、类型与脚本解析。实际处置、身份和读取分析不得通过公开诊断替代。

局部对照已完成，相同公开功能下默认状态和固定状态的原进程均实际退出 0，双路 EOF 完整。默认状态的生命周期工作集峰值减去固定状态为 11137024 字节，大于原预测差额 3104768。此前诊断依赖 Get-Service 对象的 ETS Name 别名及隐式 IsWindows 变量，修正了公开核验方式并在候选状态显式注册平台变量。初次 Measure 函数被 PowerShell 内置别名遮蔽，原空行记录不形成有效测量，后继失败及原记录均保留。

生产后继只注册 Set-StrictMode、Where-Object、ConvertTo-Json、ConvertFrom-Json、Get-Service，提供操作系统实测的 IsWindows 并禁用模块自动加载。诊断用 Get-Command 由直接核对注册命令类型替代。目标载体为宿主 V13，其运行器、原参数、原 Bootstrap 和 Native V31 均沿用当前锁。初始 FullLanguage 模式、退出捕获和原句柄协议继续使用现有实现。后继 R5 必须同时使用实际新宿主状态、当前源码、实际外层 Pin 和当前 Probe 源再测。 [有效局部回证](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_R5_FIXED_COMMAND_STATE_ACTUAL_V6.json>)
