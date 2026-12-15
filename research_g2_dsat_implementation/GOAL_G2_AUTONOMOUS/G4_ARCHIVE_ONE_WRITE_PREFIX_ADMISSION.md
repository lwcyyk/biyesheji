# G4 单次写入与可确认的归档前缀

## 裁决

现有 R56、R47 和 R62 接口无法直接满足具名归档路线的要求。R56 的同步追加能力有明确边界，现有接线缺少四角色的准入前读取事实，逐打开采用原 JSON 包装也超额度。R47 的标准流路径会先传输、再以 Base64 写入证据。R62 的 P 证据写者则在准入后才出现。只换编码或调用已有写接口都无法闭合事实来源、实际写入和崩溃后的确认。具名路线沿用四角色 372 次归档打开、每次打开后的正返回压缩样例 5,574 字节及继承的 R6 尾部留额 7,970 字节。所有数量按这一具名范围裁决。 [原归档计数及压缩样例](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_ARCHIVE_ROLE_BOOT_AND_CONTINUITY.md) · [尾部 R6/R7 留额](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_AUTHENTICATION_AND_FAILURE_RESERVATION.json)

## 实际宿主能承担的义务

| 路径 | 源码显示的职责 | 具名否决 |
|---|---|---|
| R56 `Evidence.append` | 写 `H_WITNESS.jsonl` 的规范 JSON，先计未确认请求，等待实际 write、flush 和 fsync，随后推进内存确认前缀。未知前缀禁止续写。 | 启动与收集合同专供 R53 局部场景。现有事实源是子进程的三根标准流、原生查询和指定终态产物，缺四角色每次归档打开的前置绑定。原格式的每条最短记录已要 22 字节。 |
| R47 `OutputController.drain` 与 `append` | ReadFile 收取已启动子进程的标准流，逐块记录接受、持久化与已发布前缀。原始字节以 Base64 放进规范 JSONL，含序号、前一摘要和当前摘要。 | 属于先传后存的旧协议。即使忽略全部 JSON 外壳以及多块分片造成的对齐损失，二次写的具名费用已超。接收到子流也不能自行认证准入前读取与实际源对象。 |
| R62 P 的 `Evidence` 与四角色标准流 | P 在通过 `admit` 后创建证据写者，只接受八个固定产物。父方可在恢复子前启动读线程，原协议仍按角色、nonce、消息和阶段解释。 | 代码读取已经在写者创建前发生。复用 P 或子标准流须重新定义早期事件来源、认证和统计，且不能靠目标进程自证自己的最终退出或写入关闭。 |

出处为实际锁定源码。 [R56 入口和追加](D:/毕业设计/auth-lifecycle/scripts/run_r53_local_main_host.py:445) · [R56 被启动应用与参数](D:/毕业设计/auth-lifecycle/scripts/run_r53_local_main_host.py:691) · [R56 晚收集](D:/毕业设计/auth-lifecycle/scripts/run_r53_local_main_host.py:818) · [R47 前缀与 Base64](D:/毕业设计/auth-lifecycle/scripts/run_dsat_poison28_supervisor.py:816) · [R47 实际读流](D:/毕业设计/auth-lifecycle/scripts/run_dsat_poison28_supervisor.py:900) · [R62 入口](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1276) · [R62 最终收据](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1254)

对 R56，调用源中的最短两个有值 JSON 项可取 `{"event":0,"value":0}` 和一个 LF，实际复用原 canonical 函数得到 22 字节。保留每次打开都提交的粒度时，仅这些空壳就需 (372×22=8,184) 字节，超过 7,970 **214 字节**。这已经给每条真实载荷、身份和尾部取零。更少的调用可以改变此账，但必须保留同粒度的可验证持久化前缀，不能直接把角色结束时的批量写当作具有同等观察能力。 [R56 规范编码](D:/毕业设计/auth-lifecycle/scripts/run_r53_local_main_host.py:78) · [同步追加顺序](D:/毕业设计/auth-lifecycle/scripts/run_r53_local_main_host.py:481)

