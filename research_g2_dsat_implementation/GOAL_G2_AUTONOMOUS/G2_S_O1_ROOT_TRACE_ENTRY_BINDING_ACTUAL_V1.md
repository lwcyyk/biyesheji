# V198：S 体积优化与 Root trace 候选重绑

以同一 S35 源码使用既有 MSVC `/O1` 构建，文件由 302,080 减至 **263,168 字节**，SHA-256 `76a25a6b3152aed0a960e5db3ed7cadaaa3203647f730c214576635de9f45749`。S 自检、计量自检和缺参拒绝通过；同一报告内存样本在 `/O1` 与 `/O2` 下的 7,230 字节输出逐字节一致。该对照不覆盖全部路径或实际内存峰值。

基于 V197 的路径失败回证和报告前 trace 预留，Root 隔离候选重绑 S 的新摘要；Entry 隔离候选随后重绑 Root 的长度与摘要。固定路径依赖保持 S35→Root31→Entry v4，发行者和正式继续门保持关闭。Root／Entry 的组件自检及缺参拒绝通过，候选均未发布。

| 候选 | 文件长度 | SHA-256 | PE 映像范围 |
| --- | ---: | --- | ---: |
| S35 `/O1` | 263,168 | `76a25a6b3152aed0a960e5db3ed7cadaaa3203647f730c214576635de9f45749` | 1,437,696 |
| Root31 `/O1` 后继 | 240,640 | `053565d3d172bfe0e0d86baaccfaf4f2422bddf2e60fabcc0b66e06198dc1f95` | 1,417,216 |
| Entry 发行候选 | 244,736 | `5149266610f44d0989e0d866a35234f5f53ee7315b5dc6917541c5cd5c3a826e` | 1,449,984 |

在旧条件账各包含一次完整 Root30 和 S34 映像读及 EOF、其余费用和归属不变时，新 Root 比 255,488 字节少 14,848，S 比 302,080 字节少 38,912，Entry 长度不变；合计少请求 **53,760 字节**。按同一条件替换，V170 的 32 MiB 全局余量 4,733 增至 **58,493 字节**。Root 独立分项只计 Root 的节省，V171 的 1,395 增至 **16,243 字节**；两种余量不能相加。

若旧全局账还已覆盖一份 107,520 字节 Root 报告的完整读回，而后续将其替换为 131,072 字节并且只读一次，该条件余量再减 23,552 至 **34,941 字节**。该报告份额尚未实施；实际清单、发行者、额外读回和故障费用未统一。映像读取的节省不自动抵销 2 MiB 写入或共存预算。正式 Native 启动 0 次、剩余 1 次。

- [S 编译与样本对照](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_S_SIZE_OPTIMIZATION_COMPONENT_V1/verify.terminal.json)，SHA-256 `ecb8f128e57ef9ab9d9c1326c110116e99a070866300c0c835ed69b8f735e8b5`。
- [三方摘要重绑](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_S_O1_ROOT_TRACE_ENTRY_BINDING_V1/builds.json)，SHA-256 `1d50ba837d84c1da8bc67fab4384e9edccac7dff771df7b3ec17e1f80e6ee092`。
- [Root／Entry 自检回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_S_O1_ROOT_TRACE_ENTRY_BINDING_V1/verify.terminal.json)。
