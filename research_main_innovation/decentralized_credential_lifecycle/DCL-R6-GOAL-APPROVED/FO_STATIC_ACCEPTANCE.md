# FO 静态验收

2026-11-18。**`APPROVED_STATIC_WORK_COMPLETE`。** 两项真实 APPROVE 事件可回读。M1 A+V1 范围已冻结，八个获批隔离目标均已创建并完成对应静态检查。两项批准及本验收的效力止于范围和草案。 [审批总索引](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-GOAL-APPROVED/AUTHORIZATION_DECISIONS.json) · [M1 范围合同](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-GOAL-APPROVED/FO_M1_A_V1_SCOPE.md)

| 目标 | 关键函数或 schema | 静态职责核验 | 文件 SHA-256 与完整差异 |
| --- | --- | --- | --- |
| [src/fo_adapter.py](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FormalOnly-Infrastructure-PROPOSED/src/fo_adapter.py) | `load_locked_functions`、`verify_input_manifest`、`execute_F1_then_F4` | 原输入、函数和有序阶段回执绑定。F1 缺失覆盖、失败或未完成外层复核时拒绝 F4。 | `076c01b3b917106e07de7412a98255f48759bc1f1548e72e7d8a04fda21988af` · [差异](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-GOAL-APPROVED/evidence/diffs/fo_adapter.py.diff) |
| [src/fo_launcher.py](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FormalOnly-Infrastructure-PROPOSED/src/fo_launcher.py) | `qualify_limits`、`start_once`、`stop_and_reap` | 整树及 parent、worker、collector、outer 的资源和退出责任。没有进程后端。 | `5ff4ccf7d8b0393ce34a8a6d58b4ec2e18e46ad3cd3a33066790e9f39cb7b039` · [差异](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-GOAL-APPROVED/evidence/diffs/fo_launcher.py.diff) |
| [src/fo_meter.py](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FormalOnly-Infrastructure-PROPOSED/src/fo_meter.py) | `predebit`、`verify_counter`、`seal` | 原访问单位、单访问标识、防重复或跨代次预扣、损坏关闭和失败已计费前缀。 | `715d3cc26159d4556d3a96790eaa16c03807e9eba2f5f8b5bd925fb479c3ebb1` · [差异](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-GOAL-APPROVED/evidence/diffs/fo_meter.py.diff) |
| [src/fo_evidence.py](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FormalOnly-Infrastructure-PROPOSED/src/fo_evidence.py) | `capture_stream`、`reserve_bytes`、`commit_result`、`build_manifest` | L01–L06 原件与字节摘要，峰值容量预留及正式四轴合取检查。 | `ce46aefe48bc2e12ec85af3f5dd1eb32ad888d6570ae33361e05b31d9e6d6951` · [差异](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-GOAL-APPROVED/evidence/diffs/fo_evidence.py.diff) |
| [src/fo_oracle.py](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FormalOnly-Infrastructure-PROPOSED/src/fo_oracle.py) | `verify_inputs`、`replay_and_check`、`review_complete_scope` | F1 同关系已存回放与 F4 原参考记录复核。逐项检查 92 例、KEY 和 19 项变异覆盖。 | `a0382ea221d74f81ada74b56cc00aae1149341da8ec93d54f10068c3ded85792` · [差异](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-GOAL-APPROVED/evidence/diffs/fo_oracle.py.diff) |
| [src/fo_regression.py](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FormalOnly-Infrastructure-PROPOSED/src/fo_regression.py) | `resource_boundary_cases`、`mutation_coverage`、`namespace_negative` | 冻结 FR-01–FR-12、9 项 F1 和 10 项 F4 变异以及命名空间的规格，均为 NOT_RUN。 | `d34d10c82f14806b848404123cad59bbaf212638bef52676bac1b6da67ac7ed6` · [差异](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-GOAL-APPROVED/evidence/diffs/fo_regression.py.diff) |
| [inputs/FO_RESOURCE_CONTRACT.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FormalOnly-Infrastructure-PROPOSED/inputs/FO_RESOURCE_CONTRACT.json) | schema 与草案实例 | 资源 schema，未决额度、监督回执和停止项保持 null。 | `6798f7215a8cf5d57561a79d547e139a732a656770a2f7d11dd8244025aca507` · [差异](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-GOAL-APPROVED/evidence/diffs/FO_RESOURCE_CONTRACT.json.diff) |
| [review/FO_EXECUTION_LOCK.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FormalOnly-Infrastructure-PROPOSED/review/FO_EXECUTION_LOCK.json) | schema 与草案实例 | 执行锁 schema、八文件中其余七项静态摘要及 92 输入、冻结模型和实际范围事件的绑定。 | `4928dd51664b86f75a875cd1dde8172420a776e2326c8f8cc425b0640b0fd9e9` · [差异](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-GOAL-APPROVED/evidence/diffs/FO_EXECUTION_LOCK.json.diff) |

