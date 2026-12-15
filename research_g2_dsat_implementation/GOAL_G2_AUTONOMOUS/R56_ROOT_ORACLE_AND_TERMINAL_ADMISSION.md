# R56 定向回归的外部观察、失败输出与读取预算

冻结的 R56/R55 收集器只在部分路径尝试读到管道终点。R56 的 L 非零退出分支可留下已经进入管道的尾字节，R55 的末次读取会在 20 秒工作截止处拒绝。两者均已在原函数的内存投影中复现。H 和 L 关闭自己的读端后，ROOT 只能核验现存前缀。当前整体证据等级为 `STATICALLY_VERIFIED`，实际 ROOT/H/L/W 验收为 `NOT_RUN`。 [R56 批次和 Oracle 输入](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_14X20_ORACLE_AND_RETAINED_OUTPUT_AUDIT.md) · [R57 原 ROOT 停止合同](D:/毕业设计/research_g2_dsat_implementation/2026-11-17_r57/R57_STOP_AND_EXIT_PROOF.json)

## R56 收尾丢失前缀后的尾字节

H 的 `monitor` 每轮各 drain 一次，单路最多请求 4,096 字节。随后它确认 L 退出并读取 O 的活跃数。L 退出非零时，`collect_actual` 的入口在最终 drain 前拒绝。`reap_and_close` 查询 O 并关闭读端，其 `NATIVE_CLEANUP_CONFIRMED` 仍可为真。H 最后把此前累积的前缀写入 raw 文件。此路径记录 `ERROR` 和 `INCOMPLETE`，真实风险是缺少失败原文及其缺口的字节级证据。 [R56 原监控与非零退出门](D:/毕业设计/auth-lifecycle/scripts/run_r53_local_main_host.py:794) · [R56 原回收和 raw 写入](D:/毕业设计/auth-lifecycle/scripts/run_r53_local_main_host.py:851)

从冻结源提取 `monitor`、`observe_exit`、`collect_actual`、`reap_and_close` 和 `Native.drain`，以普通内存替身分别给 L 的 stderr 提供 `a` 重复 4,096 次和相同串再加 `b`。两条轨迹中 L 均报告退出码 1，O 均为 `active=0,total=2`。两次均在 `collect_actual` 报 `LAUNCHER_OR_WORKER_EXIT_UNCONFIRMED`，保留 4,096 字节 stderr，并确认原生清理。关闭读端时未取字节分别为 0 和 1。两次均未进入文件回读。由此，当前观察投影无法判定 raw 文件是否完整。尾字节在模型中已经排队，反例无须假设出现额外进程、外来管道写入或终结后写入。这里证明源码在给定管道状态下的行为，实际 L 产生该具体串以及 Windows 真正执行该轨迹均未测。 [上行管道创建与继承白名单](D:/毕业设计/auth-lifecycle/scripts/run_r53_local_main_host.py:691) · [现有关闭与健康检查顺序](D:/毕业设计/auth-lifecycle/scripts/run_r53_local_main_host.py:777)

## R55 的终点读取落在工作门内

L 在正常轮询后尝试两个 W 输出读端的最终 drain，调用 R55 `Native.drain` 时沿用默认 `cleanup=False`，其 `PeekNamedPipe` 和 `ReadFile` 都通过 `Native.call` 的工作门。提取原调用后将相对时钟设为 20.001 秒，25 秒文件读取时段仍有效，首次 `PeekNamedPipe` 调用前即收到 `LOCAL_WORK_DEADLINE`，Win32 执行次数为 0。失败进入 `launcher_cleanup`，该函数确认退出并关闭持有句柄，不继续读管道。W 可以先在轮询中被确认为已退出，L 随后才按下一次时钟进入末次读取。由此，R55 文档中的 25 秒文件采集点不能为 W 这两个管道的 20–25 秒收集窗口背书。 [R55 工作、读取和硬截止](D:/毕业设计/auth-lifecycle/tests/test_r51_driver_main_fault_contract.py:383) · [R55 原 Native 调度门](D:/毕业设计/auth-lifecycle/tests/test_r51_driver_main_fault_contract.py:501) · [R55 原尾部与失败路径](D:/毕业设计/auth-lifecycle/tests/test_r51_driver_main_fault_contract.py:1361)

H 和 L 两个版本的 `drain` 都把成功 Peek 的零可用量和 Win32 109 映射为同一布尔值。独立见证应逐个流区分 `EOF_OBSERVED`、已取得的字节前缀、读端关闭与 `UNKNOWN`。取得一个可靠 EOF 的条件是经过绑定的读端返回明确的管道终点，或有同等的外部证据证明所有写端及待完成写均已结清且缓冲已清空。Job 中的进程退出与活跃数只覆盖进程状态。 [H 的 drain](D:/毕业设计/auth-lifecycle/scripts/run_r53_local_main_host.py:665) · [L 的 drain](D:/毕业设计/auth-lifecycle/tests/test_r51_driver_main_fault_contract.py:566)

## 条件费用与真实观察接口

