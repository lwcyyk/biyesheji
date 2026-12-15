# Root 来源逐个转交：trace 预留边界组件

以 V222 的组件及 V223 的条件推导为基础，启用候选源码中的清理时钟保护。在完成真实 39 句柄接管、真实管道和两个查询句柄后，分别注入转交前 trace 数 591 与 592。被注入的是计数，已有 trace 数组的空位不代表真实历史调用；后续转交使用现有 Root 源码及真实 Win32 文件／节句柄。

| 注入 T | 实际转交结果 | 转交时工作调用 | 转交后活体 | 收尾 |
| --- | --- | ---: | ---: | --- |
| 591 | 22 个副本全部转交，余下两个进程返回槽，trace 为 657 | 66 | 43 | 43 个登记柄关闭，trace 为 700 |
| 592 | 最后一次属性查询前触发 `ROOT_PRE_REPORT_TRACE_RESERVE`；22 个副本中最后一个尚未确认属性，1 个原来源柄保留，UNKNOWN | 64 | 44 | 44 个登记柄关闭，trace 为 700 |

两个独立组件的原进程句柄确认退出 0，stdout 与 stderr 各自 EOF；各自父进程关闭 39 个启动副本，11 个来源守卫保留至子进程终态后确认关闭。组件自身不请求来源正文，且没有启动正式 Native。所有结果仅覆盖具名条件；发行者的完整来源保管、真实 Root/S 时序、调用账和资源账仍待证明。

`T≤591` 是 V223 给出的该条件下 trace 必要界，本次只验证相邻的两个计数角点；其余资源门仍可能更早拒绝。受注入计数的人工性限制，不能据此推定真实入口的 trace 数、完整清理预算或可达到正式启动。

本次编译和两次组件运行均在独立组件目录进行，原 Root、Entry 发行候选和历史回证保持原样。正式 Native 启动 0 次，剩余 1 次；G2 继续。

- [两项原进程和计数回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ROOT_PROVIDER_MOVE_TRACE_BOUNDARY_COMPONENT_V1/terminal.json)
- [实际原始 stdout 与接管过程](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ROOT_PROVIDER_MOVE_TRACE_BOUNDARY_COMPONENT_V1/holder.journal.jsonl)
- [组件源码](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ROOT_PROVIDER_MOVE_TRACE_BOUNDARY_COMPONENT_V1/receiver.c)
- [静态条件推导](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ROOT_PROVIDER_MOVE_TRACE_REACHABILITY_V1.md)
