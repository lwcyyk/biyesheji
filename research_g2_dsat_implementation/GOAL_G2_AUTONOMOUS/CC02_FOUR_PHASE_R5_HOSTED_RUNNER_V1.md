# CC02 同一 PowerShell 引擎的轻量 Runner 宿主对照

## 可证伪的分离声明

输入族为同一 PowerShell 7.6.9、.NET 10.0.14、V27、Native 原字节及相同本机范围的 Runner。具体取已实测的 pwsh 无 profile 启动。在三个其他角色均活体时，标准控制台 Runner 的驻留为 108,421,120 字节，四角色公开样本仍超过 256 MiB。最强通用方案直接在受信同一 PowerShell SDK 中启动最小运行空间，去掉控制台宿主层，同时显式核实际程序集和 Runner 所需要的命令。候选用 Windows 上已安装的私有 CoreCLR 原二进制和同一 SMA，不安装另一运行时。预测同样的 AST、原 Native 及 Frame／Budget 能力可用，并实际降低 Runner 的工作集。任何节省须来自同一输入真实常驻四进程的对照。若固定依赖和实际业务所需能力在该宿主上无法验证，或工作集未降到所需余量，就不具备正式接入资格。允许同样预置可信依赖和 SDK 的通用做法可取得等效结果。

度量为真实 runtime、SMA 路径和构建身份、源码及 Native 摘要、当前与生命周期工作集和提交、进程原柄与终态、以及 Get-Service 与 JSON cmdlet 的只读代表性对照。当前只构建公开加载诊断。正式 Runner 仍需同一命令语义、可信映像名和实物来源、原启动协议、令牌、R1–R8 和完整失败路径。既有保护对象、运行时安装与正式计数保持。 [原实测缺口](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_R5_PRECOMPILED_WRITER_RACE_ACTUAL_V1.json>)

## 实测结果

真实宿主加载现有私有 .NET 10.0.14 与同一 PowerShell 7.6.9。SMA MVID 为 3cdcbc79-3cd6-4f39-a354-e3f5c63accfe。冻结 V27、Native、Frame、Budget、JSON 往返和服务只读查询均可用。首次公开尝试未向反射传 Budget 的可选 bool，实际进程失败，原柄退出及两路 EOF 保留；更正为明确 false 后通过。所有测试均未调用 Runner 主流程。 [首次退出](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_R5_HOSTED_RUNNER_SMOKE_ACTUAL_V1.json>) · [真实同源运行时](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_R5_HOSTED_RUNNER_SMOKE_ACTUAL_V2.json>)

使用预编译 Writer 局部的标准 pwsh 四宿主，生命周期工作集峰值合计 288,317,440。改成轻量 Runner，基本格式和命令发现通过的样本为 268,259,328，余 176,128。增加真实 JSON 往返、Get-Service seclogon 后，合计 269,467,648，超原限 1,032,192。服务读取成功，实际状态为 Stopped，未尝试启动或变更。正式 Runner 仍要求 Running。 [基本同窗](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_R5_HOSTED_RUNNER_OVERLAP_ACTUAL_V1.json>) · [实际 cmdlet 对照](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_R5_HOSTED_RUNNER_COMPAT_OVERLAP_ACTUAL_V1.json>)

正式 V41 仍绑定 pwsh.exe、真实原进程映像及引导 ProcessPath。若要采用轻量宿主，必须独立冻结实际加载依赖、运行时和新映像并验证原启动、令牌、双路和失败语义。公开同窗只覆盖观察性对照。 
