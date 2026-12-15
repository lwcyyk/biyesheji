# FAST-EXEC-05 管理员与监督验收结果

2026-11-18，Asia/Shanghai。**裁决 `EXPLORATORY_RESOURCE_QUALIFICATION_FAILED`。** 管理员授权和身份已核实，首次实际 T1 运行在挂载隔离检查失败。冻结入口要求工作 tmpfs 之外的所有可见挂载均为只读，T1 worker 的 `/proc/self/mountinfo` 仍显示 21 条工作区外的 `rw` 记录。该记录说明挂载标志未达约定，未测试该账号对每个路径的实际写权限。 [T1 原始证据](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-05/evidence/T1_ACTUAL_EXECUTION.json) · [冻结检查](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-02/src/exploratory_entry.py:197)

## 管理授权与现场身份

本轮用户明确授予 Ubuntu-24.04 一次临时 root 管理权限和两次有条件探索实验权限。经 Windows 当前用户的 WSL2 注册以及来宾身份检查，管理探查实见 `Ubuntu-24.04`、Ubuntu 24.04、UID 0，模型账号 `dcl-r6` 为 UID 999。唯一失败的系统单元是 `mnt-e.mount`，导致管理器为 `degraded`。本轮专用测试单元实际获得 PID 1 启动、退出状态和回收证据。此次隔离失败来自测试单元内的挂载属性。 [授权原文](C:/Users/a1887/.codex/attachments/6e79f501-f951-4c64-9620-913806d9113b/已粘贴的文本.txt) · [管理员身份与系统探查](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-05/evidence/ROOT_ENVIRONMENT.json)

我最初在前置探查后加了跨会话 boot ID 比较。WSL 在两次探查间切换启动代次，比较以 42 退出，发生在创建临时对象和启动 T1 之前。随后将身份和 boot ID 检查放入执行 T1 的同一会话，首次且唯一一次实际 T1 绑定 `dd66b4ab-7d78-4799-aa4c-d12382868ed1`。 [启动前比较原件](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-05/evidence/T1_SYSTEMD_PROBE.json) · [实际 T1 命令、返回与原始双流](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-05/evidence/T1_ACTUAL_EXECUTION.json)

## 首次 T1 的实测结果

| 项目 | 现场证据 |
| --- | --- |
| unit 与 worker | `dcl-fast05-t1.service`，Invocation ID `d6ef10e95c2c4506bc925975c9e89a25`，PID 665，PPID 1，UID 999 |
| cgroup | `/system.slice/dcl-fast05-t1.service`，device 25、inode 5124，`pids.max=1`，只观察到 PID/线程 665 |
| 内存与 CPU | `memory.max=536870912`，swap 上限 0、`memory.oom.group=1`，`cpu.max=100000 100000`，burst 0 |
| RLIMIT | AS 512 MiB、CPU 60 秒、FD 32、单文件 8 MiB、NPROC 1、CORE 0，软硬限额相同 |
| 权限与输出 | 非特权、NoNewPrivs、有效及允许 capability 为空。两个原始流 FD 绑定到专用 tmpfs 内原文件，tmpfs 为 32 MiB、64 inode |
| 首个失败 | unit 启动命令设置了 `ProtectSystem=strict`、`ProtectControlGroups=yes` 和 `ReadOnlyPaths=/`，worker 仍看到 `/dev`、`/proc`、`/run`、`/home` 等工作区外的 `rw` 挂载，另含 unit 的 `memory.pressure` 子挂载。九项现场检查中仅 `only_workspace_writable=false` |
| 退出与资源 | systemd 报 `Result=exit-code`、`code=exited/status=21`、服务墙钟 30 ms、CPU 25 ms、内存峰值显示 1.5M、swap 峰值 0B。数值仅属于无模型 T1 |
| 清理 | 退出后 cgroup 路径已消失。临时 tmpfs 卸载与目录清理返回 0。同 boot 的后续只读核验显示 unit `not-found`、cgroup 及管理目录缺失、工作区未挂载 |

配置读回与正常范围观测支持该测试确实处于专用控制组中。内存超额、墙钟终止、子进程和输出超额强制能力仍待负向验收。 [systemd 原始输出、worker 读回与命令](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-05/evidence/T1_ACTUAL_EXECUTION.json) · [同启动代次清理证据](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-05/evidence/CLEANUP_READBACK.json)

| 验收项 | 状态 |
| --- | --- |
| T1 非 root 正常退出与清理 | **FAIL**，隔离检查退出 21，退出与清理证据已取得 |
| T2 墙钟终止、T3 内存超额、T4 进程树回收 | `NOT_RUN` |
| T5 原始流及容量超额、T6 失败后禁止再运行、T7 完整证据链 | `NOT_RUN`，上述 T1 原始证据已单独保全 |

合格 Provider、资格凭据、执行授权记录及 worker admission 发布数均为 0。此次未进入冻结模型入口，也未取得任意故障下的停止时延证据，`STOP_LATENCY_UNRESOLVED` 保持。 [实验状态](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-05/TWO_SMOKE_RESULTS.md)
