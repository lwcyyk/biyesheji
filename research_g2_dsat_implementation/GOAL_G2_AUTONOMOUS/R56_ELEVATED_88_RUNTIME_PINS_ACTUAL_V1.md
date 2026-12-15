# R56 提升进程的 88 项运行时同窗固定

在非正式提升组件中，实际 `Protection` 先固定 8 项已发布来源，再逐项固定已发布运行包的 **88 个文件**。每项使用当前源码的同柄全文散列、EOF、末态身份、所有者、受保护 DACL 和普通识别令牌权限门；所有柄同时持有。另将 6 个已受保护文件的重复柄作为尚未生成的 manifest、入口回证、摘要守卫、资源证明、master 和 approval 的**槽位替身**。

此时实际 SDK 跟踪的本地柄为 **106**，加 4 个没有实际远端派发的合成预留为 **110**。在同一进程调用现有联合柄门检查后续 9 槽：限制 118 时返回 `ROOT_JOINT_NATIVE_SLOTS`，限制 119 时接受。测试没有创建 Job、H 进程、正式消费记录或远端副本。4 个纯测试预留在关闭前释放，全部 106 个已跟踪柄关闭，待确认保留对象为 0。

实际组件的 SDK 账为 **2,225 次 I/O charge、12,050,113 个请求字节、2,221 次 Win32 charge、1,806 次时钟 charge**。这包括对 88 文件及 6 个替身的具名读取；六个替身内容和正式记录不同，不能把此读量直接作为正式成功或失败路径的完整上界。解释器初始化、测试输入、外层监督、真正的 9 个后续槽、输出和关尾另计。完整 SDK 事件已单独封存。

该样本与 V263 的 `31 + N` 具名必要界相符：在 `N=88` 且 6 个替身各占一槽时，后续 9 槽使条件界为 **119**。119 仅对该句柄形状通过即时算术门，并非对正式 ROOT 完整资源的批准或充分证明；真实 manifest、证书、入口、运行时加载闭包及失败分支仍待形成。外层原进程柄确认测试进程退出 0 并关闭；ShellExecute 未捕获 stdout／stderr。

此组件未运行正式 ROOT、H/L/W 或 Native。初始化前来源连续性、合格发行者、R1–R8 和 2 MiB／32 MiB 联合账继续待证；正式 Native 启动记录 **0 次、剩余 1 次**。

- [88 项与槽位对照回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_ELEVATED_RUNTIME_PIN_COMPONENT_V1/actual.json) · [完整 SDK 事件](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_ELEVATED_RUNTIME_PIN_COMPONENT_V1/sdk_events.json)
- [外层原进程终态](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_ELEVATED_RUNTIME_PIN_COMPONENT_V1/outer.json) · [组件源码](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_ELEVATED_RUNTIME_PIN_COMPONENT_V1/probe.py)
