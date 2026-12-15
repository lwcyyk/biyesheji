# CC02 外围终态 V11／V12 实测与联合准入差额

## 本轮已核事实

- 管理员 PowerShell 仍为 PID 10648，实读创建 FILETIME 为 `134400462822846825`。已有预检记录确认该窗口提升、无 Job，预检子进程原柄退出 0 且双路 EOF。当前核对只重新观察活体出生时间。普通工具对 verifier、published、authority 的新枚举返回访问拒绝，该结果不能用于判断保护叶是否缺席。 [管理员预检与独立回证](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_NEW_CONSOLE_ADMISSION_ACTUAL_V1.json>)
- V11 公开夹具确认终态观察无需单独的显式阻塞调用。真实小管道到点未返，保有原文件、进程引用。迟到 3 字节仅供诊断，重复观察拒绝。观察组件与封存 I/O 的费用分别计量。 [V11 公开原始结果](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_ASYNC_TERMINAL_ACTUAL_V1.json>)
- V12 单次公开夹具中，双路各 4,096 字节的扩展封存由 11 次核心调用降至 9 次。读请求 33,444 字节，比 V11 同分支多 256 字节。写请求仍为 8,472 字节。改一个字节拒绝，历史小槽保持零，来源区保持原字节，扩展槽占用时发出 0 字节写请求。公开子进程原柄退出 0 且双路 EOF，各对照均未取得业务通过。有效内层和外围峰值实查可使同一 V12 扩展核心路径达到 10 次，单独计入候选上界。扩展区要求本案来源范围至多 3,094 字节，实际范围尚未冻结。 [V12 公开原始结果](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_SINGLE_WRITE_RAW_ACTUAL_V1.json>)

## 会改变正式准入的差额

| 项 | 本轮核对 | 正式状态 |
|---|---|---|
| 入口 | V12 候选存在 CLR Main，但该 Main 是内层 Supervisor 消费端。原生创建、外层保管、两路读及终态封存的串联调用仅出现在公开夹具。正式 verifier 原创建、独立发起及保管接线仍缺。 | INCOMPLETE |
| R2 | 旧 896／128 是条件工作及尾部账，旧外围两次关闭对应进程原柄和主文件原柄。当前公开捕获另实发双路 4 次，两个服务器端点也各有独立释放责任。两路首读从 Resume 后立即发起。若沿用已满的条件正常段且无重合项，两次首读会使其达到 898 次。其余请求须按实际工作和尾端分界归账。当前收集循环容许每路至多 16 次。单独按公开正例 4 次认定最坏路径会低估。 | INCOMPLETE |
| R3／R5 | 本案并存上限 4 已批准。外层 V12 原捕获窗口的源码上界为 16,386 字节的具名缓冲与快照，扩展封存另有同窗分配。管理员预检时工作集峰值 113,229,824 字节，四角色合计上限下只余 155,205,632 给三个内层角色。历史低内存三角色被动样本为 204,025,856 字节，跨时点说明旧数据不能证成余量。本案四角色合计峰值、具名句柄与缓冲的严格关闭窗口仍待证。 | UNKNOWN |
| R6 | V12 单次扩展写取代旧外围尾部记录。旧条件小计 123,220 已包含其 1,024 字节份额。取代后已列分项为 `123220−1024+8472=130668`，距尾写上限尚有 404 字节。先前 364 字节差额仅适用于把 8,216 加在仍保留的原项之上。当前 Main 还有一条有界到 468 字节的 stdout 写，且直接调用 `Console.WriteLine`，未按输出与期限入账。若将它与满双路留存保守并列，计算为 131,136 字节，超 64。受控路径只由 Main 写 stdout 且 stderr 保全到 4,096 字节时，同口径为 127,508，余 3,564。正式证明须将受控与非受控异常路径分别绑定，连同管道写、其他未入账操作及尾部期限一并核算。 | INCOMPLETE |
| R8 | 原文件及进程引用保留和迟返仅供诊断已有局部证据。独立外围在异常、未决活体和最后回报中的所有权交接及全程绝对截止仍未实际联合。 | INCOMPLETE |

R1 的正式四阶段额度已用 0 次、余 1 次。R4、R7 本轮仅沿用现有证据。确认实际入口前，先冻结一个包含双路读、端点释放和最终回报的逐路径联合账。完成前保持正式单次额度和历史 UNKNOWN。当前目标调度为 active，验收为 INCOMPLETE。 [旧 R2 尾部拆分](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_TAIL_CUSTODY_ACCOUNT_V1.md>) · [旧 R6 分项](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_SINGLE_LEAF_AUTHORITY_V1.md>) · [本案四角色额度](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_R3_CONCURRENCY_SCOPE_V1.md>)
