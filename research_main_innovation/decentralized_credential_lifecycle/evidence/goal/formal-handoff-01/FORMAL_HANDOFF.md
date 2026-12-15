# 正式验证的证据移交与原则审议

2026-11-18。冻结输入清单的 92 份 JSON 均存在，逐份字节数和 SHA-256 一致。F1 15 份、F4 77 份，共 241,025 B。探索实验保全的 `SMOKE_UNKNOWN` 和 `COST1` 输入原件，与正式清单上各自的原始 JSON 逐字节一致。两例的引擎输出已提取为后续相同输入、源码和语义下的对照记录，F4 的 63 个阈值又从存盘原件逐行核对。 [输入与对照记录](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/evidence/goal/formal-handoff-01/FORMAL_HANDOFF_READBACK.json)

逐例直接沿用探索输出布局会撞到正式文件上限。若 92 份输入的 stdout、stderr 和结果各自保存为独立文件且最终同时保留，仅这三类就至少有 `92 × 3 = 276` 个文件，较现有 256 文件上限多 20 个。空流在这一布局中也占一个文件。现有方案应先给出共享保留和暂存的文件上界，并把失败原件纳入计算。两路各 8 MiB 的逐例上限也不足以单独推出全批次字节上限，其独立相加包络为 1,472 MiB。前一计算反驳的是指定的文件布局，后一计算检验的是仅靠单流上限作推论的有效性。全批次实测最大值以及正式 `N/B/F` 继续为 null。 [正式资源合同边界](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FormalOnly-Admission/FORMAL_ONLY_RESOURCE_ADMISSION.md)

对照记录能用于检查后续相同语义的结果，探索回调仍缺少正式预扣和失败账。单进程探索隔离及退出观察也未覆盖正式监督、外层采集失效、完整证据持久化或停止时延。原 `FO-P2=BLOCKED_NOT_EFFECTIVE`、`FO-P3=PREPARED_NOT_SUBMITTABLE`、`FORMAL_ONLY_RESOURCE_GATE=NOT_OBTAINED`、`PASS_FORMAL_ONLY=[]`。这次没有启动模型、修改准入门或采纳新资源额度。 [正式执行待决条件](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FormalOnly-Admission/FORMAL_ONLY_EXECUTION_AUTHORIZATION.md)

当前唯一待表决的对象是 `P2PR/form-1` 在 `P2PR-SCOPE/1` 下的 P2-7、P2-9 和 P2-12。原 Markdown 的精确 UTF-8 字节区块、正式 JSON 的精确对象和整文件摘要已分别核验。归档 53 个成员的 CRC、原字节、成员集合及清单一致均已验证。三项实际决定均为 `UNDECIDED`。所有历史文件、正式批准记录和 FAST-EXEC-09 已封存的状态文档保持原字节。 [原文和签署表](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-P2-Principles-Approval/P2_PRINCIPLES_USER_APPROVAL_FORM.md) · [精确原文与核验摘要](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/evidence/goal/formal-handoff-01/P2_PRINCIPLES_STAGE_A_READBACK.json)
