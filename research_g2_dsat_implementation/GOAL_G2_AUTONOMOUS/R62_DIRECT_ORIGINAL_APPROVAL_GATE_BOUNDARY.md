# R62 完整分支的同物原件与 Approval 阶段门

一次全量写入可同时承担原件落盘和归档正文的费用，前提是经核定的同一物理对象从生成、封闭写端、发布一直延续到读回。已核冻结 R62 的控制路径接受研究根下的 `published/<attempt>/policy.json` 和 `approval.json`。不过，旧 `admit` 在 Approval 门后立即打开路径。只替换文件名或延后外侧发布，无法保证 P 在持久提交后才打开相应对象。完整分支需要由获准的接线证明这段先后。 [冻结路径、读入及阶段门](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:76) · [R63 原件合同](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r63/R63_CC02_QUALIFICATION_AND_RECOVERY_PROOF.json:289)

## 路径检查与原阶段读入

从冻结驱动只提取路径检查的 `Refusal`、`need` 和 `plain_path`，用纯路径表示运行四个字符串对照。未来唯一候选发布目录中的小写 `policy.json`、`approval.json` 都通过。扩展名为 `.raw` 或 `.JSON` 的 Approval 路径得到 `CONTROL_SCOPE`。没有检查或创建这些候选文件。真正读取仍须逐级拒绝重解析、检查普通文件及读取额度，并绑定实际打开的对象与前后身份。

冻结入口先读并解析 Policy，再查八类资源、该角色的 bootstrap 额度、Policy 执行权限和 Approval 参数。第 209 行登记 `approval_raw=EVIDENCE_UNKNOWN`，下一行直接调用 `read_input(args.approval)`。之后才核 S、原文摘要和批准内容。该状态记录在进程内，既有外层无需且无法仅凭这条赋值取得一个可独立认证的发布准许。H_s/L_s/W_s 的参数继续使用同一候选 Approval 路径及摘要，各自进入同样的 `admit`。 [读取至摘要检查](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:179) · [子角色参数与阶段](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:825) · [原四角色阶段与完整 Hex](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FORMAL_INPUT_AND_STAGE_BOUNDARY.md)

## 延迟发布的反例与同物复用的充分条件

记 G 为实际 P 通过原 Approval 上游条件，C_A 为当案 Approval 对象已封闭写端、持久发布且 Commit 得到确认，R_A 为它实际开始的 Approval 读操作。R63 要求阶段门后进行授权捕获和提交，并以可信回证绑定到实际读取。要用提交对象承担本次读入，必须在成功分支保证 **G → C_A → R_A**。

- **仅延后发布。** 假设外侧只有进程在普通调度中获知 G 后才能发布，P 仍用冻结入口。在一种允许的调度中，P 完成 G 后继续执行至打开路径，外侧尚未发布，即 `G → R_A → C_A` 或止于前两步。若目标还不存在，原路径检查发生失败。若为同一空槽，且该空槽已允许读，旧代码能读到稳定的零字节，随后在预期原文摘要或 JSON 检查处拒绝。路径、预先给出的正确摘要和同物空槽都无法强迫外侧先提交。旧入口没有为提交成功留出等待或重读，也不能凭早失败把正式观测升级为成功。此处是原源码和所列调度的反例，没有运行实际 P。 [缺失及读回的路径行为](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:118)
- **发起前写入与阶段授权分别核。** 可以审议由独立权源事先生成其自己签发的确切 Approval 原件，给受信发起者提交预期物理身份和真实摘要。该操作须得到签发作用域允许，已产生的原件保存在不向 P 或保管读者开放的源槽。P 当案的启动批准、命令行中的预期摘要及持久消费均按原合约取得。若直接在出生前把正文开放给 P，则无法证明能力层的「过门才可读」。正常冻结控制流的提前无读性质仍按原源码判定。正式发布、内容读回及归档 Commit 保持在已认证的 G 后。 [R64 的独立用途、签发和阶段读取](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r64/R64_CC02_BOOTSTRAP_GRANT_DRAFT.md:19) · [明确生成权限和最终摘要顺序](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_EPOCH_APPROVAL_DEPENDENCY.md)
- **单物接线的充分条件。** 各角色各有合法生成的对象，Policy 和 Approval 继续分开。先封闭所有原写能力并核原对象的卷、File ID 和完整长度。Policy 按原流程先有独立许可、持久发布、Manifest 和 Commit，再消费并启动 P。Approval 的接线须在真正 G 后将 P 留在正文读门外，向获准保管者提供绑定同一 Attempt、真实 P 和 Policy Commit 的阶段证据。保管者据有效许可对已冻结原件做同卷无覆盖发布，核同一 File ID、完整原字节、摘要及持久性，并确证 Approval 提交。只有取得相应提交回证后才继续 P 的有限只读。发生拒绝、到期、部分写、身份改变或未知时保全原有证据，保持原阶段结果。提前 Policy 拒绝不进入这条 Approval 交接。该方案属于条件性工程接线，需要明确审定原件直接采用为归档对象、作用域、发布权限、同步和成功／失败时限。现有只读证据仅支持此前合成物的同 File ID 发布。 [R63 读取和恢复对应关系](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r63/R63_CC02_QUALIFICATION_AND_RECOVERY_PROOF.json:300) · [同物发布实证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SCOPED_WRITER_V3_ACTUAL_DECISION.md)

