# CC02 宿主引导完成后释放原管线

## 可证伪的分离声明

输入取已实际渲染的 V8 固定引导，4,378 字符，以及执行到 Runner 体仍处于活体的同一 SDK 会话。已实测 AddScript 持有完全相同的 CommandText 引用，且运行中仍可读。把两个工作串在同一 Invoke 的强常规做法至少为这个输入多保有 8,756 字节源，当前同时计入已知对象后超 R3 6,483 字节。最强常规分两次使用同一会话，在第一段完整验证后只一次性移交 Runner 字节、原 Native 字节、原管道与对端校验器，释放第一段管线，然后以 SDK 参数 API 调用原 Runner。候选采用此办法，预测已用引导文本在 Runner 执行前无强引用，不需再扩大任何载入窗口。使用同样一次性交接的通用实现可达到同样界。

度量为两次实际 SDK 管线、原加载与新的传递边界、首个引导文本的引用回收、精确 Binder 规范、原管道的可用性及关闭、真实同一组 21 个参数和退出码。任何错输出数量、错类型、重复领取、引导失败或过期均须停在 Runner 调用之前。保持原冻结权限、Probe 来源、Pipe EOF、资源上限和接受的命令形状。此轮夹具只用本地真实 SDK 和公开脚本，未把夹具当四阶段、提升或运行资格。


## 实际 SDK 验收和正式候选重绑

| 构件 | 字节 | SHA-256 |
|---|---:|---|
| CC02_FOUR_PHASE_HOSTED_RUNNER_ENTRY_V9.exe | 653,094 | 4a27894b7e6fa8734f907e1ba2dd6193316503bda60c260db382c363d845080b |
| CC02_FOUR_PHASE_HOSTED_RUNNER_ENTRY_V9.dll | 37,376 | e270b588804552c17417b9c6d19c410ae8dcd7e1a353e30a681e690aae080cbe |
| CC02_FOUR_PHASE_SUPERVISOR_COMPACT_PROBE_CANDIDATE_V2.dll | 123,392 | 7a18e164c85027605a31b9299f8c0cc43139e215b452c0dd9c1fbafd3f2152db |
| CC02_FOUR_PHASE_OUTER_FORMAL_ENTRY_CANDIDATE_V18.dll | 175,616 | 6675015961b0c6d94235ab9453496324ee0a99d301507f9a39722674d589323e |

托管 V8 复编与旧原件逐字节相同，新 V9 精确再编译与测试件相同。原固定 Bootstrap V7 的字节及 SHA 先核，由 V9 渲染 3,118 字符的第一阶段，检查后只交接两个原管道、固定对端验证、Runner 字节和 Native 原件。新宿主用一次性领取，Native 及管道仍由同一次准备所有权管理。原解析器预解析引导，SDK 上层只调用固定短命令。第二管线使用同运行空间和实际参数 API。[编译与源锁](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_SPLIT_BOOT_HOST_CHAIN_BUILD_V1.json>) · [V9 源码](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_HOSTED_RUNNER_FIXED_ENTRY_V9.cs>)

实际 .NET 10.0.14 运行空间中，引导文本弱引用在 Renderer 生命周期类比夹具的第一段释放之后可回收。两个公开 Runner 对照用原 Runner 参数 AST，实际校验 21 个参数、两条原管道读回和关闭、脚本局部状态隔离及退出 0／23。错误 Native 长度分支从引导交接拒绝并关两路，重复领取拒绝。两个较早局部夹具没有并行安排同一调用的读端，管道测试停住；本机按两份原进程身份分别终止，当前证据保留实际负例。调整夹具先开始两个 bounded 读，复核两条路径成功，无正式角色派发。[实际 SDK 管线与关闭](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_HOSTED_RUNNER_SPLIT_BOOT_ACTUAL_V1.json>) · [通过版夹具](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_HOSTED_RUNNER_SPLIT_BOOT_FIXTURE_V3.cs.txt>)

V9／Supervisor V52／外围 V18 联编继续接已发布 V16、Runner V32 和压缩包 V5。当前六项实际验源 36 次、454,488 字节，较 V17 多请求 2,048 字节，次数保持。公开形状正常，五种范围反例拒绝。真实普通 PID 2728 在 Job／映像门以 2 退出，原柄、stdout 和 stderr EOF 均确认，正式 Runner 主流程为 0。[六项实际同柄验源](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_SPLIT_BOOT_HOST_CHAIN_PHYSICAL_ACTUAL_V1.json>) · [实际原进程拒绝](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_SPLIT_BOOT_HOST_CHAIN_DENIAL_ACTUAL_V1.json>)

旧 R3 已计引导同时在场 8,756 字节。新候选活体条件小计重新为 **259,871 字节**，还有 **2,273 字节**给其余未量化具名区域。R3 未封账。R2 条件工作底账仍 882，额外身份、双路、实际加载和最终尾部继续核。R5、R8 及正式当前无 Job 宿主的资格保持待证。正式四阶段 0 次、唯一额度保留。[新差额与旧夹具终态](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_HOSTED_RUNNER_SPLIT_BOOT_JOINT_DELTA_V1.json>)
