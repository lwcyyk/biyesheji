# R56 直接令牌查询的句柄计费修正

复核发现，进程查询首版保存了临时令牌的原始柄与返回帧，却未向 R56 `Bridge` 的存活句柄账登记该柄。该缺口影响首版的完整句柄峰值结论；已记录的 88 个来源柄及一个识别令牌同时保管事实保持有效。首版没有提供临时查询令牌的完整计费证明。

V2 在令牌打开返回后登记临时句柄，确认关闭后释放账目；登记失败时保留原始柄与 `HOLD_UNKNOWN`，关闭结果不明时禁止自动重试。[同柄 SDK 对照](R56_DIRECT_PROCESS_FACADE_COMPONENT_V2/compare_actual.json)与[无 ctypes 对照](R56_DIRECT_PROCESS_FACADE_COMPONENT_V2/actual.json)通过。[实际 Bridge 准入对照](R56_DIRECT_PROCESS_FACADE_COMPONENT_V2/handle_guard_actual.json)显示：额度已满时预准入在派发前拒绝；仅在合成夹具中刻意绕过预准入后，已返回的令牌柄被保留为 UNKNOWN，并经一次明确的夹具处置关闭。

[组合小样本](R56_DIRECT_SDK_COMPONENT_V4/actual.json)在 3 个已跟踪柄并存时查询令牌，临时峰值增加到 4，查询结束后回到原值，最终柄数为 0。该对照使用文件组件首版，尚不能证明帧压缩后继与令牌计费后继的完整联合行为。

一次新的 88 项组合对照在外层封存时发生文件名冲突：`communicate` 已返回，但捕获内容未落盘，工作进程的退出码与结果无法恢复，因此[该次结果为 UNKNOWN](R56_DIRECT_SDK_COMPONENT_V4/attempt88_outer_failure.json)，未自动重跑。此前 V3 的 88 项来源实测及其原始回证保持原样；V4 小样本和句柄准入对照提供独立证据。

| 文件 | 字节 | SHA-256 |
| --- | ---: | --- |
| [令牌查询后继](R56_DIRECT_PROCESS_FACADE_COMPONENT_V2/process_facade.py) | 7263 | `56a1993721e5798059665d956266b1686e19e6e3572050a13c9728224519a479` |
| [句柄准入回证](R56_DIRECT_PROCESS_FACADE_COMPONENT_V2/handle_guard_actual.json) | 537 | `c21c63c46460cc21df6746c149861fdfd3c7fcc694ecceff1f58bab1ee9bc031` |
| [组合小样本回证](R56_DIRECT_SDK_COMPONENT_V4/actual.json) | 2256 | `e9b100fcc0c4d44ebacf2f78e0e47dd718f70341288e4c8a2d1d1d4f135b4466` |
| [88 项封存失败记录](R56_DIRECT_SDK_COMPONENT_V4/attempt88_outer_failure.json) | 755 | `f8e82b1b5e6c66646c67ae9449f96fa509a6d2dc5726898b31c887b815cea978` |

提升角色、可信加载、其他帧和事件的内存上界以及 R1–R8 联合预算仍待证明。本次沿用标准句柄登记与关闭接口，未提出新的研究机制。正式 Native 启动 0 次、剩余 1 次；G2 目标继续 active。
