# CC02 第二次独立尝试与 R4 共存文件额度申请

当前批准剩余 0 次，决定项 CC02_ATTEMPT2_RUN_AND_R4_FILES_11 待审。此版本采用 V33 与观察器 V9，替换尚未表决的 V32 申请作为后续候选。V1 申请和第一次失败原件分别保留。

研究者的一个 APPROVE 决定同时追加一次完整的 ObserverBefore → Writer → Recovery → ObserverAfter 尝试，并将 R4 具名共存文件上限从 10 提至 11。使用同一组六个已有目录，运行中新目录为 0。失败、超时、部分完成或 UNKNOWN 均消耗新额度，自动重跑为 0。历史已用 1 次保持，批准后累计上限为 2，待用数为 1。

第一次尝试在首阶段前以 STATUS_DLL_NOT_FOUND 失败。后继 Worker 已去除 libwinpthread-1.dll 的动态导入，静态核验当前 Windows 的 14 个 DLL／API Set、133 个实际符号。Receiver 版本 10 使用头中预留字节保存原 Worker PID。V33 将外层实际工作、尾段读次数与请求字节写入原有 24 字节回证头，保留原始流、两路 EOF 和摘要覆盖。当前后继方案完成编译、只读来源验证和纯内存回证检查，四阶段实际结果仍为 NOT_RUN。

| 绑定制品 | 字节 | SHA-256 |
|---|---:|---|
| CC02_FOUR_PHASE_OUTER_FORMAL_ENTRY_CANDIDATE_V33.dll | 181248 | 5f794a10d4409dad7008dd8d05bf3ad252f635fa0d16dcbecb7e2d6a7c8d1db6 |
| CC02_FOUR_PHASE_ADMIN_OBSERVER_V9.dll | 26624 | 008b0c563bbd4885ff458c90973dd780e04bf76b35320c6b368f4c393d4c3eea |
| CC02_FOUR_PHASE_ADMIN_OBSERVER_LOADER_V8.ps1 | 2127 | d7b8f3875af9fd38622242b36792e4d342a3150121afc67f0d938f7e6d200e32 |
| CC02_FOUR_PHASE_HOSTED_RUNNER_ENTRY_V18.exe | 730856 | b049c64e47344e5fc20c3d01dd48c71a8310ea4595cebdaefbddc56c3ad6cec2 |
| CC02_FOUR_PHASE_HOSTED_RUNNER_ENTRY_V18.dll | 38912 | d5534dba3558809d8dc961ae8694b03e0a11844f9c7e101c8552fb61adddbf62 |
| CC02_FOUR_PHASE_SUPERVISOR_STATIC_PTHREAD_A2_V1.dll | 124928 | e2eda3698e48f910334c3811f6a51a8a0a7e992810d4f3f0db0db65d97e4e05c |
| CC02_SYNTHETIC_SLOT_RUNNER_V40.ps1 | 24459 | a8a5374fdc5eb81491e9c1686299d5bc2006388cdb3100cd33034a5bdcfe24a8 |
| CC02_RUNNER_V33_NATIVE.dll | 54784 | 29961c76618429ec78f5edc89b6cfca06e3d5a6292def3db8cc8e4d9991e1563 |
| CC02_SYNTHETIC_SLOT_QUALIFICATION_PROBE_V17.ps1 | 51005 | 729f2ad7768fb6be744bd634abc97ed9cac71b924bfc0f5e373c196aa189ad42 |

| 度量 | 候选源码上界 | 对应上限 |
|---|---:|---:|
| R2 工作／收尾／合计调用 | 928／144／1072 | 928／144／1072 |
| R2 工作请求字节 | 2,791,552 | 3,670,016 |
| R2 收尾请求字节 | 298,226 | 524,288 |
| R3 具名数据容量 | 392,913 | 393,216 |
| R3 具名句柄／流 | 48 | 48 |
| R4 具名共存实物 | 11 | 10，申请提高到 11 |
| R6 工作／收尾写入 | 174,786／129,687 | 393,216／131,072 |
| R7 共存内容 | 487,944 | 524,288 |

R2 修正了原终态行少计的扩展封存尾读，同时取消 Probe 收尾阶段中不对应任何明示读请求的字节预留。外层映像增加的 1,024 字节已由原管理员读取硬限覆盖，创建前 R3 窗口为 255,300 字节。调用上界保持原值，历史四次节省没有重复扣减。成功资源拼接与源码证明参见 CC02_FOUR_PHASE_V33_RESOURCE_RECONCILIATION_V1.md 和 CC02_FOUR_PHASE_V33_SUCCESS_RESOURCE_JOIN_V1.md。

共存数包括新 Master、新观察回证、四份阶段证据叶、暂存到发布的同 ID 合成样本、合成 claim、受保护 Probe、历史 Master 和历史观察回证。新 Master 为 verifier\after.attempt2.json，新独立回证为 CC02_FOUR_PHASE_ADMIN_OBSERVER_ACTUAL_V2.bin。两个历史原件继续原位保留。R5 四个正式角色两项峰值各 256 MiB，现有管理员观察窗口独立，新增应用 I/O 计入统一账。工作 120 秒、尾段 30 秒、总计 150 秒。

真实批准后，形成绑定本文件摘要及完整来源的派发包。使用前再核活体管理员与普通桌面的身份和原生 Job 状态、已保护 Probe、Windows 运行时来源、首次失败原件及新尝试叶的实际状态。任一门缺证时，等待对应回证。候选仍仅用于固定合成数据，不授予正式 Policy／Approval 读取、测试账户变更、Grant 签发或部署权限。

可回复 APPROVE、REJECT、REQUEST_REVISION 或 UNDECIDED。请用本 V2 文件的 SHA-256 绑定决定。
