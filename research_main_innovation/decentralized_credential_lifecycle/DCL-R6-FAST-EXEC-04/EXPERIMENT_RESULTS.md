# FAST-EXEC-04 模型实验结果

**F1 SMOKE 和 F4 COST1 启动数均为 0。** 本轮裁决为 `EXPLORATORY_PROVIDER_QUALIFICATION_FAILED`，分类为 `NOT_FORMAL_ONLY_QUALIFIED`。详细权限证据与外部资格边界见本轮资格报告。 [外部监督资格](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-04/PROVIDER_QUALIFICATION.md)

冻结入口、两份输入和七份关联源码的 SHA-256 均匹配。实际 Ubuntu 解释器摘要也与入口固定值一致。 [十份原件摘要及 argv 摘要](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-04/evidence/SOURCE_LOCK_AND_ENTRY_FIELDS.json) · [解释器实查](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-04/evidence/ADMIN_PREFLIGHT.json)

| 对象 | 实际 SHA-256 |
| --- | --- |
| `exploratory_entry.py` | `e22b933c878c4fae9a57dd8f0f96fdcfbd2c552ac583fece302cc5ab8b7c1675` |
| F1 `SMOKE_UNKNOWN.json` | `6a3e2477c1ef971c3a5be12f97c0a222dd2f9abf1527d19a6bade27bb4809181` |
| F4 `COST1.json` | `4937e61aefcd8522991fee5c2487d8011850795158b56b5078d392810b33488c` |
| `/usr/bin/python3.12` | `e50d468e8b0adfb05733f5b87b3cff34829c4a8c1aea50c865aa8bdfe4bb150f` |

冻结 worker 命令已逐项核对，实际执行命令记录为空。 [冻结命令来源](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-02/NEXT_TWO_SMOKE_AUTHORIZATION.md)

```bash
/usr/bin/python3.12 -I -S -B /mnt/d/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-02/src/exploratory_entry.py --mode f1-smoke --run-id fast02-f1-smoke-01
/usr/bin/python3.12 -I -S -B /mnt/d/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-02/src/exploratory_entry.py --mode f4-cost1 --run-id fast02-f4-cost1-01
```

| 证据或结果 | F1 SMOKE | F4 COST1 |
| --- | --- | --- |
| 模型启动与退出码 | 0，退出码未产生 | 0，退出码未产生 |
| 原始输出与实际退出见证 | 未产生 | 未产生 |
| 模型耗时、CPU、内存与访问量 | `UNKNOWN` | `UNKNOWN` |
| 检查结果与反例 | `UNKNOWN`，monitor 未运行 | `UNKNOWN`，DP、累计费用、独立参考和一致性未测 |

正式记录维持 `FO-P2=BLOCKED_NOT_EFFECTIVE`、`FO-P3=PREPARED_NOT_SUBMITTABLE`、`FORMAL_ONLY_RESOURCE_GATE=NOT_OBTAINED`、`PASS_FORMAL_ONLY=[]` 和 `RESOURCE_GATE_PASS=NOT_OBTAINED`。P2-7、P2-9、P2-12 均为 `UNDECIDED`。候选裁决仍为 `CURRENT_CANDIDATE_NOVELTY_NO_GO`，严格分离实例为 0，实施门为 `CLOSED`。 [只读核验记录](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-04/evidence/SOURCE_LOCK_AND_ENTRY_FIELDS.json)
