# R62 既有产物对 Approval 读取的证明范围

本轮核对 P 的内联原件与三个角色已计的业务帧，并用冻结 `read_input` 运行两组受控内存对照。准入后的真实业务帧有条件证明发帧角色已读取且通过 Approval 校验。文件物理身份与外层阶段准许仍需独立证据。现有失败记录无法在部分分支区别「收到零字节」与「已读到完整正文后身份校验失败」。 [原阶段放行责任](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_ROLE_APPROVAL_RELEASE_AND_READ_EVIDENCE.md) · [冻结实际读取和摘要门](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:130)

## 可以复用的成功证据

以下推导要求已经核定实物进程、冻结源码及其运行时、确切发起参数、通道所有权，以及 P 实际接受的消息身份和序号。父子发起参数中的 `--approval-sha256` 还要绑定真实独立批准。在这些前提下，完整成功经过 `admit` 蕴涵该角色对其实际返回的 `approval_raw` 执行过精确 SHA-256 比对，并通过作用域和 Policy 摘要校验。借摘要推回原文相等另依赖抗碰撞承诺。 [实际内容门](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:208) · [传给后继角色的参数](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:825)

| 已验收的既有证据 | 该证据的正向推论 | 继续需要的绑定 |
|---|---|---|
| P 的完整 `SOURCE_AND_PLATFORM_LOCK.json` 经已验 P 在成功准入后产生并独立回读 | P 已通过准入，该文件的 `original_approval_hex` 恢复 P 实际接受的全部原文 | 实际 P、确切写对象、独立权源及归档 Commit 与物理原件 |
| H_s 的 `CHILD_SUSPENDED(L_s)`，P 验证直连身份和挂起对象 | 发出报告的 H_s 已通过准入 | L_s 此时仍在出生观察阶段，报告正文中的 L_s 尚未证明读取 |
| L_s 的 `CHILD_SUSPENDED(W_s)`，P 验证经 H_s 的转发及 L_s 身份 | 发出报告的 L_s 已通过准入 | 正文中的 W_s 尚未证明读取 |
| W_s 的 `WORKER_READY`，P 验证两层转发及实际 W_s 身份 | W_s 已通过准入并抵达原 Worker 等待区 | 实际进程、独立批准、读对象与状态证据 |

从冻结源码可见，P 先把接收帧写入 Witness 并加入子报告，随后才校验分支身份与嵌套关系。单独一条已写的 `P_RECEIVED_CHILD_FRAME` 可能随后被拒绝。验收要核对原校验成功的控制轨迹及实际对象。旧 `BOOTSTRAP` 收包发生在 `admit` 之后，其业务认证不能倒过来提供阶段门前的放行凭据。已有成功记录均不能回填本来发生在解析前的许可。 [P 的先记录后验收](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1160) · [H/L/W 具体发帧位置](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:884) · [角色分派](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1276)

## 冻结读取的两组内存对照

只从原 AST 提取 `Refusal`、`need`、`read_input` 和用来算宽度的 `canonical`。路径与文件流均为内存替身，正文为与项目输入无关的固定 22 字节。调用未及真实 Policy、Approval、Windows 文件权限、项目主程序或测试入口。

