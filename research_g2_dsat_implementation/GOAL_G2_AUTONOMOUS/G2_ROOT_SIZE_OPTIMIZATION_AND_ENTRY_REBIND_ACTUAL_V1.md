# V194：Root 体积优化与 Entry 摘要重绑

对 V193 的同一 Root31 源码和包含文件，使用既有 MSVC `/O1` 体积优化构建隔离候选；原构建使用 `/O2`。Root 文件由 265,216 降至 **239,104 字节**，PE 映像范围由 1,441,792 变为 1,417,216。候选 SHA-256 为 `5112ba14ec51793aeb1ab03f807db1ecb0c7f2b4cb02266e11a72873c91308d8`。

同一报告渲染夹具分别以 `/O2` 和 `/O1` 编译，五组宽字段样本输出逐字节一致；优化后 Root 缺参请求仍拒绝。三个进程均取得原柄终态和双路 EOF。该对照覆盖报告样本与缺参路径，完整来源接管、异常、重入和实际 Windows 运行语义仍需验证。

Entry 隔离候选已重绑上述 Root 的实际长度和摘要，仍使用 Root31、Entry v4 和既有 S35 的候选路径。发行版为 244,736 字节，SHA-256 `8adc80880806ed23d63fc233af45e3ca7647c170d6fad39e7a02e622c4e63430`；诊断和发行版均严格编译，准入、分配自检及拒绝对照通过。Root／Entry 的资格门保持关闭，候选尚未发布。

按 V171 的单次完整 Root 正文及 EOF 条件，将旧 Root30 的 255,488 字节替换为 239,104 字节，可少请求 **16,384 字节**。在其他费用和旧账归属完全不变的条件下，原 Root 分项余量 1,395 增至 **17,779 字节**，旧全局余量 4,733 增至 **21,117 字节**。两项包含同一笔节省，不能相加；新增发行者、真实清单、错误收尾及其他来源仍待同账核定。

本次没有改动 32 MiB 来源总限、2 MiB 总预算或 107,520 字节 Root 报告预留。V191 的报告容量缺口、真实保护 ACL、发行者权源和全 R1–R8 仍待证；新摘要、来源证书和物理 File ID 均需重新绑定。正式 Native 启动 0 次、剩余 1 次。

- [Root 优化构建](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ROOT_SIZE_OPTIMIZATION_COMPONENT_V1/builds.json)与[样本对照](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ROOT_SIZE_OPTIMIZATION_COMPONENT_V1/verify.terminal.json)。
- [Entry 重绑构建](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ENTRY_ROOT_S_O1_BINDING_CANDIDATE_V1/builds.json)与[自检回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ENTRY_ROOT_S_O1_BINDING_CANDIDATE_V1/verify.terminal.json)。
