# 当前 P13 无策略首次拒绝的实际读取

对 V118 之前已保护发布的 P13 原文件执行一次固定的无 Policy 对照。使用冻结的 CPython 3.12 解释器和现有 Win32 读取观察方式。程序以默认 P 角色进入原 `main`、`entered_main` 和 `admit`，在 Native 构造前拒绝。Policy 和 Approval 均为 `UNREAD`，预 Writer 恢复状态为 `EVIDENCE_INCOMPLETE`。

| 实测来源读取 | 调用次数 | 请求字节 |
| --- | ---: | ---: |
| `python312._pth` | 2 | 61,440 |
| `stdlib.zip` | 115 | 942,080 |
| P13 初始加载 | 30 | 184,343 |
| 拒绝后的 C 回溯源码读取 | 58 | 450,560 |
| 合计 | 205 | 1,638,423 |

C 回溯部分由 6 次 4,096 字节编码探测和 52 次 8,192 字节正文请求组成。该分支发生在 P13 来源视图准备之前，正文读取实际落到保护源码对象，未采用 V125 中 READY 视图的内存正文条件。205 次请求与子进程内核 I/O 读取次数一致，实际读取转移为 1,534,173 字节。请求量与转移量分别保留。

子进程 PID 688，出生 FILETIME `134404480434968961`，退出 FILETIME `134404480441816824`，退出码 1。观察器原进程退出 0。子进程 stdout 为 0 字节，stderr 原文为 1,829 字节，含资源未批准与 `CC01_INPUT_EVIDENCE`。源文件、解释器及观察器文件柄保管到观察器终态。该对照使用新建子进程的调试寄存器观测读取，未改可执行文件字节。

与先前 P12 单次记录比较，P13 此次总请求多 12,288 字节，其中初始加载多 4,096，C 回溯多 8,192。两次源文件路径和版本不同，差额表达具名布局对照。相对 V8 的 P 候选份额 2,365,560 字节，此次已观测请求的算术差为 727,137 字节。其它来源、外层和失败费用仍须另计，该差额尚不能作为完整 P 预算结论。

本次 P13 原入口仅执行这一早期拒绝；Native 构造、controller、新 Job、正式 Native、原 R56 和原 28／54 均为 0。正式 Native 剩余 1 次，G2 保持 active。

- [实际原进程和逐次读取](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_P13_ORIGINAL_REJECT_NATIVE_ACTUAL_V1.json)
- [逐对象与阶段合账](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_P13_ORIGINAL_REJECT_NATIVE_RECONCILE_ACTUAL_V1.json)
- [P13 stderr 原字节](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_P13_ORIGINAL_REJECT_TRACE_V1.child.stderr.raw)