六份 Python 通过 Python 3.12 语法兼容 AST 解析和内存编译。只读 AST 比较确认固定函数、冻结函数位置、许可内导入边和阶段顺序，草案无系统进程或模型后端。本轮未导入任何草案或冻结模块。两个 JSON 由 PowerShell Test-Json 按 Draft 2020-12 校验通过。只在内存数据中将生效旗标改为 true 而保留未决字段时，两个 schema 都拒绝。此校验覆盖数据结构和空缺拒绝，回执真实性和运行资源界另需实际资格。 [逐目标及机器核验原件](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-GOAL-APPROVED/evidence/STATIC_ACCEPTANCE.json)

| 原失败类别 | 当前静态职责 | 动态证明 |
| --- | --- | --- |
| 超限 | 拒绝继续申请访问并保留计费前缀 | NOT_RUN |
| 域或覆盖缺口 | 锁定原域并阻断后继 F4 | NOT_RUN |
| 变异漏检 | 保留九项 F1 和十项 F4 的校准要求 | NOT_RUN |
| 参考分歧 | 按实际原件判差异并保留双方 | NOT_RUN |
| 输入锁错误 | 发现哈希、形状或范围不符时拒绝 | NOT_RUN |
| 计数器损坏 | 拒绝旧代次、漏账、重复访问标识与重新初始化 | NOT_RUN |
| collector 失效 | 缺失或部分原始字节阻断通过，实际外层回收须另证 | NOT_RUN |
| 输出超限 | 预写按独立物理副本计峰值，拒绝超额与未知上界 | NOT_RUN |
| 模型异常退出 | 按真实原因分类，退出未知保持独立 | NOT_RUN |
| supervisor 异常 | 需要独立观察者给出整树退出证据，未证保持 UNKNOWN | NOT_RUN |

12 份资源违规规格均标为 NOT_RUN，预计结论与实测字段分开。当前草案验证不产生运行实例、预算账、Provider、unit、T0、实际授权或资源凭据。原 64 份冻结材料的原件及其归档副本逐项通过大小与 SHA-256，包含原 F1/F4、TRACE-REF、旧 `run_batch`、`guard`。原 92 份 JSON 均逐项按锁核验。 [完整静态失败和负向规格矩阵](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-GOAL-APPROVED/evidence/STATIC_ACCEPTANCE.json)

`N_FO_max`、`B_total_max`、`F_total_max`、停止界以及 actual argv、运行时代次、真实资格回执均保留未决。正式合格监督器为 0。`FO-P2=BLOCKED_NOT_EFFECTIVE`、`FO-P3=PREPARED_NOT_SUBMITTABLE`、`FORMAL_ONLY_RESOURCE_GATE=NOT_OBTAINED`、`FORMAL_ONLY_STATUS=UNRUN_PERMISSION`、`PASS_FORMAL_ONLY=[]`、`RESOURCE_GATE_PASS=NOT_OBTAINED`、`F1/F4=UNRUN_RESOURCE_GATE`。`CURRENT_CANDIDATE_NOVELTY_NO_GO`、`COVERED_BY_G`、`STRICT_SEPARATION_INSTANCES=0`、`IMPLEMENTATION_GATE=CLOSED`。 [当前静态状态](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-GOAL-APPROVED/evidence/STATIC_GOAL_STATE.json)
