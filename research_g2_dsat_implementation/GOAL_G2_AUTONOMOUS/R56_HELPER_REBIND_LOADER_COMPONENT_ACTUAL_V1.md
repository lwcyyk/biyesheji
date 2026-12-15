# R56 helper 接线、源码重绑定与加载探针

H/L 首版直接后继装载 ROOT helper 时未传递组件，真实源码片段的隔离对照分别产生 `TypeError`；[反例](R56_HELPER_BINDING_COMPONENT_V1/diagnostic_actual.json)保留。H/L V2 各增加一次组件传递，[AST 核对](R56_HELPER_BINDING_COMPONENT_V1/ast_actual.json)确认其余语法树保持；[合成进程](R56_HELPER_BINDING_COMPONENT_V1/actual.json)中两个 helper 均使用同一注入组件初始化，未加载 ctypes。

三份[隔离重绑定候选](R56_DIRECT_REBIND_COMPONENT_V1/build_actual.json)指向拟用目录 `D:\G2-CC02-FormalHostCode-V1\G2_R56_DIRECT_SOURCE_V1`，H 中 L/W 摘要与候选原字节一致；[静态对照](R56_DIRECT_REBIND_COMPONENT_V1/ast_actual.json)显示仅发生相应路径与摘要常量变化。该目录在生成时不存在，候选没有发布。直接在新进程运行三份候选均由未绑定门拒绝，[回证](R56_DIRECT_REBIND_COMPONENT_V1/unbound_actual.json)已保存；完整跨进程入口仍需接入。

使用现有受保护 Python 的三个独立[加载探针](R56_DIRECT_LOADER_PROBE_V2/actual.json)分别完成 ROOT、H、L 的候选组件注入和局部初始化；H/L 的合成管道往返通过，三个进程退出 0，均未观察到 ctypes。探针只读其余候选来源并检查读取前后元数据及摘要；这些检查本身尚未证明加载前持续保管或已映射映像与文件同物，探针也没有进入正式 `main`。

三个样本各观察到相同的 17 个映像路径，文件元数据长度合计 `21390408` 字节。若这些具名映像各完整读取一次并各请求一次 EOF，再加入三个探针的显式来源读取及映像查询缓冲请求，[条件小计](R56_DIRECT_LOADER_PROBE_V2/price_actual.json)为 `22091218` 字节，距 32 MiB 余 `11463214` 字节。W 的独立工作、初始化前来源、其余运行时导入、其他源、输出与失败收尾均未纳入；映像物理身份与映射绑定保持 UNKNOWN。

| 文件 | 字节 | SHA-256 |
| --- | ---: | --- |
| [重绑定 ROOT](R56_DIRECT_REBIND_COMPONENT_V1/root_provider.py) | 54747 | `c1f94aa35d99f41a68108e5e50951c8d7d8cde7ccbc2bd449a29e29218680515` |
| [重绑定 H](R56_DIRECT_REBIND_COMPONENT_V1/trusted_h.py) | 61625 | `7580a136c69613d2a8f308cd706b5a17ff86efb48d0f7dececaa51f9f80431dd` |
| [重绑定 L/W](R56_DIRECT_REBIND_COMPONENT_V1/targeted_validator.py) | 78027 | `57c654d2b9112bf3b5cd997ffafbb90c212c83deb07deabde54f95ce0e993b39` |
| [受保护解释器加载探针](R56_DIRECT_LOADER_PROBE_V2/loader_probe.py) | 8719 | `a0b27045fbed7b62da430e77be200f60df66747d07790e84a3333b79a8c2d9ba` |

工作沿用标准 Python 与 Windows 接口，未提出新的研究机制。可信加载、保护发布、跨进程入口、提升角色和 R1–R8 全链仍待证明；先前 88 项封存失败保持 UNKNOWN，未重跑。正式 Native 启动 0 次、剩余 1 次；G2 目标继续 active。
