# 原 28／54 监督器：读取前容量和截止检查

基于 V230 的 R51 摘要重绑定候选，新增独立后继 `run_dsat_poison28_supervisor_r51_bounded_read.py`。`OutputController.drain` 在每次管道正量读取前，计算剩余原文额度及 Witness 正常份额；按实际序号、流名和前缀摘要计算 JSON 固定部分与 Base64 增量，以最多 17 次二分选择可容纳的最大请求。若一字节也无法形成完整帧，在消费管道前拒绝。缓冲分配后、发起读取前再检查原 115 秒截止。原 90／115／120 秒合同与最终回执 115 秒写入门未变。

帧大小计算对两种流、六个序号位置和 14 种正文长度执行了 168 项内存编码对照；样例结果与实际紧凑 JSON 长度一致。其依据是 Base64 和 SHA-256 十六进制均使用无需 JSON 转义的 ASCII，短读的正文及十进制长度不会超过请求值。该对照不是完整异常路径证明。

## 原码与候选的具名内存投影

| 条件 | 原版本 | 候选 |
| --- | --- | --- |
| 管道 2 字节，原文余额 1 | 读取 2 后报 `PIPE_OUTPUT_LIMIT`，持久 0 | 请求并持久 1，管道余 1 |
| 管道 2 字节，单帧上限 269 | 读取 2 后报 `WITNESS_CAP_EXCEEDED` | 读取前拒绝，管道余 2 |
| Peek 期间跨 115 秒 | 仍发起 2 字节读取，随后写入门拒绝 | 下一次读取前截止门拒绝 |
| 读取在截止前发出、返回时跨 115 秒 | 已读未持久、保留 pending | 同样保留 pending，未宣称原文已持久 |
| 管道 7 字节，单帧上限 274 | 读取 7 后容量拒绝 | 请求并持久 6，管道余 1 |

时钟、管道及磁盘在该表中是内存替身。另一独立组件使用固定时钟替身、**实际 Windows 管道、真实 `ReadFile` 和独占见证文件**复核了原文余额、无帧空间及部分帧空间三个场景，确认相同读取量、管道剩余量及可解析见证；文件写、flush、fsync 与关闭均返回，正文和摘要通过读回。管道和文件夹具均为临时研究对象，测试原进程退出 0、双 EOF，四个夹具管道句柄逐项确认关闭。它不证明物理存储持久性或真实调度截止。

## 剩余边界和计费

这次收紧事前预留，读取在检查后或返回时跨越截止仍可能产生已消费而未持久的原文字节；调度抢占也使检查与系统调用之间存在间隔。`drain` 的异常收尾、外部独立保管与最终 EOF 仍须闭合。额度不足拒绝时，剩余管道内容在该时点尚未消费；后续读柄关闭后的内容保全仍为独立责任。

候选 **76,168 字节**，SHA-256 `9d075ce23d211f99c57e1aec6ee867a9692d40aa769ce086b048579c5e622942`，较 V230 后继增长 1,431 字节；非 `drain` AST 保持一致。每次允许正量读取增加一次 QPC 检查，缩小分块可能增加后续读取与帧数；二分序列化所需 CPU、临时内存及失败分支也须纳入 R1–R8 和 2 MiB 联合预算。此处没有将三项夹具费用作为正式上界。候选未作为模块导入或正式运行，R56 及原 28／54 仍未运行。正式 Native 启动 0 次、剩余 1 次；V228 UNKNOWN 保留。

- [独立监督器后继](D:/毕业设计/auth-lifecycle/scripts/run_dsat_poison28_supervisor_r51_bounded_read.py)
- [静态范围及账项](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_R47_BOUNDED_READ_COMPONENT_V1/static_acceptance.json)
- [时限与容量内存投影](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_R47_BOUNDED_READ_COMPONENT_V1/projection_v2.terminal.json)
- [真实管道与见证组件](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_R47_BOUNDED_READ_PIPE_COMPONENT_V1/outer.terminal.json)
- [帧宽样例](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_R47_BOUNDED_READ_COMPONENT_V1/frame_formula.terminal.json)
