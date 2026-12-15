# R62 W 晚来源拒绝的统一费用账

把具名「W 在 `admit` 的末个来源项失败」放进同一份读取、保管与终结账。即使扣除 W 未执行的 R61 回读、末个模块正文和内联 Claim 读，并且只采用 Policy 与 Approval 可证明的最小长度，保留指定七个 PE 正文核验的无缓存对照仍至少超 32 MiB **6,024 字节**。因此本账能排除两种指定的完整独立验证布局，即使再省成功尾部或令所有外层费用为零。没有真实角色运行或签发任何限额。 [原 C 盘源账](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_STOCK_C_R2_SAME_RUN_LOWER_BOUND.json) · [H/L 外层故障及终结费用](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_HL_CONTROL_CLOSE_AND_EXTERNAL_TERMINAL_SCOPE.md)

## 1. 同一个具名前缀与明确断点

本账称「晚来源拒绝」的是 W 已通过原 Policy、Approval 及两个证书范围，已完成前置独立来源读取，直到 `origin.files` 的末项才在 `pinned` 内拒绝的条件轨迹。P、H、L 先完整完成各自来源准入。H、L 已进入 `child_role` 并读 P 的原 Claim。W 未从 `admit` 返回，尚无 `Meter`、`Native`、自身 `ROLE_BUS` 或 Claim 读取。L 发出 `l_boot_w` 可以独立发生，若得其正回证也只说明 L 的发送；W 接不接仍按实际记录。选择末项实体为当前 C 盘 `_ctypes.pyd` 131,888 字节。冻结版按源证书给定顺序读，所列正常必要文件在这两个旧对照中均已进入共同清单。这里从下界完全扣掉该末项正文，给具名失败最大的有利遗漏。没有假定 W 曾加载 `_ctypes`。其余到达的原检查及外部物理验证须在实际证书中确认。 [原准入与读取顺序](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:182) · [原来源循环至 R61 验证的顺序](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:237) · [子角色真实 Claim](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:884)

冻结输入集当前仍无正式运行批准。本账并未把同时观测到的按照外部工具普通样例的模块集、W 先观察到 stdout EOF 的调度和最终特定错误输出说成一次真实四角色运行。R2 下界只需到达所列 W 来源断点，不依赖 H/L/P 随后是否完整收尾。故障输出如也要使用同一句柄和原协议条件账，选实际正量和原分支费用公式。 [此前 EOF 首到同类前缀](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_W_SOURCE_EOF_FIRST_R6_R7_LEDGER.json)

## 2. R2 的分支替换及真实字节下界

令 B 为旧共同文件清单每角色完整正文，E 为一次独立、与已列正文不重合的指定外部 PE 全文量，J 为原来源证书 `files` 段正文下界。E 的文件必须是本案真实加载或批准配置实际要求认证的物理对象。选定的 E4/E7 在本模型先归 P/H/L 或其独立入场持有者。W 未达到自己的后置装载步骤不移除这些前置核验。上层四份共同证书均实际完整读取，保留它们的四份 J，终端及外物未进入此 J。 [选择的 E4/E7 实物及逐项对应](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_STOCK_C_R2_SAME_RUN_LOWER_BOUND.json)

四角色各须读取驱动 72,802、解释器 107,312、实际实现授权原文 24,555 字节。W 在 R61 校验之前退出，只有 P/H/L 每个另计 R61 原文 8,792 字节。合计 **845,052 字节**。重新读取 `runtime_certificate` 外其它未列的原件以及真正认证不冲减以上原独立读取。单案原 Policy 与 Approval 总长 S 在各角色均实际经过，至少计 `4S`。自 P 已生成的完整原 Claim 中，H 和 L 各读 `C+2S`，其中 C 为完整文件去除两份 Hex 字段所装正文之后的实际字节。W 不读该 Claim，共 **`8S+2C`**；全正常图的 `10S+3C` 不用于这里。P/H/L 读取 B，给 W 只计 `B−131888`。这得到同一故障前缀的保守下界：

`R2_body ≥ 4B−131888 + 845052 + E + 4J + 8S + 2C`。

所有实体的正文按各实际独立读取计。正文下界没有加哨兵、有效读失败的请求、实际文件元数据和外部终结。同一物理读若已经合法承担两个义务，必须有明确的原路径、身份、版本、读位置和可靠可观察边界。选择上述冻结重复读和独立外部读时，这些事实分别出现。 [原 read_input 准入和读取计费](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:130) · [R61 字节及所属阶段](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:327) · [已核低费用同读的实物范围](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_SOURCE_GUARD_AND_REREAD_BUDGET.json)

### 批准对的最低输入

