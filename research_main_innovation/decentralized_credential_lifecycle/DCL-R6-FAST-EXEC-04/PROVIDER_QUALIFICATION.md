# FAST-EXEC-04 外部监督资格

2026-11-18，Asia/Shanghai。裁决 **`EXPLORATORY_PROVIDER_QUALIFICATION_FAILED`**。首个阻断是**本轮尚无已获授权的 Ubuntu 管理执行者**。任务书允许已获准的管理方操作，并要求当前执行者缺少这项授权时停止特权操作。会话中可用的模型执行许可来自 FAST-EXEC-03。它覆盖外部资格通过后的两个探索实例。 [任务授权原文](C:/Users/a1887/.codex/attachments/bb2e44bc-a8ed-4cd6-bf12-dca8a4435822/已粘贴的文本.txt) · [上轮审批边界](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-03/NEXT_ACTION.md)

## 现场证据

只读探查使用 `wsl.exe --distribution Ubuntu-24.04 --user dcl-r6 --exec /bin/sh -s`。实查 UID 为 999，组为 `dcl-r6`，当前位于 `/init.scope`。PID 1 为 systemd 255，系统管理器状态为 `degraded`。系统已挂载 cgroup v2，并列出 CPU、内存和 PID 控制器。这些是当前平台观测。针对模型进程的实际强制能力仍待验收，也未创建临时 unit 或 scope。 [原始双流与完整探查命令](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-04/evidence/ADMIN_PREFLIGHT.json)

`/run` 的所有者为 `0:0`，权限为 0755，探查账号无写权限。Provider 目录和 `provider.json` 均返回 `ENOENT`，探查退出码 1 来自 `stat`。当前无 Provider 原文、发布记录或摘要，也无可供核验的发布保护与运行绑定。 [原始双流](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-04/evidence/ADMIN_PREFLIGHT.json)

## 冻结入口实际消费的 Provider 字段

源码按以下十四个键读取 `provider.json`。其中的常量表示入口要求，本报告没有生成可被入口读取的 Provider。 [冻结入口](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-02/src/exploratory_entry.py:142) · [函数读取字段的 AST 记录](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-04/evidence/SOURCE_LOCK_AND_ENTRY_FIELDS.json)

| 字段 | 冻结检查 |
| --- | --- |
| `schema`、`status`、`scope` | 分别为 `FAST02-EXTERNAL-QUALIFICATION/1`、`QUALIFIED_FOR_EXPLORATORY`、`EXPLORATORY_NOT_FORMAL_ONLY_QUALIFIED` |
| `evidence_sha256`、`boot_id` | 分别匹配 `qualification_evidence.json` 原字节 SHA-256、现场内核 boot ID |
| `enforcer`、`kill_mode` | `systemd-cgroup-v2-rlimit-private-tmpfs`、`control-group` |
| `external_wait_and_export`、`no_retry`、`one_shot_root_launch_registry`、`readonly_history` | 均须为 JSON 布尔值 true |
| `runtime_max_usec`、`timeout_stop_usec`、`kill_signal` | 正整数且最高 60,000,000 微秒、0、`SIGKILL` |

入口以 UID 0 所有、禁止组和其他用户写入、逐级拒绝符号链接作为发布路径的信任条件；文件须为大小受限的常规文件。发布后由非特权模型用户核验读取和权限即可。文件保护与证据摘要给出来源及字节绑定，证据内容中的监督能力由管理方实测并复核。 [文件读取与权限检查](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-02/src/exploratory_entry.py:73) · [外部验收要求](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-02/NEXT_TWO_SMOKE_AUTHORIZATION.md)

## 启动、资源与回收责任

管理方负责将单次 worker 作为 PID 1 管理的非 root 进程启动，并在模型进入前完成绑定。冻结入口还读取 root 发布的 `execution_authorization.json`、用户执行授权原文和每个 run 的 `admission.json`。它核对实际 argv、模式、PID、UID、start ticks、boot ID、cgroup 路径与设备/inode、输入和源码摘要、私有工作目录及启动后最多 60 秒的期限。PID 1 负责所属 unit 的停止和进程回收，管理方负责核验终态、剩余成员和原件导出。 [进程身份与期限检查](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-02/src/exploratory_entry.py:155) · [外层责任](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-02/evidence/FUTURE_EXTERNAL_BINDING_REQUEST.json)

入口实时检查 cgroup 的内存、CPU 和 PID/线程事实、RLIMIT、权限状态、只读挂载、私有 tmpfs 与 stdout/stderr 文件描述符。外部验收仍须用 T1–T7 证明这些设置对实际负载生效，同时取得超额事件、退出和清理证据。本轮没有运行冻结入口。 [内核与工作区检查](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-02/src/exploratory_entry.py:172)

| 验收项 | 当前结果 |
| --- | --- |
| T1 正常退出、T2 外部超时 | `NOT_RUN`，未取得退出码或外部终止证据 |
| T3 内存超额、T4 进程树 | `NOT_RUN`，实际内存强制与子进程清理待验 |
| T5 双流及输出限额 | `NOT_RUN`，有界落盘待验 |
| T6 失败后禁止后续执行、T7 配置与退出证据 | `NOT_RUN`，未建立试验 unit 或现场退出见证 |

本轮停在管理员授权门。合格 Provider 发布数和模型启动数均为 0。 [唯一下一项行动](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-04/NEXT_ACTION.md)
