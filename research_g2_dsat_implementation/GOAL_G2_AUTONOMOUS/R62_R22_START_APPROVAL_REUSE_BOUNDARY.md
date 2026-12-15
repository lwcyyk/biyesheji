# R62 对现有 R22 一次性启动授权的适用边界

**现有 R22 可提供持久一次性消费的成熟基线，它的原授权及其文件外壳都会被冻结 R62 的 `APPROVAL_SCOPE` 拒绝。** R22 的实际批准及效果只覆盖离线 Authority supervisor。新用途中，即使只物理移植该账本的第一条状态也需 **391 字节**，超过当前具名晚回执分支的剩余空间。此判定缩小了外层真实权限方案的取舍范围，没有沿用旧结果冒认 R62 的启动资格。 [原 R22 签发](D:/毕业设计/auth-lifecycle/src/auth_lifecycle/online_state/dsat_authority_live.py:272) · [原 R62 最终 Approval 检查](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:208)

## 可复用的一次性消费语义

R22 的实际角色先获取同实例进程独占租约。授权绑定固定离线环境、执行 SID、物理 deployment root、源和配置 digest、Python、适用的 `approved_scope` 及后续过程 epoch。源 `claim_start` 与 `consume_start_approval` 先核尚未消费，追加 `CLAIMED` 并回核同物状态，再进入启动效果。`STARTED` 以自己对应的效果文件及状态记录承接；遇实际不确定，状态可进入 `UNCERTAIN`，没有重置为 `UNCLAIMED` 的边。既有 T45／F26 等实际离线证据覆盖相应消费、跨进程拒绝和未获确认状态保留。该运行内的 Store、handler 和 listener 都是离线适配器，没有取得为另一类实验签发、启动或接触真实凭据的资格。 [R22 文件级状态图与链校验](D:/毕业设计/auth-lifecycle/src/auth_lifecycle/online_state/dsat_authority_live.py:332) · [R22 的实际 claim 到离线效果顺序](D:/毕业设计/auth-lifecycle/src/auth_lifecycle/online_state/dsat_authority_lifecycle.py:835) · [R25 独立实际复验与跨版本边界](D:/毕业设计/research_g2_dsat_implementation/2026-11-12_r25/06_FINAL_VERDICT_AND_NEXT_STEP.md)

R22 的 `process_epoch` 源自 `secrets.token_hex(32)`，是 64 字节十六进制身份字段用于一致匹配。R62 的 `external_start_monotonic` 是实际范围和精度下的目标计时起点。前一字段不能用于后者的时间比较，后者也不能仅凭数值承担一次性审批消费标识。正式 P 应分别接收由独立权源认证的两类事实。 [R22 epoch 签发与验证](D:/毕业设计/auth-lifecycle/src/auth_lifecycle/online_state/dsat_authority_live.py:285) · [R62 的工作窗](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:350)

## 精确输入矩阵与原门对照

用原 AST 提取两边的程序定义，R22 侧仅执行 `digest`、`effective_config_digest`、`_id`、`canonical` 以及 `issue_start_approval` 中构造正文和最初行的三个表达式，R62 侧仅执行 `admit` 原 `APPROVAL_SCOPE` 表达式。目录、SID、解释器路径与哈希值全为合成替身；没有调用原 `issue_start_approval` 本身，没有触及现有审批文件、生产配置、密钥、数据库或进程。R22 实际源码固定其 `approved_action=START_OFFLINE_SUPERVISOR`、环境为指定 H2 以及 `maximum_start_admissions=1`。冻结 R62 的独立 Approval 要求真批准字段、专用 `R58-NQ-ONE-BARRIER-ANCESTOR-TERMINATE` 动作、目标 Policy **最终原始字节** SHA-256、执行一次且零自动重跑，并先核实际 Approval 原文 SHA。 [原 R22 形状与作用域](D:/毕业设计/auth-lifecycle/src/auth_lifecycle/online_state/dsat_authority_live.py:302) · [R62 两层摘要和动作门](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:208)

