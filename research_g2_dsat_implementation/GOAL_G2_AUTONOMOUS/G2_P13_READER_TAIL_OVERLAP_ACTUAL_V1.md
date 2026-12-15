# P13 reader 异常与尾部组合对照

沿用已保存的 H 原始 stderr 前缀，在内存中调用当前 P13 的原 `Bus.reader`、`Native.bytes_read`、Evidence／controller 尾部和固定 CPython 3.12 原始异常呈现。完整 P13 入口、真实 Native 和 Job 均未运行；合成前缀与实际 Windows 调度能否同次出现仍待证。

## 一致性修正

首版夹具把已出现的 `bus.emergency` 与 `CLEANUP_CONFIRMED=true` 同时注入，得到的 0 返回值属于不一致的合成状态，不作为 P13 可成功的证据。P13 原 `cleanup` 明确要求 `not bus.emergency` 才能确认清理。后继夹具据此把该字段设为 false，并将 `main` 的实际返回值作为进程退出码；原夹具与结果保留。V2 生成器曾在写入源码前因断言停止，未启动辅助进程；V3 完成修正，V4 进一步保存回执内容。

## 当前版本的具名样本

| 样本 | 结果 | P 物化文件合计 | P 原始 stderr |
| --- | --- | ---: | ---: |
| V8 候选上限，无额外尾故障 | 原 `main` 返回 1，回执 `local_OS_observations_ok=false` | 808,161 | 0 |
| 宽 artifact 上限，Receipt fsync／close 组合故障 | 原异常组退出 1，Receipt 协议状态 UNKNOWN | 808,161 | 398,459 |

两行均包含 264,400 字节 `OWNERSHIP_LEDGER.json`、387,241 字节 witness、74,021 字节 stdout 原始文件和 16,384 字节 stderr 原始文件。reader 的 4,096 字节拒收块完整保留在 emergency 的 Hex 中；它与已保存的 16,384 字节前缀可重构原 20,480 字节。两条输出的来源视图均为 READY。两进程各自的原柄终态、双 EOF 和关闭已保存。V4 另行记录了 false 的清理与回执字段。

两条具名内存行的写／flush／fsync／close 发出序列相同；后者使用更宽 artifact 上限来观察失败原文，不能直接作为应用 V8 额度后的真实故障运行。`808161 + 398459 = 1206620` 只计该行 P 内存物化文件与其进程 stderr；协议、S、Root、Entry、外围及系统费用仍须单列。完整故障域、真实管道接收和同次可达性继续 UNKNOWN。

## 对份额回收的限制

在 V213 的条件分配缺口 53,007 字节上，若乐观地把 ownership 候选从 294,912 降到本次样本 264,400、P 外部 stderr 从 409,600 降到本次样本 398,459，并把 witness／EXIT 分别降至既有特定时钟／BOOL 故障域的条件界 392,495／27,134，算术上合计释放 48,008 字节，仍差 **4,999 字节**。这些样本和条件界尚未覆盖全部失败族；它们不能作为可安全应用的上限，也没有被写入正式配置。旧 P12 的 264,506／398,699 样本继续单独保留，不能直接替换为 P13 的全域界。

实际发行者、完整 R1–R8 和 B–H 联合账仍待完成。正式 Native 启动 0 次、剩余 1 次，G2 未完成。

- [一致状态的两条组合回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_P13_READER_TAIL_OVERLAP_COMPONENT_V3/terminal.json)。
- [回执字段确认](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_P13_READER_TAIL_OVERLAP_COMPONENT_V4/terminal.json)。
- [V4 夹具源码](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_P13_READER_TAIL_OVERLAP_COMPONENT_V4/memory_fixture_v4.py)，SHA-256 `e0cb31b4598ec9a7688a1c2bcda7631598c70bf2a6083e3c76b641ed6bae417e`。
