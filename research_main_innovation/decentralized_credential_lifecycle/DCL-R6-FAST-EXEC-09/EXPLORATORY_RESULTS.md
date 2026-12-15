# FAST-EXEC-09 实验与启动绑定证据

2026-11-18，Asia/Shanghai。**`EXPLORATORY_TWO_RUNS_COMPLETE`**。F1 SMOKE 和 F4 COST1 各实际执行一次，首次取得两份冻结输入的模型结果、受限资源记录和退出证据。两例均为 `EXPLORATORY_NOT_FORMAL_ONLY_QUALIFIED`。 [机器核验](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-09/evidence/RUNS_VERIFICATION.json)

## 启动及双流保全

FAST-EXEC-08 的 T7 原因继续为 `UNKNOWN`。原始双流在上轮早退后已丢失。本轮把导出放入退出路径，先读取 unit 和终态，再逐字节比较、落盘核验大小与 SHA-256，最后卸载工作 tmpfs。受控早退 T7E 的 worker 退出 47，两路 20 字节哨兵均在卸载前封存。导出失败的处理路径会保留临时卷，等待确认原件状态。全故障留存上界仍未证明。 [早退命令和退出记录](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-09/evidence/T7E_COMMANDS.txt) · [早退双流封存](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-09/evidence/T7E_MANAGER.raw) · [上一轮历史失败](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-08/evidence/T7_JOURNAL.raw)

T7A 关闭 systemd 的命令参数展开，并在同一 PID 暂停后 `exec`。outer 在 `SIGCONT` 前实读 PID 1033、UID 999、start ticks 8876、boot ID 及 cgroup 路径、设备和 inode，放行后完全匹配。T6 使用冻结的比较式在当前暂停进程与历史实测旧身份之间做反向检查，旧 boot、PID、start ticks 和 cgroup 均被拒绝。root 所有的原子目录消费也确实拒绝同一槽位的第二次创建。实际入口缺失 Provider 时的拒绝原件来自 FAST-EXEC-08。 [暂停态与反向核验](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-09/evidence/T7A_PAUSED_IDENTITY.json) · [重复消费拒绝原件](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-09/evidence/T7A_REPLAY_ERR.raw) · [T7A 原始退出](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-09/evidence/T7A_MANAGER.raw) · [实际入口的拒绝](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-08/evidence/t6/stderr.raw)

T1–T5 的历史实测通过保留。当前 boot 在 T7A 和两例实际放行前重新读取相同隔离、RLIMIT 与 cgroup 配置。root 使用冻结 schema 发布一次 Provider。两例分别绑定实时 PID、UID、start ticks、boot、cgroup、argv、输入、源码、期间和私有工作目录。两个运行槽位都只消费一次。两例退出和清理确认后撤下 Provider 和活动授权，保留发布及实际 admission 原件。 [资格证据及历史依赖](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-09/evidence/QUALIFICATION_EVIDENCE.json) · [Provider 发布记录](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-09/evidence/PROVIDER_PUBLICATION.raw) · [F1 放行前实测](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-09/evidence/f1/PAUSED_ADMISSION_PROOF.json) · [F4 放行前实测](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-09/evidence/f4/PAUSED_ADMISSION_PROOF.json) · [同 boot 清理](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-09/evidence/FINAL_CLEANUP.raw)

## 两个冻结实例

| 项目 | F1 SMOKE | F4 COST1 |
| --- | --- | --- |
| 模型结果 | 访问和去重状态均为 6,826，生成 18,997，INV1–INV8 未报告违反 | (h=0,1,2) 上原 DP、压缩 DP 和参考的最小费用分别为不可达、15、10 |
| 实际覆盖 | 一个冻结的 `SMOKE_UNKNOWN.json`，固定提交 oracle 与协调数据可用性 | `h=0..2`、`m=0..20` 的 63 个阈值，本轮逐行核对。17 个可行阈值上的 34 项既有参考回放均报告成功 |
| systemd 主进程墙钟 | 4.610518 s | 0.315442 s |
| 内部 adapter 模型段 | 4.381416 s | 0.024274 s |
| systemd CPU | 4.457930 s | 0.100440 s |
| systemd 内存峰值 | 154,873,856 B | 16,891,904 B |
| 诊断访问回调 | 6,826 | 3,472 |
| 进程退出 | 0 | 0 |

诊断回调属进程内观测，`trusted_visit_count` 仍为 null。原始模型输出中的 `PASS_BOUNDED` 位于 `engine_result_unqualified`，两例的正式授予集合均为空。F1 的固定 oracle 范围未覆盖逐副本 PBFT 网络和原生 handler 精化。F4 的参考验证限于实际冻结的 COST1 阈值。 [F1 原始结果](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-09/evidence/f1/result.json) · [F4 结果](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-09/evidence/f4/result.json) · [F4 阈值与轨迹原件](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-09/evidence/f4/f4_comparison.json) · [逐行核验](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-09/evidence/F4_ROW_AUDIT.json)

十份使用中的冻结源和输入摘要核验一致。每例双流、实际命令、输入副本和源身份都可从 evidence 复核。(92) 份输入的全量正式结果、原生部署、一般停止时延、完整计量和资源边界仍待验证。 [F1 外层退出与资源](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-09/evidence/F1_MANAGER.raw) · [F4 外层退出与资源](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-09/evidence/F4_MANAGER.raw) · [证据清单](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-09/evidence/SHA256_MANIFEST.json)
