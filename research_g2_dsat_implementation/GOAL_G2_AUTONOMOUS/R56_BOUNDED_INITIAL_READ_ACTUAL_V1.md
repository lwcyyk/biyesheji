# R56 启动文件的按实际长度有界读取

在 V244 的未发布 ROOT 后继上，`initial_read` 使用同一个已打开文件句柄先查询长度，再请求该长度加一字节。长度超过调用方原上限时在正文读取前拒绝；返回长度与查询长度不同时拒绝。原 manifest 2 MiB 上限、完整原字节 SHA-256 校验、后续来源 pin 及 SDK 固定长度／摘要检查保留。此改动适用于现有两个调用：manifest 与固定 SDK。

读取前按 open、fstat、read、close 预记 4 次源码计数；失败使部分操作未发出时仍保守保留预记。正文请求在查询大小后、发起读取前计入。fstat 的系统实现、元数据缓冲、解释器开销、事件序列化和失败收尾须单独纳入联合账。按大小读取及哈希本身不证明文件在整个加载窗口受保护；实际发行者及初始化前来源连续性继续待证。

## 独立本地夹具

对从候选源码提取的同一 `initial_read`，普通临时文件覆盖空文件、64、4,096、187,148 和 2,097,152 字节，均按实际大小加一请求并逐字节返回。2,097,153 字节在正文读取前拒绝。用注入的查询大小模拟文件增长和缩短，两者均以 `ROOT_INITIAL_SIZE_CHANGED` 拒绝；这两项属于对 fstat 返回的故障注入，不宣称观察到真实并发修改。另核前置预算不足和 fstat 失败；临时文件均已删除。独立测试进程退出 0，stdout 原字节与 stderr 已保存。测试使用无敏感内容的合成文件，未运行正式 ROOT、H、L/W 或 Native。

在出生后摘要模式且两个文件读取成功的条件下，令实际 manifest 长度为 `n`（`0 ≤ n ≤ 2,097,152`），三项具名预记为：

| 分项 | 请求字节 | 源码计数 |
| --- | ---: | ---: |
| 摘要前缀 | 121 | 7 |
| manifest | `n + 1` | 4 |
| SDK，固定 187,148 字节 | 187,149 | 4 |
| 合计 | **`187,271 + n`** | **15** |

相对 V242 三项计费 `2,284,423` 字节，条件性请求差额为 **`2,097,152 − n` 字节**，同时增加两次源码计数。`n=64` 的合成样例为 187,335 字节，少 2,097,088 字节；`n=2,097,152` 时无请求字节节省。正式 manifest 仍待实际形成，不能把样例差额作为正式预算余额；其余来源、metadata、保护、终止和回证仍须逐项合并且避免重复计费。

ROOT 候选为 **58,046 字节**，SHA-256 `f65f53027045dad5bc13dd7e60766315dee10b14413573f8c77debe254fbf368`，比 V4 增长 453 字节。H、L/W 原字节保持，遮蔽 `initial_read` 后整份 ROOT AST 一致。候选未发布，完整 R1–R8、B–H、2 MiB／32 MiB、构造异常的外层保管及发行者资格仍未闭合。正式 Native 上次登记启动 0 次、剩余 1 次；V228、V234 的 UNKNOWN 保留。

- [候选 ROOT](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_BOUNDED_INITIAL_READ_CANDIDATE_V1/root_provider.py)
- [对照源码](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_BOUNDED_INITIAL_READ_CANDIDATE_V1/verify_initial_read.py) · [测试结果](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_BOUNDED_INITIAL_READ_CANDIDATE_V1/verify.terminal.json)
