# 形式化与探索实验裁决

2026-11-18。**两例探索结果有效，正式通过集合为空。** 本轮仅读取现有原件和作静态推导，两例试验许可均已按各一次消耗。冻结清单上的 F1 15 份、F4 77 份原始 JSON 全部逐份核验，一共 241,025 字节。原 10 类故障及 L01–L06/D01–D03 继续按冻结合同判定。 [验证回读及完整 argv](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-GOAL-APPROVAL-VERIFICATION/evidence/VERIFICATION_READBACK.json)

| 判定 | F1 SMOKE | F4 COST1 |
| --- | --- | --- |
| `EXPLORATORY_COMPLETED` | 是，实际一次 | 是，实际一次 |
| `VALID_RESULT` | 是，限 `SMOKE_UNKNOWN`。访问 6,826 个状态、生成 18,997 个，INV1–INV8 无报告违反 | 是，限 COST1。63 个阈值三方一致，17 个可行阈值的 34 项策略复核通过 |
| `COUNTEREXAMPLE_FOUND` | 否，限本例返回结果 | 否，限本例 DP 与参考的实际比较 |
| `RESOURCE_QUALIFIED` | 探索范围，4.610518 s 墙钟、4.457930 s CPU、154,873,856 B 峰值 | 探索范围，0.315442 s 墙钟、0.100440 s CPU、16,891,904 B 峰值 |
| `FORMAL_ONLY_ACCEPTED` | 否 | 否 |

两例原始 stdout、stderr、输入、结果、真实路径、源码哈希、实际 argv、PID/boot/cgroup 和 PID 1 终态均绑定。实际退出码均为 0，原始 stderr 均为空文件，Provider 本次发出并在同一 boot 完成撤回和清理。6,826 与 3,472 是进程内诊断访问数，正式可信访问数仍为 null。F1 的固定 oracle 与同关系 replay 边界保留。F4 的独立参考只支持冻结用例和已核阈值。 [F1 结果](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-09/evidence/f1/result.json) · [F4 结果](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-09/evidence/f4/result.json) · [F4 原始比较](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-09/evidence/f4/f4_comparison.json) · [实际清理](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-09/evidence/FINAL_CLEANUP.raw)

| 结果轴 | 两例探索证据 | FORMAL_ONLY 当前证据 |
| --- | --- | --- |
| 执行 | 两个冻结实例完成 | 完整 92 输入、原 KEY/变异/参考和正式审批未完成 |
| 资源 | 实际受监督且限额可核，作用域限各实例 | 正式共享预扣、N/B/F 与监督资格未取得 |
| 证据 | 这两例的原件齐全且哈希绑定 | L01–L06 全域适用的先预留、外层故障捕获与验证未建立 |
| 退出 | 两个 worker 的身份绑定退出已确认 | `UNKNOWN_NO_FORMAL_INSTANCE`，一般停止时延仍未证明 |

## 三项原则的兼容性与具体反例

**首次失败的条件安全性。** 把同一受信决策域中的 `Grant` 发表和首次 `Latch` 排在同一个线性化序列。若发表前重新读取该序列中的 `OPEN`、完成真实预扣且当前阶段许可成立，首个 latch 使 gate 从 OPEN 单调转为关闭。此后 `Grant` 的守卫恒假，其余允许的停止、reap、归档跃迁不打开 gate。已经发放和在途的预扣账保留。归纳得到 latch 后新 grant 为零。这一结论依赖同一授权发表点及防回滚，停机物理时延留在独立假设中。反例输入是一次新请求和随后到达的一次可信失败，先检查 OPEN，再 latch，最后使用过时检查发表。非原子实现会在 latch 后发表。该反例是合同抽象中的三事件交错。 [冻结十类故障、阶段与职责](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-P2-Closure/evidence/FIRST_FAILURE_STOP_CONTRACT.json)

**冻结旧 driver 的控制流证据。** `f1_check.run` 能以返回值报告 `INCONCLUSIVE_LIMIT` 或 `INCONCLUSIVE_DOMAIN`。将该状态作为 F1 调用返回条件，旧 driver 的 baseline guard 要求 `COUNTEREXAMPLE_FOUND` 才立即退出；在其余调用均正常结束且没有外部阻断的前缀，代码可到达首次 F4 比较。这里是源码条件路径，未证明某个已锁输入必然生成该返回，也未重跑故障。正式适配必须在调用下一阶段前识别这个状态。旧 `require_formal_admission` 继续原样保留。 [F1 限额返回](D:/毕业设计/DCL-R6-isolated-verification/ra01/src/f1_check.py:55) · [F1 域返回](D:/毕业设计/DCL-R6-isolated-verification/ra01/src/f1_check.py:71) · [旧 driver 守卫](D:/毕业设计/DCL-R6-isolated-verification/ra01/src/run_batch.py:46) · [进入 F4](D:/毕业设计/DCL-R6-isolated-verification/ra01/src/run_batch.py:59)

**无损性与结果门可同时成立。** 令两个执行具有同一已持久字节前缀和退出证据。失效前，worker 分别在尚未保全的临时通路发出字节 `0x41` 和 `0x42`，随后所有持有该后缀的易失组件失效，外层只剩相同前缀。恢复器面对同一观察只能给出同一后缀，至少在一个世界错误。因此若合同同时要求全故障下总可恢复，须另证后缀可用性。获批范围允许将真实证据记为 INCOMPLETE/UNKNOWN 并阻断通过，执行轴可另据事实记 FAIL，二者一致。FAST-EXEC-08 的历史 T7 留有实际退出 21 及清理证据，原始双流缺失，原因依旧 UNKNOWN。FAST-EXEC-09 的早退哨兵验证正常的外层保全链，未覆盖所有组件故障。 [原证据范围](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-P2-Closure/evidence/LOSSLESS_EVIDENCE_CONTRACT.json) · [历史 T7 退出](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-08/evidence/T7_JOURNAL.raw) · [新 T7E 保全](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-09/evidence/T7E_MANAGER.raw)

**资源合同组合的具体反例。** 如 92 例的两路原始流和结果分别保留为独立文件并同时留存，只算这三类即有 276 个文件，超过原 256 上限。另在旧成功预扣记录每次至少 367 字节的条件下，只靠 212 MiB 容纳标量 journal，605,717 次成功前缀就是首个超界整数，最少 222,298,139 字节，超出 27 字节。故「允许整段百万访问成功前缀」「以旧标量原件完整留存」「全局 212 MiB」不能同时作无条件保证。两个反例都明确了布局或记录前提，未断言实际冻结模型达到那个访问前缀，也未改变数字策略。 [正式证据移交](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/evidence/goal/formal-handoff-01/FORMAL_HANDOFF.md) · [既有容量合同](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-M1M5-Decision/evidence/CAPACITY_DECISION.json) · [反例算术](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-GOAL-APPROVAL-VERIFICATION/evidence/VERIFICATION_READBACK.json)

四轴抽象谓词以四轴均 PASS、完整覆盖及独立复核等前提成立为合取。对代表性四状态输入及前提位枚举 512 项，仅全正的一项可接纳。该计算核对逻辑合同，动态实现中的原件、锁存、准入和可确认的退出仍须独立验证。三项原则批准后，仍未产生 `PASS_FORMAL_ONLY`。 [逐门依赖与阻塞](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-GOAL-APPROVAL-VERIFICATION/DCL_GOAL_STATE.json)
