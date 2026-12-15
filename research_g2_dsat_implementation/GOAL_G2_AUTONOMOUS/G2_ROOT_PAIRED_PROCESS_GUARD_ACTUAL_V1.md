# Root 双句柄进程创建守卫对照

使用 V215 隔离候选的同一个 `root_handle_pair_room`，在独立组件中验证实际 `CreateProcessW` 的两个返回句柄。组件子程序只立即退出，不运行 S、P 或正式 Native；未创建新 Job。

| 创建前已登记活体 | 结果 | 回收 |
| ---: | --- | --- |
| 63 | 双句柄预留拒绝，`CreateProcessW` 发出 0 次 | 63 个夹具句柄关闭返回均确认 |
| 62 | 以挂起方式创建组件子进程，接管后活体数为 64；恢复前观察其仍存活 | 原进程柄确认 PID 46116、出生／退出时间及退出码 0；64 个已登记句柄关闭返回均确认 |

两条外层组件均由原柄确认真实终态、退出 0，stdout/stderr 分别 EOF。测试对照直接使用相同守卫和进程创建原语；它没有执行完整 `root_start_S`、真实 S 源、正式令牌／Job 或全链生命周期，进程创建失败返回槽与超时保管仍需独立覆盖。

该对照补充 V215 的实际管道边界。新 Root／Entry 候选仍未发布；其他单句柄来源和并发／异常路径尚未完成总量证明，160 槽报告保守盒保持。正式 Native 启动 0 次、剩余 1 次，G2 未完成。

- [两个进程创建边界的原始回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ROOT_PAIRED_HANDLE_GUARD_CANDIDATE_V1/process_guard.terminal.json)。
- [组件源码](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ROOT_PAIRED_HANDLE_GUARD_CANDIDATE_V1/process_guard_fixture.c)，SHA-256 `34d1d44fb6b74c74d28dfe249197328476052603a8d7555de4c6b034fa037aed`。
