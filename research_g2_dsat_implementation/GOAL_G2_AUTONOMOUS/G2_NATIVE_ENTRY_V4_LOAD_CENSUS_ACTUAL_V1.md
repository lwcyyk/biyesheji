# 冻结 V4 映像清单与来源费用缺口

普通工作区观察器先用原柄核验 260,608 字节的冻结 V4，然后以 Win32 加载事件观察同一原进程从创建到退出。每个系统 DLL 的事件文件柄均提供规范路径、卷号、File ID 和长度，并与持有到终态的文件柄核对为同物。按原柄完整散列每个观测对象，V4 自身复用创建前的散列。此路径记录 Windows 装载事件，覆盖工作区 V4 到映像资格拒绝的观察窗。

| 实测记录 | 结果 |
| --- | --- |
| 原 V4 进程 | PID 15748，出生 134404398276649929，退出 134404398276933893，退出码 2 |
| 加载事件 | V4 自身与 8 个系统 DLL，15 个事件，卸载 0 |
| V4 实际拒绝 | `ENTRY_EXPECTED_PROTECTED_IMAGE`，Root 创建和恢复均为 0 |
| stdout／stderr | 680／0 字节，均由同物原件读回并核对 EOF |
| 正文及 EOF 请求 | 映像 11,528,745 字节，双路 682 字节，共 11,529,427 字节 |
| 观察器 | 正常退出 0，工作／收尾选定调用 155／151，峰值／末态已知柄 13／0 |

7 个系统 DLL 与 Origin15 的 S22 原回证在规范路径、卷／File ID、长度和 SHA-256 上一致，正文加 EOF 为 11,135,623 字节。`kernel.appcore.dll` 在这份 S22 目录中缺席。其物理键及摘要与较早的 G4 准备运行时观测一致，正文为 132,512 字节，含 EOF 为 132,513 字节。当前正式 Draft V13 的 S 来源引用和 Root 提供体引用均缺此项。历史观测支持同物核对，实际原件连续保管与当次计费归属仍需建立。

按 V110 条件账，余量为 110,011 字节。若 7 件已匹配对象可以在同一次尝试内由合格持有人承接，且 `kernel.appcore.dll` 需要新增一次完整读，条件小计为 33,576,934 字节，距 32 MiB **差 22,502 字节**。这是一项待核的费用缺口，正式实际超额仍为 UNKNOWN。本次观察窗未见 `apphelp.dll`，Root19 与 S22 的既有证据仍保留该项，整链费用暂未扣减。

受保护宿主自然加载、映像从最早受信阶段到终态的连续保管、共享正文核证权源和全部角色费用仍待验证。正式 Native、原 R56 和原 28／54 均启动 0 次，Native 余 1 次。

- [固定 V4 加载观察源码](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_NATIVE_ENTRY_V4_LOAD_CENSUS_COMPONENT_V1.c)
- [同物与原进程回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_NATIVE_ENTRY_V4_LOAD_CENSUS_BUILD_V1/acceptance.json)
- [Origin15 正文回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ORIGIN_COMPONENT_V15_S/supervisor_receipt.json)
- [早期 G4 同物观察](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_PREPARED_RUNTIME_IMPORTS_AND_PE.json)
