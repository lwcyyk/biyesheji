# R62 末态账本缺失时的恢复许可前置见证

冻结 R62 已经在 L_s、W_s 的恢复许可之前同步写入触发它的 `P_RECEIVED_CHILD_FRAME`。**如果正式监督者能独立取回完整、同一对象的原 Witness 前缀，缺少对应触发行就能排除 P 发出该恢复许可。** 这个判据可覆盖 P 早于末态所有权账本写入而终止的部分失败。行存在只证明原文曾被接受到相应位置，仍不能倒推同步成功或许可已发。 [原事件写入](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:447) · [原末态账本判据](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_APPROVAL_UNREAD_WITHOUT_RESUME.md)

## 把原来的前置记录用作否定证明

`Evidence.event` 持写锁，将一整条规范 JSONL 写到原 Witness，要求返回长度准确，再执行 flush 与 fsync。它只在上述步骤成功后更新确认前缀并正常返回。在 P 的接收循环，第 1170 行同步执行该函数，然后才进入第 1172 行起的角色校验和后续恢复分支。L_s、W_s 的唯一 P 许可写分别在第 1183、1200 行。发送发生前还要完成实际身份、归属及原生响应等各自检查。因此，在保留冻结源、实际已验载入、独占端点及无替代恢复路径时：

| 角色 | 发送或调用恢复前必经的原 Witness 行 | 无该行可支持的限定结论 |
|---|---|---|
| H_s | P 持 `writer` 构造 Native。P 的正式 `spawn(H_s)` 须从 `CreateProcessW` 成功返回，期间先为这次 API 完成写入 `P_NATIVE` 成功行。随后还需完成对象检查才会到 `resume`。 | 找不到 P 的 `CreateProcessW` 成功前置行，可排除 P 已恢复 H_s。原生出生调用在它自己的 Witness 之前发生，因此 H_s 的出生仍可未知。 |
| L_s | 原 `P_RECEIVED_CHILD_FRAME` 内层为 `CHILD_SUSPENDED` 且 `body.role=L_s`，后续还要核 H_s 为空转发链的实际来源。 | 缺这个触发记录类型，可排除 P 向该案发送 `RESUME(L_s)`。 |
| W_s | 同类触发行的 `body.role=W_s`，合法进入该分支还要核实记录源 L_s 及经过 H_s 的转发链。 | 缺这个触发记录类型，可排除 P 向该案发送 `RESUME(W_s)`。 |

H_s 的判断来自原调用先后。Native 先执行 `CreateProcessW`，登记返回对象与记录，再调用 `self.evidence.event`，最后才把成功返回给 `spawn`。前置记载缺失而系统已产生挂起子进程是一条允许的失败。对 L_s、W_s，必须使用**发送前的接收触发行**。发送后才写的 `P_NATIVE(WriteFile)` 本身可能因见证失败缺失，先前模拟已经复现动作发生而许可标志仍为假。 [P 绑定真实 Writer](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1089) · [Native 后置调用见证](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:557) · [P 的两条同步先后](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1160)

此结论需要在停止闭合后从真实原 Witness 取证。作用域包括以下条件：

1. 外层能将原 Witness 的实际文件身份和已授权 Attempt、P 的真实出生及确切源码绑定起来。必须验证是初次独占建立的同一份工作原物，无替换、覆盖、截断或后继写者。不凭末态同名文件的存在或序列化长度判定。
2. 已确认本案 P 及可能的授权路径结束，任何仍在途的写和其他写端已结清。持久前缀的保全模型必须保证此前成功 fsync 的原记录仍可完整读回。崩溃后的前缀缺失或完整性未知时，排除证明不成立。缺少最后一份账本本身不破坏这条完整性，但也不补出完整性。
3. 从精确的 JSONL 文件读取全部相关记录，绑定正确的控制器及运行上下文，并区分完整行和未确认的尾部。只能在已知没有截掉任意成功持久行时使用缺行证明。部分尾部字节、原始文件以及已接受的其它调用证据继续保留。没有证据确认的文件删除、目录持久化失败或提前采集仍保留 `UNKNOWN`。

经上述证据排除许可或直接恢复后，目标角色在连续的密封挂起模型下无法进入自己的 `admit`。因此它的 Approval 可登记 `UNREAD`。对 H_s、L_s 还能排除由该角色执行的下一代创建；该角色本身可能已出生，R3、关闭、实际退出时点及外层总时限仍需独立证据。若看到触发行，但缺后续授权事实，保持恢复和读取结果 `UNKNOWN`。 [已证未恢复的范围](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_APPROVAL_UNREAD_WITHOUT_RESUME.md) · [原生挂起出生与根清理](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_W_BIRTH_AND_JOB_ATTACHMENT_BOUNDARY.md)

## 原函数的内存对照

从冻结 AST 提取 `Evidence.event` 与必需的 canonical、Refusal、need，文件写、flush 和 fsync 都使用内存替身。其余前置和两条许可语句通过原 AST 核行号与执行顺序。对照使用一条 **173 字节**的合成 W_s 出生记录，未创建进程、实际 Witness、权限对象或输入文件。

| 分支 | 内存中可读正文 | 模拟持久正文 | 事件函数回到许可判断处 |
|---|---:|---:|---|
| 容量拒绝于写前 | 0 | 0 | 否 |
| 正文完整接收，模拟 fsync 随后失败 | 173 | 0 | 否 |
| 写入、flush 和模拟 fsync 全部成功 | 173 | 173 | 是 |

最后一行到达的是许可判断入口，实际角色和 Job 等约束还须成立。中间一行直接说明可读的完整 JSONL 行不足以确认许可，可作为只观察文件内容时的反例。该模拟只证明原 Python 的先后和失败返回，不用于替代真实存储设备、目录同步或断电验证。

## 费用与真实执行

如果已取得经过实际保护和终结观察的同一 Witness 原物，可复用已经计费的正文留存，无需照抄事件独占原文。若正式要求外层新增一次完整回读，应单独预留真实最大长度加哨兵，例如旧具名 **385,421** 字节 Witness cap 对应至多 **385,422** 字节请求；该 cap 仍是已列条件计划，实际需核获准范围。不能把这次回读藏进某份旧末态账本的预算，也不能从已发未知推断零字节。角色已证未恢复时，排除的仅是它后续 Approval 正文读取和在已证树中的派生过程。真实已经产生的 Witness、创建、状态查询、外侧身份与停止费用均保留。原两案预 Writer 早拒绝保持其独立原文和阶段合同。 [旧 Witness 容量条件](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_WITNESS_RESERVE_INTERLEAVING.md) · [R59 正式资源单位](D:/毕业设计/research_g2_dsat_implementation/2026-11-17_r59/R59_EIGHT_RESOURCE_COST_AND_APPROVAL.json:191)

`R62_PRERESUME_FSYNC_WITNESS_NEGATIVE_PROOF_CONDITIONAL`。静态条件已闭合。正式下一项是核定外层在 P 提前终止时如何持续保护、取得并独立认证同一原 Witness，确认完整性条件后才能使用上述否定推论。现有源码和执行权限未变，未读取实际 Policy/Approval、创建进程或运行目标。 [当前审批入口](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/HUMAN_APPROVAL_BUNDLE_CURRENT_V1.json)