| 观察层 | 必须同次绑定的事实 | 当前可用的证据 |
|---|---|---|
| ROOT→H | H 的出生进程柄、源与时钟、祖先 Job、独立退出和最后 Receipt 的文件身份及持久化时点，另计 H 自身 stdout 和 stderr | R57 的角色合同。实际 ROOT provider、真实票据和尾部待证 |
| H→L | L 的出生进程与 O 归属，L 的两个原管道端点，逐路实际读取、关尾和退出 | H 的持有轨迹只到读端关闭。失败分支可丢尾字节 |
| L→W | W 的实际出生、I 的验证、恢复前绑定、两个原管道的逐路读出/终结、变体见证与实际退出 | L 的原文件与本地结果提供已确认部分。20 秒后管道采集会拒绝 |
| ROOT 下的独立 Oracle | 在可证明身份连续的输出命名空间中，读取 76 个变体文件、控制流见证、资源账与实际状态。将文件内容与受信返回及持久化前缀分别核对 | 文件集合及局部费用已核。纸面读取计划缺实际端点、物理来源及资源承诺 |

ROOT 取得 H 自身两个标准输出流，并不会因此取得 H→L 与 L→W 的四个读端。若复用 H/L 现有收集器，须让受信的原读者在关闭前保全原字节和端点状态，再把证据导出给 ROOT。若另设读取者，须从出生建立明确的端点所有权和单一原始读序列，避免两个读者各取一部分。同时预留 STOP 后终点读取窗口及相应资源。真实结束和时间窗口无法证实时，已有前缀继续保全并登记 `INCOMPLETE` 或 `UNKNOWN`。 [H 创建并关闭端点](D:/毕业设计/auth-lifecycle/scripts/run_r53_local_main_host.py:691) · [L 创建并关闭端点](D:/毕业设计/auth-lifecycle/tests/test_r51_driver_main_fault_contract.py:1239) · [H 原 Receipt 的外部尾部责任](D:/毕业设计/auth-lifecycle/scripts/run_r53_local_main_host.py:954)

- **已有文件回读。** H 原四份读回、两份独立见证和 76 个变体文件的明示读请求计划共 723,026 字节。若拟定 H 的两个 raw 文件 cap 各 65,536，R55 的两个 raw 原 cap 同为 65,536，将四个文件各加一轮 cap 加哨兵读，再加 262,148，得到 **985,174**。这项费用对应四份 raw 已被保留且可核物理身份时的回读。ROOT 的 H 外层两路、Receipt、目录、句柄身份、短读处理及其它读写另计。四份既有 raw 文件可原地绑定并读取，额外持久副本需另计容量。 [R55 的 suite caps](D:/毕业设计/auth-lifecycle/tests/test_r51_driver_main_fault_contract.py:48) · [H 的实际可配置 raw cap](D:/毕业设计/auth-lifecycle/scripts/run_r53_local_main_host.py:356)
- **四条内部输出流的最后一轮。** 对每路明确上限 17 次 Peek 和 17 次、每次至多 4,096 字节的数据请求，四路最多 136 次原生调用和 **278,528** 字节数据请求。若已独立证实写端全部结清、每路剩余量≤65,536 且每次读完整返回，则每路至多 16 次数据读加 17 次 Peek，四路共 132 次调用。合计规划数 **1,263,702** 字节只涵盖上述文件回读和这一独立设定的末轮数据请求，排除常规轮询、脚本来源、ROOT 外层输出及全域失败开支。发生短读、多轮或截止拒绝时按已发请求结算。获得完整 EOF 的可用性不由调用数上界推出。 [R56 原最终 17 次循环](D:/毕业设计/auth-lifecycle/scripts/run_r53_local_main_host.py:818) · [R55 原最终 17 次循环](D:/毕业设计/auth-lifecycle/tests/test_r51_driver_main_fault_contract.py:1373)
- **预算口径。** R56 `bounded_read` 请求 `min(maximum+1,remaining)`，在 close 返回后才给 `read_bytes` 加返回长度。内存测得 cap 4,096、返回 7 字节时请求为 4,097，正常 close 后记 7，close 拒绝时记 0。原计数可作为特定返回字节的有条件证据。按请求计费须在实际调用前留存请求并记录已发尝试，即使随后关闭失败也应保留费用。上述 R2 计划无法从原计数或最终文件长度直接推回。 [冻结 `bounded_read`](D:/毕业设计/auth-lifecycle/scripts/run_r53_local_main_host.py:151)

## 准入裁决

`R56_R55_TERMINAL_AND_REQUEST_ACCOUNT_GAPS_VERIFIED_STATICALLY`。目前可以冻结的下一项技术责任，是为既有 ROOT→H→L→W 固定每个原读端的唯一所有者、两层失败后读到终点的时钟门、请求先记账和最终见证，并把该窗口与独立 Oracle 的 76 文件合入同次来源与资源评审。完整 2 MiB 与八类共享费用仍待联合证明。正式角色、原生资格和运行具体授权仍须达到活动合同的条件，继续记录 `NOT_RUN`。本轮仅从封存源提取函数作内存验证，真实 Win32 调用、工程源码修改和运行目标进程均为 0。 [用户冻结的 R56 后续门](D:/毕业设计/research_g2_dsat_implementation/2026-11-17_r56/R56_NEXT_AUTHORIZATION_REQUEST.json)