| 原内容 | 对 R62 原作用域谓词的结果 | 证据边界 |
|---|---|---|
| R22 `start_approval` 的原 `payload` | `APPROVAL_SCOPE` | 原固定动作、批准字段及 Policy SHA 不相合 |
| 原 `{payload,digest}` 文件外壳 | `APPROVAL_SCOPE` | 外层结构及本项绑定没有改变 |
| 精确 SHA-256 文本作为 R22 authorization ID | 原 `_id` 字符语法可接受 | 字符合规不能签发新用途，且 R62 并未读取该 ID |

另外以 `{external_start_monotonic:100}` 和 `{external_start_monotonic:101}` 的两份定长合成 JSON 原文测试。两份 R62 正文 SHA 不同，R22 实际 `effective_config_digest` 保持完全同一值，因为只消费本环境、根、源、固定 H2 scope、P2、端口和 TLS。故即使实际复用某一真的旧配置 digest，也无法证明它覆盖本次 R62 最终 Policy。独立外层须从真实的实际批准开始，选择可重用的一次性状态模式和同一次原始 Policy 绑定。不能用已有权源的字段名或旧授权路径制造新同意。 [原 R22 配置计算](D:/毕业设计/auth-lifecycle/src/auth_lifecycle/online_state/dsat_authority_live.py:36) · [R62 最终原文物化顺序](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_EPOCH_APPROVAL_DEPENDENCY.md)

## 新增持久账本的具名段费用

原 `issue_start_approval` 要先 `scope.write_new` 创建 `start_approval` 的规范 JSON 包装，再写 `start_consumption` 初始行。用上述原表达式按现有规范化计算，合成 fixture 的第一份正文和 digest 包装为 **1,258** 字节，初始 `UNCLAIMED` 行为 **391** 字节，前置两份共 **1,649** 字节。初始行内 `grant_digest`、`process_epoch`、`previous` 和外层 `digest` 各为固定 64 个字符，只这些原始可恢复的字段已为 **256** 字节。对原固定状态而言，实际创建的第一行在本布局含 LF 共 391。后续 `CLAIMED`、前后状态切换、效果、回读、真实锁和外部签发成本尚未进入这 1,649。 [原 `write_bound_document` 和 `write_new`](D:/毕业设计/auth-lifecycle/src/auth_lifecycle/online_state/dsat_authority_live.py:226) · [原初始行写入](D:/毕业设计/auth-lifecycle/src/auth_lifecycle/online_state/dsat_authority_live.py:292)

| 对比旧具名同案的今后新增写入 | 一级初始行追加 391 时的缺口 |
|---|---:|
| 十物体外层回执后 R6 余 **96** | **295** 字节 |
| 外层回执及同份 PLAN 双时钟预留后 R6 余 **14** | **377** 字节 |

因此真实若新建并按这份函数的原格式写入，不能在具名晚回执方案中用上述余量承接整套 R22 账本。此排除条件是同一分支的新物理写入尚未计价。若原有实际权威已经用其他经准入的持久载体承担相同源、动作、一次性及真实 `UNKNOWN` 语义，须先证明同等事实、可达观察和完整费用才可合法复用。既有历史离线证据不转作新动作的消耗记录。所有算式保留原 2 MiB 不变。 [96 字节的原算式](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_OUTER_TERMINAL_RECEIPT_HEADROOM.md) · [同案签发时钟 14 字节](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_OUTER_RECEIPT_LAUNCH_CONTEXT.md)

`R62_R22_OFFLINE_START_SCOPE_CANNOT_ISSUE_NATIVE_APPROVAL_ONE_SHOT_BASELINE_REUSABLE`。下一项是把实际外层起点、一次性消费和 Policy 最终原字节交给具名独立批准者，审定实际允许物化的一次运行案。若沿用既有存储样式，先给真实外侧费用做新的全分支联合账。本轮没有签发、读取任何实际 Approval 原件、启动 P、创建 Job 或修改源码。CC02、Native 和回归均按当前独立决定。 [当前统一审批记录](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/HUMAN_APPROVAL_BUNDLE.json)