两份 `source_file_identity`、`archive_file_identity` 字段可以在纸面绑定同一个物理身份，但都必须按各自阶段确证，字段仍完整保留。对每一子角色，实际路径和读柄仍须在该角色的自己门后获准。P 的过门并不证明子角色的过门。若采用能力层隔离，子角色出生前的 `SOURCE_AND_PLATFORM_LOCK.json` 含原 Approval Hex，同样需要限制其实际读取途径。冻结驱动未包含这段外侧接线。已有两文件 CC02 申请只覆盖两个 Policy 早拒绝，R62 ABI 的三源码申请也没有扩展 Authorization 行为。本轮未申请、修改或执行新的接线。 [原 Manifest 两项身份](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r63/R63_CC02_QUALIFICATION_AND_RECOVERY_PROOF.json:526) · [现有早拒绝工程范围](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_EARLY_SUPERVISOR_AND_TWO_FILE_APPLICATION.md) · [ABI 范围](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_DIRECT_ABI_SOURCE_AUTHORIZATION_REQUEST_V1.md)

## 仅省一份原件的容量后果

固定前轮具名容量证书的 `S=128000,C=761,M=4096,Q=32,U=0` 与其它预留。令 p、a 分别为 Policy、Approval 实际长度。若只有一类物化仍保留一次额外全文写入，额外 R6 就是它的真实长度。此前依据冻结字段给出的下界为 p≥3,079、a≥179。本轮只用冻结 `SCENARIO` 和五个硬性 Approval 字段重新计得最短紧凑 JSON 179 字节。该数据只用于内存宽度，未生成权源、原件文件或实际批准。 [冻结批准字段](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:208) · [两类原件字段下界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_W_LATE_SOURCE_FAULT_UNIFIED_R1_R8_LEDGER.md) · [这组预留的 14 字节余量](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_LATE_RECEIPT_INPUT_ARCHIVE_JOINT_BUDGET.md)

| 局部同物安排 | 尚须另计的原件全文写入 | R6 最少超出当前预留的金额 |
|---|---:|---:|
| 仅 Policy 采用同物 | a≥179 | 165 字节 |
| 仅 Approval 采用同物 | p≥3,079 | 3,065 字节 |
| 两者均同物且各写一次 | 0 | 原具名余量 14 字节，阶段交换与权源费用待计 |

若两个归档对象在 R7 上也确实就是此前的原件，同时只有这些物理对象和原有内联记录在场，原 A 共存项可由 `4S+C+M` 降为 `3S+C+M`。这项最多省 S 的量属于 R7；没有减掉旧 R6 仍要支付的那一次原件接受写。阶段准许、发布证明和实际读取回执仍需按真实载体及各资源单位合计，R63 两个身份字段与完整原件义务均保留。整个晚回执分支的实际可达性及可签发资源仍待证。

`R62_DIRECT_ORIGINAL_REUSE_CONDITIONAL_APPROVAL_GATE_BARRIER_REQUIRED`。下一项是审定正式完整分支的 P 阶段发布屏障与子角色各自读权限的确切作用域，再重算是否能在固定的 R6/R7 下保留原验收。CC02 主线现有可决定事项仍是两项真实角色确认。本轮仅做冻结源码 AST、四个纯路径字符串和内存计费，未读取正式原件或运行目标。 [当前审签入口](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/HUMAN_APPROVAL_BUNDLE_CURRENT_V1.json)
