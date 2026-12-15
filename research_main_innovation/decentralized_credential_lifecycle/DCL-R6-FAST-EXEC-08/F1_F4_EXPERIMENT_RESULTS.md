# FAST-EXEC-08 F1 与 F4 实验状态

**F1 SMOKE 和 F4 COST1 的业务模型运行数均为 0。** 外部资格在 T7 阶段阻断，Provider 发布数为 0。正式资源门 `NOT_OBTAINED`，`PASS_FORMAL_ONLY=[]`。 [资格验收结果](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-08/QUALIFICATION_RESULTS.md)

T6 实际提交了下列 F1 入口 argv，只验证缺失 Provider 时的拒绝路径。其 unit 退出码为 **125**，证据显示模型派发标记和模型结果均未生成。F4 命令为已核对的冻结计划，本轮未启动。 [T6 实际命令](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-08/evidence/T6_COMMANDS.txt) · [T6 原始拒绝](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-08/evidence/t6/stderr.raw) · [两个 argv 的冻结摘要](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-08/evidence/INPUT_BINDINGS.json)

```bash
/usr/bin/python3.12 -I -S -B /mnt/d/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-02/src/exploratory_entry.py --mode f1-smoke --run-id fast02-f1-smoke-01
/usr/bin/python3.12 -I -S -B /mnt/d/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-02/src/exploratory_entry.py --mode f4-cost1 --run-id fast02-f4-cost1-01
```

| 实际模型证据 | F1 SMOKE | F4 COST1 |
| --- | --- | --- |
| 模型启动次数 | 0 | 0 |
| 模型运行退出码和原始输出 | 未产生 | 未产生 |
| 实际墙钟、CPU、内存峰值与访问量 | `UNKNOWN` | `UNKNOWN` |
| 模型验证 | monitor 与有限状态范围均为 `UNKNOWN` | DP、累计费用、独立参考与一致性均为 `UNKNOWN` |
| 反例 | 未检验 | 未检验 |

本轮资源数值属于无模型负载或入口拒绝探查。所有临时试验 unit、挂载和运行目录已经回收。 [清理证据](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-08/evidence/FINAL_CLEANUP.raw)