1. **只核路径前后属性不足。** 两个对照的路径前、后 `stat` 值相同，模拟流实际承接的对象身份分别为 21、22。两流返回相同字节。冻结函数两次都请求 23、返回 22，所得字节及 SHA 完全一致。代码调用前后 `path.stat`，不从已打开的流核其物理身份，也不返回 Volume 或 File ID。这组对照只说明给定读入接口及其信任边界存在证据不足，不推断已保护目录实际发生替换。若在同案真实持柄、名称空间及存续期条件下能证明每次打开只会解析到唯一批准的 File ID，才可把既有成功帧与该原件关联。 [原前后检查](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:130) · [真实只读句柄组件](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_CC02_READ_HANDLE_HANDOFF.json)
2. **同一拒绝状态可对应不同实际读量。** 一条对照请求 23 后返回 0，路径属性不变；另一条请求 23 后返回完整 22，后段路径身份变化。原函数都在同一位置抛出 `SOURCE_IDENTITY_UNKNOWN`。冻结 `admit` 调用前仅设置 `approval_raw=EVIDENCE_UNKNOWN`，`approval_observed_bytes` 在调用成功后才更新。这两条情况下都不进入成功更新，也不构造角色 Meter 或业务帧。初始记录里原件引用不可用，阶段记录不包含该次返回量或文件身份。由此仅凭该拒绝及状态不能推出未读。类似地，`RAW_CAPTURED` 先于 `APPROVAL_PIN` 校验，不能据此确认获准原件。 [更新次序](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:209) · [原失败证据字段](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1295)

这两个边界支持一种有限复用。正常成功分支可以使用已付产物来证明相应角色的事后读入条件；真实打开对象、授权有效性、阶段放行及完整性仍由其对应权源提供。缺这些前提，或者在发帧前停止，则不能根据缺帧填写未读、已读或恢复成功。需保全独立可核的实际读量／原物，或在获准失败合同下明确记录 `UNKNOWN`。现有早拒绝两案的阶段和证据合同不变。 [R63 实际读取条件](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r63/R63_CC02_QUALIFICATION_AND_RECOVERY_PROOF.json:319)

## 在旧帧附一个物理身份字段的追加费用

对照保留原成功路径的传输与持久格式。给一条具名角色消息的非空正文加入 `"approval_file_identity":"<48 hex>"`，以冻结 compact ASCII canonical 计，净增 **76 字节**。这只是一项真实卷和 File ID 的表示宽度，完整读回证明还须覆盖更多事实。冻结的 Hex 转发每层把正文差额翻倍。设原始发帧的净增为 d，转发层数为 h。已列传输差额为 `(2^(h+1)−1)d`。P 写接收 Witness 的 Hex 和解出记录增 `(2^(h+1)+1)d`，`stdout.raw` 增 `2^h d`，身份文件保存的该角色解码报告再增 d。因此这些已有分支合计增加 R6 `(5·2^h+1)d` 及 R7 `(3·2^h+2)d`。已用冻结 canonical 对三个深度逐一复算。 [原转发](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:944) · [P 接收 Witness](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1167) · [原始输出及身份文件](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1236)

| 添加身份字段的位置 | 转发层数 | 具名累计写入新增 | 具名共存正文新增 |
|---|---:|---:|---:|
| H_s 直发 | 0 | 456 | 380 |
| L_s 经 H_s | 1 | 836 | 608 |
| W_s 经 L_s、H_s | 2 | 1,596 | 1,064 |
| 三个角色各添一次 | — | **2,888** | **2,052** |

旧晚回执的 R6 具名余量 14。保持全部这些持久格式时，光 W_s 这一项便超 **1,582 字节**。表内仅计有源码依据的这些分项，未计额外 I/O 记录、字段对应真实操作、失败分支和鉴别开销。此计算排除直接扩充已付业务帧的具名方案；未把正向推论或长度表提升为正式批准。 [原 14 字节条件](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_LATE_RECEIPT_INPUT_ARCHIVE_JOINT_BUDGET.md)

`R62_EXISTING_ADMIT_SUCCESS_WITNESS_CONDITIONAL_PHYSICAL_AND_FAILURE_EVIDENCE_OPEN`。下一项应锁定真实端点、同一物理读对象和失效窗口的独立观测范围，确定可复用的成功证据以及前置失败仍需实测的读入或 UNKNOWN 条件。当前代码、容量、角色和运行授权分别待审。本轮只读冻结源码、运行内存替身和序列化算式。正式目标、原件及审批包未操作。 [现有审批入口](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/HUMAN_APPROVAL_BUNDLE_CURRENT_V1.json)
