# R56 ROOT 恢复调用与远端目录槽保管

原 R56 ROOT 后继把 `state.resumed` 仅在 `ResumeThread` 返回 1 后置真；其收尾在该字段不为真时把四个 `pending_remote` 槽清零。如果恢复调用已经发生、返回处理前中断，或返回 0 表示线程原先未挂起，`resumed` 仍为假，无法据此确认 H 从未运行或未向 ROOT 交付远端目录柄。原进程／Job 后续停止也不会单独证明 ROOT 没有收到尚未登记的远端柄。

隔离候选在调用前登记 `resume_invocation_started`，收到返回后记录 `resume_returned` 和原挂起计数；仅在恢复调用入口从未到达时清除四槽。入口已到达且成功恢复未确认时保留槽数并追加 `ROOT_RESUME_OR_REMOTE_PIN_UNCONFIRMED`／UNKNOWN。这个标记在实际系统调用的计量准入之前设置；若准入随后拒绝而系统调用并未发出，也会保守保留 UNKNOWN，不能把它当作发出回证。原模块和正式运行门未更改。

## 对照

| 具名内存替身 | 原槽数 | 候选槽数 | 候选状态 |
| --- | ---: | ---: | --- |
| 未进入恢复调用 | 0 | 0 | 可清除预留 |
| 调用入口后、发出前抛异常 | 0 | 4 | UNKNOWN，保守覆盖未发出可能 |
| 模拟线程已运行后丢失返回 | 0 | 4 | UNKNOWN |
| 模拟返回先前计数 0 | 0 | 4 | UNKNOWN |
| 模拟返回 1 | 4 | 4 | 记录恢复，等待实际柄交付 |
| 模拟返回 2 | 0 | 4 | UNKNOWN，等待独立确认 |

这些行提取原版与候选的实际 AST，系统调用由替身模拟，均只调用一次替身。另在独立普通进程对**该进程当前正在运行的线程**调用一次真实 Windows `ResumeThread`，返回先前挂起计数 0；原进程退出 0、stdout／stderr EOF、原柄关闭已记录。这确认具名 API 返回语义，未启动 H 或证明远端柄已经交付。

候选 **43,979 字节**，SHA-256 `c5afff9d02b6f03407d1413b753c3b373f849d2981258a7cd4bda5b0501e041c`，较原源码增加 466 字节；除 `main` 外的顶层 AST 一致。候选保留了源码中外部可信 ROOT 身份、来源、资源和 R5 的原准入门；同一个真实资源证书仍未建立。

对非空 `state` 对象，新三个状态字段在返回值为最大无符号 32 位整数时的紧凑 JSON 增量为 91 字节；UNKNOWN 事件追加到非空 issues 数组增量为 104 字节。这些是各自具名对象的字段增量，尚须与其他异常正文、写／读次数、调用和保管费用合账。新增字典操作和文本也须计入内存及时间上界；未增加 Win32 调用。UNKNOWN 时 `Protection.close` 的完整未登记句柄及外层原进程保管仍须验证，不能由本次组件宣称闭合。

V232 的 ROOT manifest 出生后摘要接线、真实发行者、完整 R1–R8 和 2 MiB／32 MiB 预算继续待证。R56 14／20 与原 28／54 本轮未启动；正式 Native 启动 0 次、剩余 1 次。V228 UNKNOWN 保留。

- [候选源码](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_ROOT_RESUME_UNKNOWN_CANDIDATE_V1/root_provider.py)
- [原源码 AST 对照](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_ROOT_RESUME_UNKNOWN_CANDIDATE_V1/projection.terminal.json)
- [真实当前线程返回 0](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_ROOT_RESUME_UNKNOWN_CANDIDATE_V1/resume_zero.terminal.json)
- [Microsoft 返回语义存档](D:/毕业设计/research_g2_dsat_implementation/2026-11-17_r57/sources/official/W20.txt:31)
