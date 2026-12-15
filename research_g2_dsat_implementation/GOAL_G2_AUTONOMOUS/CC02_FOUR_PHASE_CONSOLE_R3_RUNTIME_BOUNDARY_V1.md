# CC02 现有控制台、执行入口与三进程资格

## 当前执行入口

用 PEReader 只读检查。受保护 V2 为 39,936 字节，具有 CLR 入口，标记 100663384。V30 联编候选为 76,800 字节，CLR 入口标记为 0，只提供 `RunFromWire` 等内部接口。现有管理员窗口的冻结预检只运行受保护 V2 的 preflight。成功只能证明该窗口此次对 V2 的实际子创建、终止和两路读取能力。V30 的可执行承载、正式控制通道、持久主件保管和联合范围仍须分别有证据。两份组件此次均未加载或执行。 [当前 V30 内部入口](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_SUPERVISOR_ENTRY_V30.cs:208>) · [现有 V2 预检](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_EXISTING_CONSOLE_PREFLIGHT_V1.md:22>)

## 并存下界与原柄责任

取四阶段中任一 Probe 创建时刻及其到达真终态前的窗口。Runner 尚在 `Native.Launch` 中等待该 Probe。Supervisor 尚在 `RunCreated` 中接纳并查验阶段、等待 Runner 的终态与两条管道 EOF。负责独立原柄的外围尚未取得 Supervisor 的终态，此时仍须保持原进程和两路读端。若所选控制台运行项目外围，它承担启动器与独立取证职责，是否预先打开不改变其在该窗口中的活体计数。于是当前布置至少同时包含外围、Supervisor、Runner、一个 Probe，共 4 个，原 R3 含启动器上限为 3。 [Runner 活动阶段](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RUNNER_V23_NATIVE.cs.txt:1276>) · [Supervisor 内层终态约束](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_SUPERVISOR_V18.ps1:627>) · [原 R3 上限](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_WINDOWS_HOST_QUALIFICATION_DECISION_BUNDLE_V2.md:41>)

将外围终态责任交给已计的 Runner 或某一 Probe，会形成等待环。Supervisor 需要该角色先终止，受让者又需保有原对象直到 Supervisor 终止。由 Supervisor 自证会触发独立进程守卫。简单关闭或离开原控制台也不能证明原句柄为后续见证者所持。可按原合同独立计量的现有系统基础设施另需提供实际授权来源、真实创建原引用、连续保管和自身成本。当前回证中没有这样的承接者。 [外围独立进程守卫](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_OUTER_TERMINAL_WITNESS_V5.cs.txt:64>) · [原始创建句柄约束](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_OUTER_MASTER_TRANSFER_V4.cs.txt:40>)

## 现场与下一步

在 2026-11-24 21:04:17 +08:00 同一控制台 PID 61200 仍活，创建 FILETIME 为 `134399776050623241`。此次只读观察的工作集为 105,562,112 字节。历史三个进程的被动样本最大为 204,025,856 字节，相对 256 MiB 限额余 64,409,600 字节。跨时点直接相加会超 41,152,512 字节，此算式仅说明不能把旧样本余量直接视为足够。它没有测量四进程同时峰值，也不裁决 R5 失败。即使今后改变 R3，仍需同次实际拓扑的 R5 数据及 R1–R8 合账。 [既有三进程样本](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_R5_SPLIT_HOST_RESIDENCY_V1.json>)

同一管理员窗口的预检派发和回证仍未落盘。保持原限，优先取得其 V2 只读回证，同时正式流程继续等待具备原柄和双流保管能力且符合三进程上限的宿主。既有控制台直接担当第四个项目角色的图，按现合同拒绝。现场出现合格系统承接者才继续冻结 V30 入口。若要采用四个项目角色，须先明确更改并存上限的范围，另做实际拓扑预算和资格。实际四阶段、凭据读取和保护写入均为 0，唯一正式额度保留。
