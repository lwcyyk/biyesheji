# FAST-EXEC-08 外部资源资格结果

2026-11-18，Asia/Shanghai。**`EXPLORATORY_QUALIFICATION_BLOCKED`**。七项中 **5 项通过**，包括 FAST-EXEC-07 的 T1 历史实测以及本轮 T2–T5。T6 仅完成未获资格的真实入口拒绝，T7 未完成暂停 PID 绑定。Provider 发布数 0。 [机器验收记录](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-08/evidence/QUALIFICATION_AUDIT.json)

本轮使用用户明确授权的 Ubuntu-24.04 root 管理入口。T2–T7 尝试处于同一 boot `434eb36f-c5c7-4a93-b993-1f9f342c2a7d`。测试复用了 T1 的专用只读根、非递归只读绑定、独立有界工作 tmpfs 和非 root worker。六份产生现场读回的资格负载均验证工作区为唯一可写挂载。T6 的冻结入口拒绝发生在自身 mountinfo 检查之前，T7 的 worker 读回原件缺失。 [专项授权与输入绑定](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-08/evidence/INPUT_BINDINGS.json) · [T1 实测](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-07/T1_ROOT_RO_RESULT.md)

| 项目 | 实测结果和修复 |
| --- | --- |
| T1 挂载隔离 | **历史通过**。12 条挂载记录，只有独立 tmpfs 可写，退出码 0。 |
| T2 超时终止 | **T2B 通过**。首次 PID 1 记录超时并发送 SIGKILL，随后 PID 和 cgroup 消失，但实际 wait 状态字段缺失。保留早期记录。新 unit 加入 `ExitType=cgroup`，并用系统现有 `pidwait` 独立确认退出。PID 1121 的 `ExecMainCode=2`、`ExecMainStatus=9`，`Result=timeout`，`TimeoutStopUSec=0`。从进程启动到退出约 2.177 秒。实测 2 秒用于验证停止机制，60 秒有效配置另在 T3、T5、T6 读回。 |
| T3 内存超额 | **通过**。独立 unit 用 64 MiB 内存限制验证同一内核机制，worker 在逐页触达的有限负载下被杀。父 slice 记录 `oom=1`、`oom_group_kill=1`，PID 1 的结果为 `oom-kill`，终止信号 9。生产配置的 512 MiB 上限在其他 unit 实际读回。 |
| T4 进程树 | **T4B 通过**。第一次在诊断 unit 的 `RLIMIT_NPROC=2` 下，`fork` 返回 EAGAIN，尚未产生后代。一次复测只在诊断 unit 将该进程限额调到 32，同时保留 `TasksMax=2`。实际父 PID 1480 与子 PID 1485 同属该 unit cgroup。PID 1 记录超时终态，终态检查中两个 PID 和 cgroup 均已缺失。该次独立 wait 信号字段为空。生产单进程约束另在 T2/T2B 实测 `fork` 受拒。 |
| T5 输出与空间 | **通过**。stdout、stderr 均精确保存 8,388,608 字节原始前缀，追加一字节分别得到 `EFBIG`。32 MiB tmpfs 实际耗尽后返回 `ENOSPC`。测试负载受控退出 27，源副本逐字节比对通过。 |
| T6 失败与重放 | **部分验证**。不含 Provider 的私有视图中运行冻结入口的拒绝探查，实测退出 125，`.started` 和结果文件均缺失。旧 boot、PID、start ticks、cgroup 和一次性许可重放的现场检查依赖暂停身份取证，相关结果为 `UNKNOWN`。 |
| T7 实例身份和终态证据 | **失败**。PID 1 已启动无模型资格 unit。journal 记录主进程正常退出 21，管理侧等待暂停态超时 124，未得到暂停身份和稳定 exec 绑定证据。早退时我的清理顺序先卸载了 tmpfs，未导出该次 worker 的原始双流。该次具体失败谓词为 `UNKNOWN`。按任务书的必需原件丢失边界停止后续运行。 |

关键原件按实例保留。 [T2 初次 PID 1 原始日志](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-08/evidence/T2_JOURNAL.raw) · [T2B 复测现场与 pidwait](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-08/evidence/T2B_MANAGER.raw) · [T3 资源事件](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-08/evidence/T3_MANAGER.raw) · [T4 初次错误](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-08/evidence/t4/stderr.raw) · [T4B 进程树终态](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-08/evidence/T4B_MANAGER.raw) · [T5 输出边界](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-08/evidence/t5/quota-metadata.json) · [T6 入口拒绝](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-08/evidence/t6/stderr.raw) · [T7 PID 1 退出原件](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-08/evidence/T7_JOURNAL.raw)

同一 boot 的最终只读回查显示八个临时 unit 均为 `not-found/inactive`，T3 slice、T7 PID 1982、临时挂载、管理目录和 Provider 路径均缺失。十份实际目标原件的摘要与冻结值一致。60 秒配置有读回，最坏停止时延仍为 `STOP_LATENCY_UNRESOLVED`。 [最终清理证据](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-08/evidence/FINAL_CLEANUP.raw) · [证据清单](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-08/evidence/SHA256_MANIFEST.json)
