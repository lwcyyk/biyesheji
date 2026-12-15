# 入口调用记录保留与后继版本绑定

V6 的最终摘要输出工作和收尾总数，没有输出计量器中逐次调用的 `C.trace`。两组构造记录分别代表一次 `ResumeThread` 和一次 `GetProcessTimes`，各有一个工作调用并保留相同摘要计数。V6 为两组生成完全相同的 650 字节摘要。该对照说明摘要本身无法区分逐次操作，完整正式路径的可达性未由这两组合成值证明。

V7 候选复用工程中的 JSON 调用记录编码器，在入口摘要中附上每条记录的 11 个字段，以及入口新增 Win32 操作的名称映射。现有摘要字段保留。V7 按计划中的工作与收尾调用总数预留 `8192 + 153 × 行数` 字节，并为消费标记另留 640 字节。预留差 1 字节时准入拒绝，达到要求时接受。输出本身及其后终态仍须由独立收集器观察。

| 验收项 | 结果 |
| --- | --- |
| V6 两组合成调用记录 | 相同摘要，无法从摘要区分 |
| V7 同样两组 | 输出不同，调用序号、阶段、请求量与返回值保留 |
| 17 个入口扩展操作名称 | 全部列入映射 |
| 1,536 行及极宽摘要字段 | 实际输出加最宽启动前缀 238,124 字节，小于预留的 243,200 字节 |
| 1,000 行分配 | stdout 预留 161,192 字节，消费标记预留 640 字节 |

首版合成对照把 32 字节请求量放在等待调用上，无法对应生产接口的实际调用形状。复核版改用 `GetProcessTimes` 与 `ResumeThread`，并保留两个版本的原输出。两个对照均是内存构造。

为保存 V118 的已发布副本，后继候选采用独立文件名。S30 固定 Root26 路径，Root26 固定 S30 摘要及 Entry8 路径，Entry8 固定 Root26 摘要。三者严格编译通过。S30 的源和计量自检、Root26 的缺句柄拒绝、Entry8 的计划和分配自检及未保护映像拒绝均通过。候选尚未发布或执行完整受保护链。

| 候选 | 长度 | SHA-256 |
| --- | ---: | --- |
| Entry8 发布构建 | 231,424 | `3140a8afb005bfd910818dcf9bf3267abd3c911a7c75548578837d73c059909b` |
| Root26 | 251,392 | `b9d44d40d82f0581e15f9eae3889b5ae7d0ed6dd521e6469222bc177070e2501` |
| S30 | 292,864 | `4c187b970764c0ee005d7f73fbbe96c600c8a7607a1a1e63a7590f58701b93f0` |

V117 的 3,127 字节条件余量只覆盖 V6 短摘要及双路 EOF，不能作为完整调用记录已计费的依据。在其余条件不变、入口二进制增加 1,536 字节、按 1,000 行保守预留 stdout 和两路 EOF 的例子中，R2 上界比 32 MiB 多 157,039 字节。该数字是保守预留证明缺口，实际正式用量仍为 UNKNOWN。B–H、来源全期、传输收尾及全局 2 MiB 证据适配继续待证。

正式 Native、原 R56 和原 28／54 回归均启动 0 次，Native 剩余 1 次。G2 保持 active。

- [V6 与 V7 调用记录对照](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ENTRY_V7_TRACE_RETENTION_BUILD_V3/comparison.json)
- [Entry8、Root26、S30 构建与验收](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_NATIVE_S30_ROOT26_ENTRY8_BUILD_V1/acceptance.json)
- [R2 条件预留缺口](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_NATIVE_S30_ROOT26_ENTRY8_BUILD_V1/trace-r2-conditional-gap.json)