使用冻结 `RESOURCE_NAMES`、`RESOURCE_UNITS`、各资源的必需字段和最短数值表示构造长度下界，省略其它 Policy 必需字段与额外对象。R1/R2 的正值用单字符 1，R3 的 Job、读者、角色、队列等保留给定最小值，R4 必需新目录取 2。R5/R6 的最小正值和联合值满足已知总和。R7 给各产物一个最小正值，Witness 取 2 来容纳 `failure_reserve_bytes=1`，R8 保留冻结时限整组。各行还要写原精确名称、单位、R1–R8 编号、`APPROVED` 和 `approved_limit` 原键。对这八行，最短紧凑 JSON 长度分别为 **414、446、367、191、453、290、515、380**，组装 `resources` 顶层得 **3,079** 字节。只用 `approved=true`、当前 `SCENARIO`、64 个十六进制字符的完整 Policy SHA-256、`runs=1`、`automatic_reruns=0` 的 Approval 形状得 **179** 字节。该对只是字段体量下界，未构造可运行 Policy 或批准。非紧凑空白、额外值和其它所需字段只能增费。最短表示均由独立内存序列化核对。故 `S≥3258`，以 `8S≥26064` 计。 [冻结资源名称、单位与配置值](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:269) · [旧真实 Approval 原门](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:208)

### 数值结论

所有行先给 C 和额外费用取零。这进一步偏向候选。无缓存对照沿用同一旧布局中的 66 项来源与 E7，并非声称正式四角色加载已经移除缓存。已有缓存的 E4 取相同物理字节口径。表中超额是这些**指定前提下的下界**，和 R6/R7 的保守预留合并否决不同。 [旧两组必要项及真实采集范围](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_STOCK_C_R2_SAME_RUN_LOWER_BOUND.json)

| 条件 | B / E / J（字节） | 已扣 W 末项、R61 和 Claim 后，先不计 S | `S=3,258` 时最小账与超额 | `S=128,000` 时最小账与超额 |
|---|---|---:|---:|---:|
| 116 项 C 盘实际缓存清单与 E4 | 3,279,344 / 20,676,704 / 25,251 | 34,608,248 | **34,634,312，超 1,079,880** | **35,632,248，超 2,077,816** |
| 66 项无缓存反事实及 E7 | 1,984,226 / 24,829,832 / 13,623 | 33,534,392 | **33,560,456，超 6,024** | **34,558,392，超 1,003,960** |

若在无缓存布局中只拿剩余 20,040 字节给 S，得 `S≤2505`，与原最小字段体量冲突。对最大 S，改为更早拒绝且把 W 在共同清单实际取得字节单列为 t 时，两个旧模型仅容许 `t≤1,069,640` 和 `t≤848,378`，其它新增均取零。这给出能否更早收口的具体条件，但不能以提前失败或更小的合法子域替换原完整故障合同。要覆盖上述边界，需改用可证明的同读来源认证、减少必须独立核验的对象集合，或有经过审批且同等能力的其它节省。 [已核同一返回的复用前提](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_CPYTHON_VERIFIED_SOURCE_READ.json) · [源守护与重复核验的实际费用](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_SOURCE_GUARD_AND_REREAD_BUDGET.json)

## 3. 正常 C 终端同形态下另有来源再读

旧普通 `pinned` 读取拒绝有固定 stderr 原件。其冻结源行号序列为 `1344,1339,1311,1278,251,157,141,116`。在固定 LF 源码的实际字节上逐项从零点累加到对应行尾，得到 `72,802 + 72,726 + 71,171 + 69,810 + 13,230 + 7,423 + 6,666 + 5,559 = 319,387` 字节。若具名 W 仍走这种正常的独立 C 格式化、每帧实际单独重开并读取到源码行，则这部分还要独立付实际读请求。旧 C 终端的逐开读方法在其它原形状的组件已有证据。此处只移植已验证的源码前缀公式，未启动终端、没有证明实际 W 格式化必然完整。缺行、CRT 回退、读被拒绝或记录裁定未知时，要据真实行为计费并保留证据责任，不能借“缺失诊断”宣称合格。若这 319,387 适用，上述最低 S 下的两个超额分别至少扩到 **1,399,267** 和 **325,411**。 [具名 W 普通原始 stderr](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_SOURCE_READ_LOCK_FAILURE.stderr.raw) · [每帧重开读取的原始核验](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_DEFAULT_C_LATE_RECEIPT_TERMINAL_AND_R2.json)

这两类读取在源集成验收中要分账。已有同读组件只验证 `open_code` 将同一次经核 bytes 交给 compile。默认 C 终端取行通过各帧的普通 `io.open`。即使目标是同物、字号和版本均符合原 pin，该组件也未证明终端沿同一返回字节取行。要将上述尾部费用转为零增量，还需有具体的等价源码获取、错误行为和真实读取见证。 [现成编译读验证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_CPYTHON_VERIFIED_SOURCE_READ.json) · [原 C 取行路径及分块实证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_DEFAULT_C_LATE_RECEIPT_TERMINAL_AND_R2.json)

## 4. 同一故障图的其余资源结算

