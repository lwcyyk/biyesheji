# R62 首失败分支的默认 CPython 终端费用

用固定 CPython 3.12.14 对 42 个单故障和两组组合关闭故障渲染了同一组冻结尾部。**最贵的本地前缀与最长 stderr 在不同分支。** 同分支合计与分别取最大值相加，在这个具名样例中差 **3,856 字节**。这项结论给外层 G/H 的资源账补了实际渲染值和可复核的副本计量方式。原故障全集、外层权限、源锁和完整预算继续待证。 [上一轮七阶段真实源码投影](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_TAIL_FIRST_FAILURE_PREFIX_BUDGET.md)

## 取值边界

普通进程使用 R56/R62 固定解释器 SHA-256 `50f885251e42eb8cd1fbf5d4fbcc01efdbe8b9f4d4379e16664d4d0f3d4a9869` 和 `-I -S -B -X utf8`。从 R62 封存字节提取 `Evidence`、`main` 与控制器 `local_ok` 之后的原语句，在同一具名上下文模拟真已开的七个内存流与一个已确认的前段锁。捕获 `main` 实际建立的 `BaseExceptionGroup`，由该解释器的原 `sys.__excepthook__` 写到 UTF-8、`backslashreplace`、CRLF 的内存文本流。输出含普通 traceback、合成替身的帧与原 G2 非敏感文本。它不包含真实 Windows 文件关闭或真实项目进程的完整栈。没有调用实际目标入口、写正式产物、申请 Job 或读取真实原件。 [固定解释器与参数](D:/毕业设计/research_g2_dsat_implementation/2026-11-17_r56/R56_COMMAND_AND_MASTER_TEMPLATE.json) · [原尾部的异常组生成](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1323)

所用输入跟上一轮尾部一致。`raw_out` 为 64 字节，`raw_err` 为 7 字节，IO 日志另记 64 字节原读回。本地七阶段正文完整时为 **4,570 字节**。42 个单故障用同一个阶段依次在 cap、write、短写、flush、fsync、close 落故障。两组组合分别为 STOP 同步出错加七次关闭拒绝，以及 Ownership 的写入、它自己的关闭及两个余件关闭的组合。这些状态均由内存替身返回。 [原已写和关闭字段](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:427) · [原源级回退封包](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1330) · [44 条测量和复现命令](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_R62_POST_STOP_STDERR_BRANCH_COST.json)

## 各分支的合计

表中每行均对该阶段六个单故障的同次组合取最大。`b` 为 P 已收费前缀，`a` 为同次物理正文已见量，`L` 为该次 stderr 实测字节。外侧直接保留单对象时，具名 R6 为 `b+L`；经管道发送后另写一份原文，在 R59 同时计输运与文件的口径下为 `b+2L`。R7 的同一留存形状计 `a+L`。三列为截取阶段费用，不含前置固定量、外层另写的计量见证、同步／最终退出或临时复制。 [R59 的原 R6/R7 单位](D:/毕业设计/research_g2_dsat_implementation/2026-11-17_r59/R59_EIGHT_RESOURCE_COST_AND_APPROVAL.json) · [原直接管道与文件对照](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_EXTERNAL_CAPTURE_AND_R47_BASELINE.md)

| 首个故障阶段 | stderr 最大量 | 直接保留 R6 | 管道再写 R6 | 共存 R7 |
|---|---:|---:|---:|---:|
| STOP／Witness | 1,860 | 2,574 | 4,434 | 2,574 |
| `stdout.raw` | 1,940 | 2,718 | 4,658 | 2,718 |
| `stderr.raw` | 1,962 | 2,747 | 4,709 | 2,747 |
| 进程与 Job 身份 | 1,993 | 3,528 | 5,521 | 3,528 |
| Ownership | 2,033 | 4,494 | 6,527 | 4,494 |
| Exit/Cleanup | 1,906 | 5,162 | 7,068 | 5,162 |
| Receipt | 1,883 | 6,453 | 8,336 | 6,453 |

42 个单故障中，各行的四个最大量都由该阶段的关闭失败样例达到。这个结果限定于固定错误消息、固定栈和例定的 64／7／64 数据量。加入两组组合故障后，同一次合计如下。

| 组合故障 | `b` 已收费 | `a` 留存 | `L` stderr | 直接保留 R6 | 管道再写 R6 | 共存 R7 |
|---|---:|---:|---:|---:|---:|---:|
| STOP 同步和七个剩余关闭拒绝 | 714 | 714 | 5,786 | 6,500 | 12,286 | 6,500 |
| Ownership 写入、自己关闭和两个余件关闭拒绝 | 2,461 | 1,535 | 3,747 | 6,208 | 9,955 | 5,282 |

44 个分支中，独立取最大时得到 `b_max=4,570`、`L_max=5,786`。第一项来自 Receipt，第二项来自 STOP 同步及七关闭。若把这两个不同分支直接合计，得到直接留存的 10,356，较真实具名最大 6,500 多 **3,856**。同样的差适用于这个具名管道组合或共存账。完整证明应对每个实际可达首故障分支独立带入 (b,a,L) 后取最大。多预留可以是工程上的保守选择，但不能把它解释为已证无法适配。 [旧同分支先付量](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_TAIL_FIRST_FAILURE_PREFIX_BUDGET.md)

## 重复原字节与外层真实收费

在 Receipt `fsync` 失败固定形状中，相同退出结构的 stderr 实得 **1,743** 字节。只增加 `raw_out` 的 32 个字节，stderr 实得 **1,807**；若相同的 32 字节同时加入 raw 与 IO 明细的原始读回，则实得 **1,871**。十进制字段保持原位宽，实际差为 **64** 和 **128**。因此在完整渲染、十六进制词元稳定的具名分支中，每份原正文按 (2n) 计，raw 以及 IO 中都保留时须分开支持两份实际表示。一份已保存的 `OWNERSHIP_LEDGER` 不会抵消外层 stderr 的第二次真实传输／写入。实际未知返回、emergency 以及其他错误载荷须按各自是否带原文和实际栈另计。 [原 raw 与 IO 进入同一异常对象](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1323) · [旧直接原文与外层费用](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_EXTERNAL_CAPTURE_AND_R47_BASELINE.md)

直接以原 stderr 对象留存该组最大 **5,786** 字节，再一次同物全文加哨兵回读的具名显式 R2 请求为 **5,787** 字节；实际先经管道读取并另写末端对象时，若后续仍需那次同物回读，至少另付实际管道得到的 **5,786** 字节读请求，再计 EOF、短读、元数据与身份检查。授权若还要求持久化读取见证、另存临时原件或备用证据，依实际对象分别支付。无同一保留根、对象身份、最后真实退出和同步观察时，只能把已取得字节和未确认事实单列。管道观察者的可见字符串上限不能替代生产者的写入支配。 [既有独立原对象留存](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_W_STDERR_OBJECT_FINALIZATION_AND_CAPACITY.md)

`R62_POST_STOP_STDERR_BRANCH_PRICES_VERIFIED_FOR_FIXED_PROJECTION`。下一项在实际许可域内绑定各类原异常路径和已付 raw／IO 前缀，确定其最大真实渲染和外部终止费用。此前若另有 765,099 字节的晚 Receipt 样例，仍只按它自己具名轨迹取证。完整 B–H 和 2 MiB 资格没有因本轮小样例闭合。工程源码和权限未修改，正式 G2、Native 与 CC02 恢复实际次数为零。 [旧较大晚 Receipt 条件账](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_SINGLE_COPY_R6_R7_BUDGET.json)