对 R47，若同一组 5,574 字节用原标准流发出并由宿主按原 Base64 合并写，最有利的一次 Base64 数据体也需 7,432 字节。两次累计至少 **13,006 字节**，超 **5,036 字节**。实际拆块、事件壳、摘要、确认、失败和关闭只能增费。在原方案保留两次写计费的条件下，这条旧协议路线关闭。 [R47 写计费与实际发布](D:/毕业设计/auth-lifecycle/scripts/run_dsat_poison28_supervisor.py:836) · [具名两写公式](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_AUTHENTICATION_AND_FAILURE_RESERVATION.json)

## 字节存在与实际 fsync 返回

新建了两个各自仅含两条短 JSONL 的自有文件。两个普通进程均对第一行写入后调用 flush 和 fsync，随后写第二行。一支直接异常式退出，另一支确认第二次 fsync 返回后以相同状态退出。两者都采用 `os._exit(37)`，不走正常 Python 显式关闭。外部观察读回同样的 **59 字节**、相同 SHA-256 和完整两行，退出码均为 37。具体执行分支由各自冻结且实际发出的命令区分，而题设比较的最终文件内容与退出状态无法编码这项区别。两件不同普通文件、角色文件身份与命令都在回证中保留。此次试验核对进程异常式退出后的可读现象，无掉电或物理介质持久性结论。 [原始合成证据](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_ABRUPT_EXIT_IDENTICAL_READBACK_SYNC_BOUNDARY.json)

对同一规范进行纸面比较，前一已确知持久前缀为 (i-1)，记录 (i) 的内容在执行 fsync 之前已经写入。迹一在其调用前结束，迹二在成功返回后、下一项可信观察之前结束。两条迹在可读文件、内容摘要、可解析边界和退出码上可相同。即使记录含有效签名，签名覆盖的是被签名内容，仍不能认证其随后的写入和同步结果。对需要保留实际同步结果的协议，应由独立先存观察者或后继可信记录证明这一步。可见但没有可归因确认的尾部应保留实际原字节和请求范围，状态保持 `UNKNOWN`。这同时适用于字节流解压的完整校验和正确的最后压缩边界。 [R56 确认记录发生在实际 fsync 之后](D:/毕业设计/auth-lifecycle/scripts/run_r53_local_main_host.py:490) · [前缀发布的 R47 因果位置](D:/毕业设计/auth-lifecycle/scripts/run_dsat_poison28_supervisor.py:865)

可以在纸面定义一周期滞后的认证前缀。由唯一写者只在实际同步返回且通过绑定核查后发起后继记录；后继的**可归因完整**记录绑定前一记录的偏移、摘要、授权 Attempt、流与确认事实。任意外部验证者可以确认这个后继所证明的前驱。有限日志的最后一段仍需独立真实确认，或诚实保持未知。该规则不需要重新写前驱正文，但依赖独立的授权、真实观察、写权限、前缀证明与最后收尾。若要求在推进前让别的角色看到已确认事实，必须另计实际传输或读回；R62 未带相应早期信道。任意截断、反例时间、无认证的起始部分和重试都不能消费已知前缀。 [已有独立持有者因果合同](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_TRUSTED_HOLDER_PREFIX_AND_APPEND_BUDGET.json)

## 首个分歧及新增认证的容量责任

已测 5,574 字节来自四份相同正返回轨迹的标准压缩测量，只有具名成功调度对应的尺寸。首个分歧前，实际请求、返回和复用计划若都严格匹配，可独立复核与已签正常计划的可接受前缀。分歧后必须保留本次请求的偏移、请求宽度、真实返回长度、实际错误码、文件与角色绑定，以及已观察原文与未决句柄和退出责任。压缩错误、stdout/stderr 短写、身份或摘要不匹配及未确认副作用分别留证。真实短读只有经严格核准的同版本已签字节和确切区间足以重建时，才有条件避免正文再写；原始异常和不匹配字节不得用计划代替。若中断后的最后一笔只能观察到长度或前缀，记录请求上界和已知字节，完整性继续保持未知。 [现有项目的异常字段义务](D:/毕业设计/auth-lifecycle/scripts/run_r53_local_main_host.py:422) · [R62 诊断字段](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:378) · [失败收入和状态](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_AUTHENTICATION_AND_FAILURE_RESERVATION.json)

