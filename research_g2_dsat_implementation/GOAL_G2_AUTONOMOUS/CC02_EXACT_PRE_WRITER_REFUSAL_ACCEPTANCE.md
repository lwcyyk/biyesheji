# CC02 两案预 Writer 拒绝的验收判据

冻结 R62 的 `admit` 在四处使用 `RESOURCE_LIMIT_NOT_APPROVED`。两案只接受成功读入并解析该案 Policy 后，`len(rows) == 8` 为假的拒绝。错误名、子进程非零退出、`RAW_CAPTURED` 和 Approval 的 `UNREAD` 均可出现在别的失败分支。本次以冻结源码和合成数据核验该区分，未读取待用种子或执行正式两案。 [冻结谓词](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:182) · [两案实施申请](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_EARLY_SUPERVISOR_AND_TWO_FILE_APPLICATION.md)

## 原检查及同状态反例

| 冻结基线位置 | 同名拒绝的前提 | Policy 记录 |
|---|---|---|
| 第 183 行 | 未给出 Policy 入口 | 尚未读。 |
| 第 191 行 | 解析后的资源行数不等于八 | 已读。两案唯一预期位置。 |
| 第 193 行开始的调用 | 行数为八，某一行的固定字段、批准状态或实际额度条件失败 | 已读。 |
| 第 200 行开始的调用 | 前两项资源检查通过，但本角色初始 I/O 或读取字节额度不为正整数 | 已读。 |

取两个独立构造的 UTF-8 策略。甲为 `{}` 后附 37 个 ASCII 空格。乙为 `{"resources":[{},{},{},{},{},{},{},{}]}`。两者均为 **39 字节**的合法 JSON。甲取默认空列表并在第 191 行拒绝；乙有八项，第 1 项缺 `resource_id`，在第 193 行为假。两者在原 `main` 的第一叶都给相同类和同名错误，第二叶的 `policy_raw=RAW_CAPTURED`、`policy_observed_bytes=39`、`approval_raw=UNREAD`、`approval_observed_bytes=null` 和 `writer_received=false` 也一致。原 `main` 在这两个分支都走两叶异常组。丢弃 traceback 中的实际谓词位置、又丢弃被绑定的实际原文时，该投影无法归因。已用标准 JSON 解析核验这对人工数据的长度和资源行数，原驱动仅用 AST 静态检查。 [原异常组附加状态](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1293)

## 两案验收顺序

| 需要确认的事实 | 可用于该事实的证据 |
|---|---|
| 拒绝前的实际内容 | 同一 Attempt 的 Grant、Manifest、Commit、一次 Handoff 和 Launch Ack。通过实际发布对象、P 的同对象读取、正式 `READ_ACK` 及已核 `ALLOW_PARSE` 将原字节绑定到该 P；校验两案分别匹配各自 7 字节及固定摘要。独立恢复端从对应受保护槽实际读取原字节。 |
| 原谓词归因 | 派生源码冻结后，从 `admit` 的 AST 唯一定位 `need(len(rows) == 8, "RESOURCE_LIMIT_NOT_APPROVED")`。验收该版保持原解析和检查顺序、使用核验后的同一缓冲、早拒绝辅助代码不替换原拒绝点，并禁止以读回回执代替实际拒绝。运行时以同一 P 的完整诊断中第一叶的 `admit` 帧和该版源码位置核对，或以事先审定、同等绑定的执行证据核对。当前基线第 191 行只定位原版，派生行号在冻结后再取。 |
| 原阶段和进程终点 | 保留第一叶与 CC01 状态叶、完整原始 stderr、端点 EOF、实际同柄退出及原清理和时限。可核定的原状态应包含预 Writer 拒绝、Policy 已捕获 7 字节、Approval 未读且无观测字节、Writer 未收到。再用已核代码的排他路径和实际外层进程/资源证据确认 Writer、Job 和后续业务动作均未进入。 |
| 外层独立恢复结果 | P 的本地 `archive_reference_status=UNAVAILABLE` 和 `recovery=EVIDENCE_INCOMPLETE` 是保留原 `main` 时的预期局部状态。该局部结果与外层取回原件可以同时成立。外层按 R63 完整绑定链及实际恢复原字节单独裁定。 |

理由可由原分支直接复核。R63 两份已登记的 7 字节见证均解析为缺 `resources` 的字典。只要真实运行使用同一字节、经核定的派生源维持 Policy 入口非空及原谓词，且已观测确实到达该原异常，原行数判断必为假。第 183 行无输入失败由实际读回链和入口前提排除，另外两处同名检查位于第 191 行之后。第 191 行位于 Approval 读取和返回 `admit` 之前。解析前回证确认读取或解析许可，本身不能确认子进程已经接收许可、执行解析或抛出预期错误。 [R63 两份既有见证与恢复条件](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r63/R63_CC02_QUALIFICATION_AND_RECOVERY_PROOF.json:320) · [三帧与持久许可边界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_EARLY_ATTEMPT_REVIEW.md:35) · [角色入口](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1276)

若完整诊断可核且首失败位置对应其他谓词，则按实际失败验收，保留 stdout/stderr 原件。若缺诊断后缀、来源、真实 P 读取或实际终点，则该案完整尝试按已有合同留作 `INCOMPLETE` 或 `UNKNOWN`。已确认的保管与消费事实可独立保留。分支定位可以直接复用已计费保留的完整原始 stderr 和已签派生源定位，条件是独立验收端确实有这些输入和读取额度；原原件、隐式源读取、读回副本及新增持久记录均按原合同计费。本次先核验语义，不增加实际 R2、M 或输出额度，也没有编写运行时验证代码。 [R63 完整恢复](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r63/R63_CC02_QUALIFICATION_AND_RECOVERY_PROOF.json:328) · [保管、消费和完整尝试的原分层](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_LOST_LAUNCH_ACK_RECOVERY_PREFIX.md)
