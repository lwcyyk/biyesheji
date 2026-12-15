# R56 提升身份来源门及 ROOT 句柄必要界

以已发布的受保护 Python 和 ROOT V2 源码，非正式提升进程实际构造 `Protection`，固定 ROOT 目录及 8 项来源：ROOT、H、L/W、SDK、Python、Driver、Runner、监督器。各项同柄摘要、所有者、受保护 DACL 和普通识别令牌权限门通过；进程主令牌类型 1、提升值 1、非 AppContainer，映像匹配。进程处于工具 Job 中，本结果不证明正式发行者的独立资格。

第三个独立组件在来源检查前加入与正式路径同数的 **4 个合成远端预留槽**。8 项来源及 3 个目录、1 个普通令牌共持有 **12 个本地柄**，连同预留达到 16。随后以再次固定已知只读文件作为下一次来源打开的替身，实际得到 `ROOT_JOINT_NATIVE_SLOTS`，新增 `CreateFileW` 调用为 0。该组件没有派发进程或远端复制，四个纯本地预留在关闭前释放；已跟踪柄与待确认保留对象均归零。进程由外层原柄确认退出 0；ShellExecute 路径未捕获 stdout／stderr。

按当前 ROOT 成功路径静态计数，以 `N` 表示 `proof.runtime_files` 的实际条目数，并假设固定来源恰为上述 8 项：

| 在 H 创建调用前必须同时计入的具名槽 | 数量 |
| --- | ---: |
| 三个目录、普通令牌、八个固定来源 | 12 |
| 远端目录柄预留 | 4 |
| manifest、入口回证、摘要守卫、资源证明、master、approval | 6 |
| runtime 文件逐项固定 | `N` |
| ROOT Job、摘要写柄／读柄、两路管道 | 7 |
| H 进程和线程返回槽预检 | 2 |
| 必要小计 | **`31 + N`** |

该界适用于出生后摘要分支，按现有代码逐项持有，包含可能与前述固定来源指向同一文件的重复打开。若拟把已发布运行包的 88 个文件全部列入 `runtime_files`，具名必要值为 **119**；实际证书的 `N` 尚未确定，临时打开、并发、失败及系统隐式柄需另计。ROOT 未提供 `handles` 值时源码默认 16，显然不足；H 自身 `host_handles ≤ 16` 是另一角色的限制，不能直接代替 ROOT 的额度。

实际组件在关闭前的 SDK 账为 **220 次 I/O charge、1,009,991 个请求字节、216 次 Win32 charge、177 次时钟 charge**；解释器初始化、外层、完整 runtime 清单、后续收尾及所有失败另计。来源门通过覆盖本次持有窗口，不能证明初始化前连续保管、全部 runtime、正式发行者或完整 R1–R8。正式 Native 启动记录 **0 次、剩余 1 次**；历史 UNKNOWN 保留。

- [合成四槽及下一次打开拒绝回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_ELEVATED_SOURCE_GATE_COMPONENT_V3/actual.json) · [外层原进程终态](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_ELEVATED_SOURCE_GATE_COMPONENT_V3/outer.json)
- [无预留的实际来源对照](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_ELEVATED_SOURCE_GATE_COMPONENT_V1/actual.json) · [四槽来源对照](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_ELEVATED_SOURCE_GATE_COMPONENT_V2/actual.json)
- [当前正式候选的来源及创建顺序](D:/G2-CC02-FormalHostCode-V1/G2_R56_ROOT_SOURCE_V2/root_provider.py:787)
