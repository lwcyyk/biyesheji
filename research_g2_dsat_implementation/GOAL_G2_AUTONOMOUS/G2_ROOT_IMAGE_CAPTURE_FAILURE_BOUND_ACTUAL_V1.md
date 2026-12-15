# V196：Root 映像路径失败回证与条件宽度

Root31 先收集映像路径，后在提供者核对中限制每条路径的 JSON 宽度。针对尚未核完的映像清单，内存夹具把 16 条路径均构造成 511 个 UTF-16 单元的宽角点；在 V195 其余宽字段条件、704 条 trace、160 个槽和 18 条同物状态行下，编码器条件上界为 **171,204 字节**。这组路径及调用组合的真实可达性仍为 UNKNOWN。

同一原缓冲的 1,536 行角点触发 262,144 字节报告缓冲溢出并退出 2；该失败输出保留。独立扩容到 524,288 字节的纯内存测量夹具完整编码该构造样本，样本 263,341 字节、条件上界 267,236 字节。扩容仅用于测量，正式源码和预算均未改变。

隔离后继把已有的 200 字节路径宽度条件移至收集时检查：已完成列表中的每条路径先过该条件；失败项另留路径状态、已观察的身份元数据及 **完整 512 单元 UTF-16 缓冲的 Hex**。接口未返回、返回长度与缓冲不一致或截断时保留 UNKNOWN；完整缓冲仍记录。对文件关闭失败时已经取得的身份元数据单列为已知。此候选会提前拒绝宽路径，尚未接入正式 Root。

六组纯内存对照通过：短路径、超宽路径、无返回但缓冲留有部分内容、无终止符的截断、已知元数据和长度不一致。最长状态字符串、完整缓冲 Hex、一个宽失败路径与原晚期宽字段同时取保守角点，直接调用后继编码器：

| 条件 trace 行数 | 句柄槽 | 条件上界 |
| ---: | ---: | ---: |
| 704 | 41 | 117,588 |
| 704 | 64 | 120,164 |
| 704 | 160 | 130,916 |
| 999 | 160 | 164,960 |
| 1,536 | 160 | 226,948 |

这些数字沿用 V195 的标签、状态行及其他字段假设；夹具保守地同时填入 16 条已完成路径和一个失败路径，未声称该组合可达。704／160 条件下，131,072 字节候选只余 **156 字节**；125,952 字节候选仍差 4,964。实际 trace 行数尚未限制或证明为 704，全链报告与 2 MiB 分配继续待证。路径保存会增加栈和报告费用，必须随最终构建重新计入。

本轮没有执行实际映像枚举、修改保护副本或扩大预算。正式 Native 启动 0 次、剩余 1 次。

- [原缓冲宽路径对照与失败](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ROOT_UNVERIFIED_IMAGE_WIDTH_COMPONENT_V1/result.json)，SHA-256 `28eebd363e8d368365dd637b35d87e5b6847086c38e5bb19139e062b8db52684`。
- [扩容测量夹具](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ROOT_UNVERIFIED_IMAGE_UNBOUNDED_COMPONENT_V1/result.json)，SHA-256 `049f4e4a56e8630f5a044945644f865adf97eca43b85a66a7cfa2a835d1f9414`。
- [隔离后继源码](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ROOT_CAPTURE_PATH_BOUND_COMPONENT_V3/root_capture_bound_diagnostic.c)，SHA-256 `b5fb8e9a9626587f506e66b059f86a16a7b6378d5726356ad5e72677ea01055f`。
- [路径状态对照](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ROOT_CAPTURE_PATH_BOUND_COMPONENT_V3/path_verify.result.json)与[宽度结果](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ROOT_CAPTURE_PATH_BOUND_COMPONENT_V3/result.json)。