R2 下界在实际原件存档和 S 收尾前已失败。以下分项保留实现等价替代所需的完整开销。采用 9 帧已发、W 尚未 READY、L/H 将错误转给 P 的具名顺序时，仍以**真正在场的原物**和**实际异常形状**计。`h` 为 H→P 故障帧实际写量，`w,l` 为 W、L 实际终端量。以前 R6 的固定部分为 P 表 735,250、外部 CC02 候选单写 132,096 和 9 帧 67,924，合 935,270。令 `k` 分别为 W 直接单写、直接写加转发、S 管道中继加持久化所需的相对新增原文写数 `0,1,2`。实际 P 文件有差分 `ΔP`，其余外部费用 `Δ6,Δ7` 各按已实证的用途加入。 [原 EOF 首到 R6/R7 条件账](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_W_SOURCE_EOF_FIRST_R6_R7_LEDGER.json) · [W 具名三条留存路线](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_W_EOF_FIRST_WRITER_LIFETIME_AND_CAPTURE_COST.md)

| 资源 | 同段费用边界 | 仍须提交的证据 |
|---|---|---|
| R1 | 可列 P、H、L 的本地控制、已确认的故障 Stop、观察时钟及在途事件。一次进程创建阶段与停止阶段各有原次数门。 | 外层 S 的实际控制调用及失败条件，独立角色和额度。 |
| R2 | 前述源和原件下界已超。CC02 合同若确需同案保存和回读，既有候选所列部分至多按 `3S+4M` 留额，完整 CC01 域为 400,384 字节。 | 按同一次读取的唯一物理证据决定可否同读，另计 S 的加载与批准、read/EOF、终端源码、原料回读和实际文件级操作。S 所选 16 个进程末态操作是次数维度。 |
| R3 | 原模式 P 持对象，若用独立 S 观察 P/H/L/W 各一柄，外层同切面至少四项。若加真实 H/L 取消线程且同时持有，至少六项。 | 指定 G4 源守护、访问柄、读写缓冲及 Job 查询柄的角色、同时占用和实际释放证据。 |
| R4 | 具名故障原物、S 及实际批准若要使用新槽，按每个实际排他目录项计。 | 实际候选择的同案归档、必要临时输出及失败留存路径。 |
| R5 | 已证明各进程峰值、整树峰值和外层的不同时点应区分。 | 全部真实私有提交、工作集、加载与收尾峰值。 |
| R6 | `935270 + h + l + (1+k)w + ΔP + Δ6`。取旧样例 (h=986,l=49028,w=2532,k=1) 且差分零，得到已有 **990,348** 字节底账。 | 真实 H/L/P 输出、W 文件独立闭合、见证写入、帧形状差分、EOF、授权和独立末态。 |
| R7 | 保留已列具名布局和 W 一份原文时用 `995346 + w + ΔP + Δ7`，以旧样例给 **997,878**。 | 独立权源、同案 M、份数、临时正本、立刻文件读回及所有同时保留物的峰值。 |
| R8 | W 断点、L/H 失败、P Stop 状态、实际 P/H/L/W 退出及 S 发布各自需要同域边界。 | 严格时限的实际证明及失效持久状态。只提高额度不能认证同对象终结。 |

表中 400,384 是指定 CC02 调度的归档额外请求预留。当前示例两案早拒绝与这个后续 Native/W 故障域是不同运行，不能把它当作已经发生的费用。此表也没有把 765,099 字节独立晚 Receipt 样例加入 W 的故障输入。若新源计划能走通 R2，再绑定真实同形状错误和 R6/R7 的差分；不将旧规划底额当成反证实际消耗。完整 R1–R8 额度保持待审。 [CC02 归档的真实费用前提](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r63/R63_CC02_QUALIFICATION_AND_RECOVERY_PROOF.json) · [原八类资源合同](D:/毕业设计/research_g2_dsat_implementation/2026-11-17_r59/R59_EIGHT_RESOURCE_COST_AND_APPROVAL.json)

## 5. 裁决

`STOCK_C_FOUR_ROLE_LATE_SOURCE_FAILURE_PREFIX_R2_EXCLUDED_UNDER_NAMED_CERTIFICATE`。完成冻结代码时序、最小字段和具名同轨迹统一账。下一项只测试是否存在**满足同一来源及失败语义**且能减少已列独立读的实际候选。须把相同物理文件、版本、原读取结果与失败保全责任一次绑定。能缩窄的受信复用只按已核行为入账，至少分配相应 R2 缺口和其它真实开销。两案早拒绝的实际角色决策仍未收到，正式 Grant、工程变更、真实原件、Job 和回归均未进入。 [已有角色审签](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FORMAL_ROLE_BINDING_REQUEST_V1.md) · [受信已知路径和共享计划的旧裁决](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_LATE_READ_COVERAGE_AND_SOURCE_LAYOUT.md)
