# R62 外层与固定解释器的时钟域交付

本轮确认，把当前外层 CPython 的 `time.monotonic()` 数值直接交给 R62，会在实测来源对照下推迟内部截止。两者在同一台 Windows 上运行、时钟均单调，这两点仍不足以核定相同起点。此结论限定于本轮实际采样与固定解释器的既有时钟记录。正式监督者、Policy/Approval 原件及目标启动均未启用。 [上一轮审批时序](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_EPOCH_APPROVAL_DEPENDENCY.md)

## 1. 来源与本机只读取样

| 样本 | 单调时钟实现 | 证据 |
|---|---|---|
| 当前证据进程 CPython **3.14.0** | 实测 `QueryPerformanceCounter()`，报告分辨率 100 ns | 对该进程查询实际 clock info，并做 12 次配对取样。 |
| 原固定解释器的普通只读样本 | 实测 `GetTickCount64()`，报告分辨率 15.625 ms | 已封存的独立普通诊断同时记录该样本。当前复核固定解释器 `python.exe` 完整 SHA，仍与冻版 `50f885251e42eb8cd1fbf5d4fbcc01efdbe8b9f4d4379e16664d4d0f3d4a9869` 相同。 |

实际对照在当前进程按“外层单调计数 → Windows `GetTickCount64` → 外层单调计数”顺序采样。没有启动固定解释器中的目标 P。对 12 条样本，外层数值减该 API 报告的 tick 折合纳秒，观测区间总体落在 **20.5109 至 35.1102 ms**，全为正。这里只比较各 API 当次**报告的量值**，未用量值去估计未知的真实时钟误差，也未把它当作生产可能偏差的界。 [原固定解释器的实际测量及来源](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G2_FINITE_WAIT_DEADLINE_BOUNDARY.json) · [Windows tick 的实际单位](https://learn.microsoft.com/en-us/windows/win32/api/sysinfoapi/nf-sysinfoapi-gettickcount64)

用外层前后值给每次比较建立区间。第 4 个样本为 `[20.5109, 20.5153] ms`，第 9 个为 `[35.1060, 35.1102] ms`。两区间不相交，因而没有一个常量能把这组已报告的数值全部精确对齐。该结果与 tick 的量化相符。它既不要求两个硬件计时器有不同的物理开机事件，也不支持用一次测量差值去填未来的精确起点字段。

## 2. 同一截止点的实际比较

R62 的 Meter 用它本进程的 `time.monotonic()`，以 `now < start + bound` 判定。对每一组配对样本，把 Windows tick 在冻结工作比较中作为目标域起点，并将“当前时刻”**合成**为该起点加 20 秒。把实际采样的外层 QPC 起点直接替换进去再比较。 
   
- 正确目标域起点在 12 项中均于等号处拒绝。
- 换入外层数值后，12 项在完全相同的合成当前时刻均通过。

测试只执行原 Meter 的纯比较，把时钟用合成当前值替换，未启动流程、创建 Job、读取或生成任何实际 Policy/Approval。这说明两域即便差值只有几十毫秒，也会改变所要求的严格半开边界。它未测量实际执行在第 20 秒时的系统调度、退出或 I/O 行为。 [原冻结时间比较](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:350)

## 3. 可交付给 R62 的真实起点

优先继续核定使用与目标相同、且实际来源被证明的解释器和时钟实现，从经准入的外层直接采该域，再由独立权源将最终 Policy 原字节与这次采样绑定。原 R56 与 R62 都对其运行环境检查固定解释器，并使用各自进程的 `time.monotonic()`。当前 3.14 证据进程只供本轮只读验证，不能推断旧 R56 已使用错误时钟。 [R56 解释器和时钟入口](D:/毕业设计/auth-lifecycle/scripts/run_r53_local_main_host.py:240) · [R62 固定解释器](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:225)

如果正式外层采用不同运行时，还有“在外层明确取得目标所用的真实计时 API 量值，再按照冻结的单位与精度送给 P”的工程路径。这需要证明目标实际运行采用该时钟、外层与目标同一可信域及同一个实际起点，并具备获准的转换和原文批准。外层的独立截止可由其经过审定的计时器保留自己的采样与余量；不传递另一个时钟的绝对起点来驱动 R62 的内部窗口。真实开始值、具体工作预算、至进程实际终结和证据关闭的覆盖仍须分别证实。 
   
本轮把两种实际时钟输出及 R62 的 20 秒比较对应起来，确认了源签发必须绑定的条件。下一项核定正式会采用哪一个真实已批准的外层、运行时及时间来源，并将其与实际阶段审批相连。没有修改工程源码、签发 Grant、读取真实原件或启动目标测试。
