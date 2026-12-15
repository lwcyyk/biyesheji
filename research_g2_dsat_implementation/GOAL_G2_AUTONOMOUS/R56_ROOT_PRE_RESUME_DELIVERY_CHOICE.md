# R56 恢复前的摘要交付与同对象读取

在纸面准入上优先评审**受保护的 64 字节独占文件**。它允许 ROOT 在 H 挂起时完成写入、同步和交付校验，写入无需 H 先排空一个管道。实际隔离、来源和截止仍要由具名 ROOT 证明。绑定同一个文件对象时还有必须保留的条件，写者要在恢复 H 前把共享文件偏移复位为零。普通 Windows 样本实测漏掉这一步会让 64 字节的合法对象直接读到 EOF。 [R56 原启动因果冲突](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_ROOT_TICKET_BIRTH_CAUSALITY.md) · [原引导读取与时钟约束](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_ROOT_BOOTSTRAP_FRAMING_AND_PREBUDGET.md)

## 同对象连续性与新反例

已有自有 NTFS 对照中，最终写者仍存续时，第二次独立打开仅共享读的保护柄返回 Win32 32。用原写者实际同 File ID 文件对象的只读子集别名，关闭原写端后仍能阻止与其冲突的写打开，实际返回 32。该别名能完整读回 35 字节正文，在最后一个保护别名关闭后，原来冲突的写打开才获准。由此可复用的是同对象共享保护的连续性。历史测试的这个别名留在同一可信普通进程内，跨进程的继承权、整个实际对象的全部写路径及角色资格各须另证。 [原 35 字节与关闭两侧动态证据](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_FINALIZER_READ_ALIAS_SHARE_CONTINUITY.json) · [Windows DuplicateHandle 的同文件对象与共享位置](https://learn.microsoft.com/en-us/windows/win32/api/handleapi/nf-handleapi-duplicatehandle)

本轮沿用已核 SHA 的 R56 固定 CPython 3.12.14，仅在两份普通自有、由 `TemporaryFile` 管理的临时文件上先复制描述符，再写同一 `b"ab"*32`，完成文件同步。复制时两端位置都是 0，写后两端都变成 64。接着关闭原写者并从复制描述符依次请求 64 和 1 字节。测试未建立实际 H 或 ROOT，复制描述符的底层权限与真实 H 只读继承资格不由此对照推出。两个自有文件均按 `TemporaryFile` 的关闭清理协议结束。 [固定解释器的原锁](D:/毕业设计/research_g2_dsat_implementation/2026-11-17_r56/R56_COMMAND_AND_MASTER_TEMPLATE.json)

| 写者关闭前的操作 | 最终文件长度 | 复制描述符读取 64 | 再读取 1 |
|---|---:|---:|---:|
| 保持写后共享位置 64 | 64 | 0，立即 EOF | 0 |
| 由写者明确复位到 0 | 64 | 64，原串逐字节相等 | 0，已到终点 |

这排除了只凭 File ID、文件长度和写同步确认就断言可读正本的做法。两条轨迹都以同对象副本读取，差异只来自共享位置。正式接口须核写者复位回值，冻结从该时点到 H 开始读取的独占读取责任，并用实际同对象的文件 ID、长度及原文校验完成绑定。ROOT 留存的保护别名在该区间仅用于保全和不移动位置的元数据查询；额外顺序回读须租用独立位置或等 H 收尾后再进行。文档说明各自独立打开可获得独立文件位置，不过此做法还须满足原有共享权与同一对象的连续性。 [原文件对象费用与连续性](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_W_STDERR_OBJECT_FINALIZATION_AND_CAPACITY.md)

## 两种成熟传输在同一故障合同下的比较

| 责任 | ROOT 预置的专用管道 | ROOT 预置的受保护文件 |
|---|---|---|
| H 挂起时的完成 | 同步写能否在无读者时完成，须证明这次实际对象容量。异步可分别观察下发、取消及真实完成，但潜在挂起仍需按实际状态处理 | 64 字节的写、同步和位置复位无需 H 先读取。文件系统或存储阻塞仍须由独立截止及实际终结观察处理 |
| 真实原文及终点 | ROOT 关闭最后写端并核其实物。H 读 64，再依明确 EOF 收尾。取消前已到达的字节按真实侧证记录 | ROOT 保护同 File ID 对象、实测长度 64、关闭最后可写柄后恢复 H。H 按同对象预先批准的偏移读 64，再核零返回终点 |
| 已列请求／写入 | ROOT 一次 64 字节写请求。H 两次无缓冲读共 65 | ROOT 一次 64 字节文件写请求加同步。H 两次无缓冲读共 65。若另由 ROOT 完整回读，则另加明确的 65 字节请求 |
| 留存 | 内核和进程临时空间，独立保留的输运原文另计 | 增加一份持久正文 64 字节及对应对象、元数据和状态记录。不生成第二份应用层正文即可留作原物复核 |
| 当前证据 | 有标准本机异步和失败前缀的普通对照。没有正式 64 字节预恢复资格 | 有普通共享保护连续性及 64 字节共享偏移的实测。没有正式 ROOT 目录、继承和权限资格 |

两者都继续在 H 原文件读取处比较最终 ROOT 票据 SHA，分别支付完整票据的读、写、同步和见证。摘要文件仅承载最终哈希值，不加入新的批准字段。时间从既定 ROOT 纪元计入，早期额度单独登记，传入正式 `HostBudget` 时不能重复或漏扣。优先文件是基于交付依赖关系的工程选择，当前没有任务总成本的严格优越结论。 [已有异步取消与接收前缀](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_LOCAL_OVERLAPPED_EVIDENCE_COMPLETION_AND_PEER_ID.md) · [H 原预算循环及文件请求](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_ROOT_BOOTSTRAP_FRAMING_AND_PREBUDGET.md)

## 受保护文件的首次实施审查边界

1. **出生前**。实际 ROOT 从已批准控制根独占建一个空文件，记录卷和 File ID。保留原读写柄、ROOT 只读保护别名和用于 H 继承的只读借用柄。只有 H 的显式继承白名单包含该借用柄。临时借用柄在挂起创建 H 后关闭。没有借用者取得写能力，其他进程无权另开写入或替换对象。启动条目只需要出生前可取得的句柄引用和实物身份。 [原 R56 白名单及挂起模式](D:/毕业设计/auth-lifecycle/scripts/run_r53_local_main_host.py:691)
2. **出生后、恢复前**。ROOT 用真实保留柄查 H 的身份与实际根 Job，按冻结批准与时钟生成最终票据并完成其发布。计算整票摘要，一次写入这个空的摘要对象，取得实写 64、同步返回及同物末态长度 64。写者将文件偏移复位为零并验证返回，关闭全部可写副本，ROOT 的只读别名继续保护该文件。只有确认这个写前缀、身份和共享条件，才执行唯一一次恢复。拒绝时保留原始事实，按已有 ROOT 的受控退出及失败模型办理。 [原独立 ROOT 的阶段责任](D:/毕业设计/research_g2_dsat_implementation/2026-11-17_r57/R57_ROOT_TRUST_AND_QUALIFICATION.json)
3. **H 准入与尾部**。H 检查实际借用柄、物理对象、偏移和长度。一次读 64、一次读 1，验证最终 ASCII 十六进制摘要及 EOF。临时拒绝、短读、多余字节、偏移不明或任一路径关闭未确认均保留失败和已计请求。H 将同次已观察的摘要交给原票据校验。ROOT 从原纪元继续处理 R 与 H 的退出，以及两层管道的收尾责任。 [H 当前票据验证](D:/毕业设计/auth-lifecycle/scripts/run_r53_local_main_host.py:283) · [R56 原终点调用费用](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_TERMINAL_OWNER_AND_NATIVE_RESERVE.md)

具名成功路径的明示调用分量可独立核算。ROOT 文件分量共 11 次，创建、查 File ID、建立两个只读别名、关闭本地继承借用、写、同步、查长度、复位、关闭原写柄、最后关闭保护别名。H 文件分量共 7 次，类型、File ID、长度及当前偏移各一次，两次读和一次关闭。含 H 的借用副本在内，计划的该对象已列句柄峰值是 **4**；这 18 次调用及 4 句柄都只是具名文件分量。预先取得和证实目录保护、只读权限、实际 ROOT/H 进程和 Job、失败回收及独立尾部均须另计。若实现用不同实际接口、额外核证或 CRT 关闭，应按实际调用重算，而不能把估算照抄进联合资源证书。 [原连续性实测与计费边界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_FINALIZER_READ_ALIAS_SHARE_CONTINUITY.json)

`R56_PRE_RESUME_FILE_ROUTE_PRIORITIZED_WITH_SHARED_OFFSET_COUNTEREXAMPLE`。可改变裁决的下一项是把上述标准文件传递固定到具名的 ROOT 控制器与保护根，证明出生后实际写入至恢复期间的角色隔离、独立截止和失败保全，再把原整票与四条内部流的资源放入同一份授权。当前没有修改工程源码、创建正式文件或启动任务进程。CC02、原生资格、14/20 和历史回归分别沿原授权。 [R56 的后续授权范围](D:/毕业设计/research_g2_dsat_implementation/2026-11-17_r56/R56_NEXT_AUTHORIZATION_REQUEST.json)