以单写为前提，给 372 个片段每个添加 2 字节长度，并各付四份 168 字节的旧签名确认模板，算式为 (7970-5574-744-672=980) 字节。若归档还需要同样大小的一份额外终态 584 字节及其 64 字节签名，剩 **332 字节**。这里已扣此前原轨迹的终态账；648 指新增加的独立归档终态。长度可表示不等于已经授权或取得全部异常上界。若每次打开都附加一份独立、固定宽度的认证标签，在未付任何其它新增项时均摊至多 6.44 字节。每次打开独立存 64 字节 Ed25519 签名的具名路线立即超额。签名改成阶段级需要为阶段中的可验证前缀另证实际权源。 [既有确认记录 168 字节与终态 584 字节](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_AUTHENTICATION_AND_FAILURE_RESERVATION.json)

旧同版本读取拒绝见证包含 2,532 字节完整 stderr，属于前置错误位置。它显示几百字节的表字段无法天然覆盖真实异常。该样本与四角色全部通过后的具名晚尾并非已证同一条轨迹，此处不把两者盲加成普遍超额。要证实全部预算，须按 P、H_s、L_s、W_s 的首个失败阶段分别恢复其它未发生费用，再对晚尾错误核定它自己可达的完整样本与上界。 [既有拒绝及原始异常](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_SOURCE_READ_LOCK_FAILURE.json)

如果每次打开都提交，至少涉及 372 次同步。按 R56 的写、用户态 flush 和 fsync 三项分别计，另有 **1,116 次** I/O 与 372 次追加控制费用。将它们作为单列加入前一具名 3,160 次归档操作得到 4,276 次，其余调用和错误仍要计。R56 的截止门在进入外部调用前检查。同步调用一旦开始，单靠前置时钟检查不能保证它在硬截止之前返回。异步观察、实际确认与退出收尾各须有效证据。 [R56 实际 I/O 及截止](D:/毕业设计/auth-lifecycle/scripts/run_r53_local_main_host.py:83) · [R56 截止核定](D:/毕业设计/auth-lifecycle/scripts/run_r53_local_main_host.py:394)

## 首个 W_s 归档失败的计费截点

选定具名纸面分支。前面 P、H_s、L_s 的身份、原件门和来源准入均成功，W_s 已获恢复；通向 W_s 的 `BOOTSTRAP` 标准流写已经返回成功。W_s 在归档末段首次遇到独立来源失败，且尚未发送 `WORKER_READY`。这是为区别故障计费定义的观察前提，实际资格未执行。旧十四帧正常 DAG 的前九条保留为正常轨迹前缀。从 `WORKER_READY` 经 L_s、H_s 转发的三条，以及 P 的 `ARM_BARRIER` 和 H_s 的 `HOST_BARRIER_LATCHED` 共五条在此分支不会发生。按旧同一具名表，单列这五条的发送上限含长度头共 **62,632 字节**，P 原入站两条最多 **44,496 字节**。这是可撤去的相应正常预留，真实失败帧、重复表示和 P 外层证据须重新计。 [十四帧图与保守宽度](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/STATIC_EVIDENCE.json) · [P 发许可及后五条前提](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1185)

还有两个必须分别入账的首事件顺序。L_s 有 stdout 和 stderr 各自的读线程，二者投递同一个队列。若 W_s 的 stdout EOF 首先被 L_s 主逻辑消费，`channel == "down"` 走 `DESCENDANT_CHANNEL_CLOSED`，不会发送那条 `DESCENDANT_CHANNEL_FAILURE` 帧。若先消费下游 stderr 的一个正量块，则先发送一条错误帧，随即进入失败及清理。已被其它读线程观察的原文仍可能进入 L_s 的 `AVAILABLE_ROLE_CHANNEL_PREFIX`，但必须另证从线程排空到实际外部 stderr 及终止的完整性。退出和 EOF、主逻辑第一次抛错和全部原文到达是不同观察。不能以 stderr 转发路径的 61n 增量替代 stdout EOF 先到的账，也不能把未转发算作已经保全。 [读线程和 EOF](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:735) · [首事件分支](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:941) · [可用原文前缀](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1323)

下一项先对上述 **stdout EOF 先到** 分支做一份完整失败账，分别限定 L_s 收到的真实原文、其异常输出、H_s 和 P 的外侧取证以及未确认收尾。按实际发生的帧复算旧费用，检验是否能在保持完整原文和确认语义时形成单次权威写的可审容量。工程源码、真实原件、CC02、目标 Job 与回归状态均无变更。
