# Entry 继承句柄关闭结果不明的故障模型

针对 V227 的 `g2_entry_pending_close`，在独立诊断组件编译期替换关闭调用：对一个真实事件句柄先调用 Windows `CloseHandle`，该系统调用在夹具内返回成功；随后注入器把返回值改为 false 并设置错误。Entry 因而只能观察到失败结果。这是明确的故障注入，用于检查已发出但外层无法依据返回值确认效果的处理，不能宣称 Windows 自发产生了该故障。

实际组件记录：目标关闭发出 1 次，提前关闭标记为 0；`g2_pending_register_remaining` 和 `release_all` 均返回 false，`CLOSE_UNKNOWN` 保留，继承集合确认关闭 1、未解决 1，登记活体未知 1。收尾未再次调用目标关闭。夹具独立知晓底层事件句柄已成功关闭；Entry 账本保守维持 UNKNOWN，与夹具外部知识分开。

对照进程 PID 20156 的原进程句柄确认出生和终态、退出码 0，stdout 与 stderr 分别 EOF，原进程句柄关闭返回已登记。对照只创建临时事件，未创建正式 Root、Job 或 Native。它覆盖一个注入的返回错误，真实 OS 关闭失败、句柄复用、超时及进程终态未知的其他路径仍待独立验证；V228 Keeper 对照的 UNKNOWN 和禁止自动重跑状态不变。

V227 发行候选及受保护源码保持原样；本次没有改变预算结论。正式 Native 启动 0 次，剩余 1 次。

- [故障注入源码](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ENTRY_PENDING_EARLY_CLOSE_FIX_V1/close_fault_probe.c)
- [编译记录](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ENTRY_PENDING_EARLY_CLOSE_FIX_V1/close_fault.build.json)
- [原进程与结果](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ENTRY_PENDING_EARLY_CLOSE_FIX_V1/close_fault.terminal.json)
- [V227 正常及拒绝对照](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ENTRY_PENDING_EARLY_CLOSE_FIX_ACTUAL_V1.md)
