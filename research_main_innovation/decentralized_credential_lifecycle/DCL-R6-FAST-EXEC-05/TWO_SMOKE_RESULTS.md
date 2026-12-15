# FAST-EXEC-05 两个探索实例的实际状态

**F1 SMOKE 与 F4 COST1 启动数均为 0。** T1 的挂载隔离失败触发首失败停止，资格结果为 `EXPLORATORY_RESOURCE_QUALIFICATION_FAILED`，研究分类为 `NOT_FORMAL_ONLY_QUALIFIED`。T1 有实际 systemd 退出和资源原件，其数据属于无模型资格测试。 [实际资格结果](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-05/ADMIN_QUALIFICATION_RESULT.md)

入口、两份所选 JSON 及七份关联源码 SHA-256 与冻结值一致。Ubuntu 解释器哈希在 root 环境与 T1 会话内均核对。 [冻结原件摘要](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-05/evidence/FROZEN_SOURCE_AND_USER_AUTHORIZATION.json) · [Ubuntu 实查](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-05/evidence/T1_ACTUAL_EXECUTION.json)

| 冻结对象 | 实际 SHA-256 |
| --- | --- |
| `exploratory_entry.py` | `e22b933c878c4fae9a57dd8f0f96fdcfbd2c552ac583fece302cc5ab8b7c1675` |
| `SMOKE_UNKNOWN.json` | `6a3e2477c1ef971c3a5be12f97c0a222dd2f9abf1527d19a6bade27bb4809181` |
| `COST1.json` | `4937e61aefcd8522991fee5c2487d8011850795158b56b5078d392810b33488c` |
| Linux `/usr/bin/python3.12` | `e50d468e8b0adfb05733f5b87b3cff34829c4a8c1aea50c865aa8bdfe4bb150f` |

两条已核对的冻结 worker 命令，本轮均未执行。 [原命令及测试范围](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-02/NEXT_TWO_SMOKE_AUTHORIZATION.md)

```bash
/usr/bin/python3.12 -I -S -B /mnt/d/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-02/src/exploratory_entry.py --mode f1-smoke --run-id fast02-f1-smoke-01
/usr/bin/python3.12 -I -S -B /mnt/d/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-02/src/exploratory_entry.py --mode f4-cost1 --run-id fast02-f4-cost1-01
```

| 实际证据 | F1 SMOKE | F4 COST1 |
| --- | --- | --- |
| 启动、退出码、unit 终态 | 0 次，后两项未产生 | 0 次，后两项未产生 |
| 耗时、CPU、内存、访问量 | `UNKNOWN` | `UNKNOWN` |
| 原始 stdout、stderr、模型结果 | 未产生 | 未产生 |
| 模型验证及反例 | `UNKNOWN`，monitor 未运行 | `UNKNOWN`，DP、累计费用、参考检查、一致性未测 |

正式边界为 `FO-P2=BLOCKED_NOT_EFFECTIVE`、`FO-P3=PREPARED_NOT_SUBMITTABLE`、`FORMAL_ONLY_RESOURCE_GATE=NOT_OBTAINED`、`RESOURCE_GATE_PASS=NOT_OBTAINED` 和 `PASS_FORMAL_ONLY=[]`。P2-7、P2-9、P2-12 保持 `UNDECIDED`。候选结论为 `CURRENT_CANDIDATE_NOVELTY_NO_GO`，严格分离实例 0，实施门 `CLOSED`。
