# R56 V9 持源 W 工作负载的首次来源缺口

一次新的非正式 W 本地替身对照在第一个变体 `R52-MF-T01/BASE` 的来源快照处停止：实际观察到 `_compression`、`bz2`、`_bz2`、`lzma`、`_lzma`、`shutil` 六个来源未在该次保管清单中。前置 17 项映像同物比较返回 0，随后子进程输出 `AssertionError`，整组工作负载保持 **UNKNOWN／未完成**，没有自动重跑。八份已产生的合成文件及其同柄长度、身份和 SHA-256 已登记。[失败现场与文件清单](R56_DIRECT_V9_WORKLOAD_GAP_V1/analysis_actual.json) · [原始输出](R56_DIRECT_V9_HELD_WORKLOAD_V1/W.stdout.raw) · [原始错误](R56_DIRECT_V9_HELD_WORKLOAD_V1/W.stderr.raw)

外层保管进程退出 0，内部结果为 `UNKNOWN_OR_FAIL`；跟踪活体柄、保留对象和文件待处理项均为 0。旧监督器在异常路径没有把 W 的原始 PID、退出码和逐项来源身份写入最终 JSON，末态来源复核也未完成，因此这些字段保持 UNKNOWN，不能从外层退出码推定 W 退出码。[原回证](R56_DIRECT_V9_HELD_WORKLOAD_V1/actual.json)

随后一次独立、只读的六来源回读确认当前对象与既有发布摘要和 File ID 一致，六个句柄同窗持有、受保护 DACL 及普通令牌权限检查通过，末态后跟踪柄归零；该次账为 121 次、406481 请求读取字节。[六来源回读](R56_DIRECT_V9_WORKLOAD_GAP_V1/six_source_actual.json)发生在工作负载停止之后，不能补作停止时的同窗证明。

六个文件共 **344123 字节**，其中 `_bz2.pyd` 和 `_lzma.pyd` 共 **257120 字节**。源码静态检查显示，Driver 的参数定义可进入 `argparse` 格式化器，后者导入 `shutil`，再由 `shutil` 及压缩模块引入这组六个来源；这是静态可能路径，当前回证未记录逐层导入调用栈。两份扩展的[静态 PE 导入表](R56_DIRECT_V9_WORKLOAD_GAP_V1/analysis_actual.json)已保存，后续仍须核实际映像及全部动态依赖。

仅在把六个正文及各一次 EOF 请求加到上一轮 25078805 字节局部账的条件下，算术小计为 **25422934 字节**，距 32 MiB 余 **8131498 字节**。六来源元数据、两份扩展的节与映像比较、两份夹具输入、实际工作、管道及失败收尾均未包含，正式适配仍为 UNKNOWN。静态后续集合为 19 个候选映像、76 个附加来源；具名跟踪柄投影 134，其他柄及全局并存费用另计。[差额计划](R56_DIRECT_V9_WORKLOAD_GAP_V1/gap_plan_actual.json)

已形成[监督器源码草案](R56_DIRECT_V9_WORKLOAD_GAP_V1/supervisor_candidate.py.txt)，使子进程出生、通信终态和原柄关闭信息在异常路径也进入结果；三项合成 AST 对照通过。草案未执行，外层崩溃持久化与真实句柄故障仍待验证。[草案对照](R56_DIRECT_V9_WORKLOAD_GAP_V1/supervisor_audit_actual.json)

该次 W 对照及更早的 88 项封存 UNKNOWN 均保留，未重跑。正式 Native 启动 0 次、剩余 1 次，R56 14／20 及原 28／54 尚未完成正式验收。上述来源枚举和监督记录属于标准工程修复，未提出新的研究机制；G2 继续 active。
