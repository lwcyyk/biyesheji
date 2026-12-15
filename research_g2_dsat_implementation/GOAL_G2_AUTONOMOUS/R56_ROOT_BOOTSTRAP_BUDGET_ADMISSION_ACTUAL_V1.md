# R56 SDK 启动读取的预算准入顺序

V245 的 ROOT 候选在 manifest 读取后创建 `RootBudget`，随后调用 `Protection` 构造器。构造器先用 `initial_read` 读取 SDK，稍后才把这笔读取差额导入 ROOT 预算；构造器内的其他操作也可能先于差额导入发生。因而，仅有读取完成后的差额检查不足以证明 SDK 正文读取在限额内发出。

对提取的同一函数和 `RootBudget`，使用 64 字节普通临时文件构造对照。令已有 `io=11`，读取请求为 65 字节：

| 条件 | V245 候选 | V2 候选 |
| --- | --- | --- |
| `io` 上限 11，读取额度充足 | 打开、读取 64 字节并关闭；预算尚未导入 | `ROOT_BUDGET`，文件打开 0 次 |
| 读取上限比请求少 1 字节，`io` 充足 | 打开、读取 64 字节并关闭；预算尚未导入 | 查询大小后 `ROOT_BUDGET`，正文读取 0 次，文件关闭 |
| `io=15`、读取额度恰好容纳请求 | — | 读取 64 字节，源码计数和预算均为 `io=15`、请求 186 字节，差额导入为 0 |

前两行是使用真实普通文件及提取函数的局部对照，额度和先前计数均为合成输入，未运行正式 ROOT。独立测试还复用 V245 的十项文件边界和故障注入对照；测试进程退出 0，stdout 与 stderr 原字节已保存。

V2 在 `RootBudget` 建立及前缀费用导入后，将预算绑定到 `initial_read`。后续读取在打开前预记 4 次 I/O，在读取前按同句柄大小加一预记请求字节。ROOT 原有的构造后差额导入保留；成功样例中对应差额为 0，避免重复收费。manifest 初读发生在资源表解析前，继续由原前置上限约束，之后一次性导入 ROOT 预算。

`RootBudget.take` 在发现超限时保留已尝试的预记值；它表示未被准许的保守预留，不代表被拒绝的读取已经发出。SDK 的实际 fstat 元数据、解释器、失败回证及外层监督仍需完整计费。由于 `Protection` 构造发生在 ROOT 主收尾保护范围之前，拒绝后的真实退出、原柄、双流和最终计费仍依赖合格独立入口。

V2 ROOT 为 **58,296 字节**，SHA-256 `9844feabb5b36698d974e91101f1ae6f24a0694903575627ecc53b90490f7ea5`；相对 V245 增加 250 字节。源码差异局限于 `main` 的预算绑定与读取前收费，H、L/W 原字节保持。正式 manifest 的实际长度、独立发行者、初始化前来源连续性和完整 R1–R8／2 MiB／32 MiB 仍待证。正式 Native 上次登记启动 0 次、剩余 1 次；V228、V234 UNKNOWN 保留。

- [V2 候选](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_BOUNDED_INITIAL_READ_CANDIDATE_V2/root_provider.py)
- [对照源码](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_BOUNDED_INITIAL_READ_CANDIDATE_V2/verify_budget_order.py) · [测试结果](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_BOUNDED_INITIAL_READ_CANDIDATE_V2/verify.terminal.json) · [原始 stdout](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_BOUNDED_INITIAL_READ_CANDIDATE_V2/verify.stdout.raw)
