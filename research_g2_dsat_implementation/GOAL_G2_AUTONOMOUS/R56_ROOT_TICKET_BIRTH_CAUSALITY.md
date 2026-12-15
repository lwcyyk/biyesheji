# R56 ROOT 票据与 H 出生的因果顺序

**冻结 R56 的直接启动接口存在因果环。** H 的启动参数预先要求完整 ROOT 票据的 SHA-256；同一份票据又必须包含从这一次 H 的真实进程对象核验的 PID、创建时间、映像。ROOT 按现有合同直接挂起创建 H 时，前者需要在创建调用前固定，后者只有创建后才能取得。即使准备好合格 ROOT、来源和八类资源，直接按冻结命令启动仍缺少合法的后绑定通道。 [R56 命令模板](D:/毕业设计/research_g2_dsat_implementation/2026-11-17_r56/R56_COMMAND_AND_MASTER_TEMPLATE.json) · [R57 对独立 ROOT 的要求](D:/毕业设计/research_g2_dsat_implementation/2026-11-17_r57/R57_ROOT_TRUST_AND_QUALIFICATION.json)

## 原检查与可复核反例

`parser` 强制 `--root-ticket-sha256`，`main()` 用来自启动命令的值调用 `admit`。`admit` 验的是读回的整段票据原文，含全部字段与空白。`run` 另从现有进程柄取得 `pid/creation_ticks/image`，要求与同一票据的 `H_identity` 等值并核对父 PID。由 `CreateProcessW` 的调用顺序，父进程先提交命令和受控继承集合，返回后才有该次创建的进程／线程柄和 PID。挂起只延迟子进程进入用户代码，实际进程对象仍由前一次创建调用产生。最初调用还必须确定真正的根 Job，并在恢复前检查具体成员资格。 [H 的 argv](D:/毕业设计/auth-lifecycle/scripts/run_r53_local_main_host.py:967) · [整票哈希门](D:/毕业设计/auth-lifecycle/scripts/run_r53_local_main_host.py:283) · [H 取同进程的身份](D:/毕业设计/auth-lifecycle/scripts/run_r53_local_main_host.py:641) · [H 实际身份门](D:/毕业设计/auth-lifecycle/scripts/run_r53_local_main_host.py:888) · [Microsoft CreateProcessW 命令入参](D:/毕业设计/research_g2_dsat_implementation/2026-11-17_r57/sources/official/W06.txt:48) · [CreateProcessW 返回身份](D:/毕业设计/research_g2_dsat_implementation/2026-11-17_r57/sources/official/W06.txt:102) · [GetProcessTimes 从真实进程柄取时间](D:/毕业设计/research_g2_dsat_implementation/2026-11-17_r57/sources/official/W29.txt:30)

令 `a` 为 `CreateProcessW` 输入中冻结的摘要，`M` 为返回的真实 H 对象，`T` 为完整票据。原义务同时为 `a=SHA256(T)` 和 `T.H_identity=id(M)`。按合同，`id(M)` 来自实际保留柄，不能用预估 PID、预估时间或占位身份提前代替。于是合法签发顺序必须同时满足 `a → CreateProcessW → id(M) → T → a`。在完整哈希绑定的既定假设下，一份预先承诺的票据最多能绑定它所承诺的那一组身份。两条具有相同启动前信息、由系统分配不同身份的轨迹，需要不同的票据原文。不能用任选的预填值保证两条都通过。这个排除针对按冻结接口、从一次真实挂起出生签发票据的常规可信启动，覆盖不增加实际执行权限的整票预先承诺。 [原冻结命令](D:/毕业设计/research_g2_dsat_implementation/2026-11-17_r56/R56_COMMAND_AND_MASTER_TEMPLATE.json) · [原出生条件](D:/毕业设计/research_g2_dsat_implementation/2026-11-17_r57/R57_ROOT_TRUST_AND_QUALIFICATION.json)

从原 H AST 提取整票读取到时钟门的语句，以及真实身份门的语句，给定同一合成 master、ROOT、外部时钟和映像，两种合成 H 身份分别为 `pid=1200, creation_ticks=900001` 与 `pid=1204, creation_ticks=900002`。两份合成票据按 `json.dumps(sort_keys=True,separators=(",",":"))` 加 LF 编码。第一份 SHA 为 `60d323a9507f5f61b1ce183ab424d157c8eede018d1ed848b0d86c5fb03ea395`，第二份为 `8c533564762549bed43ef2b1db5bf12751b94554eb4cfcc6c19ba1c7495e54b2`。对照只执行所列原语句和内存替身，真正 Win32 调用为零。 [原准入](D:/毕业设计/auth-lifecycle/scripts/run_r53_local_main_host.py:283) · [原进程身份比较](D:/毕业设计/auth-lifecycle/scripts/run_r53_local_main_host.py:888)

| 输入摘要 | 读回票据 | 实际 H 身份替身 | 原两个门结果 |
|---|---|---|---|
| 第一份 | 第一份 | 第一组 | 两门接受 |
| 第一份 | 第一份 | 第二组 | `ROOT_HOST_IDENTITY_MISMATCH` |
| 第一份 | 第二份 | 第二组 | `ROOT_TICKET_HASH` |
| 第二份 | 第二份 | 第二组 | 两门接受，第二份摘要需在实际身份明确后交给接收者 |

更换 `--root-ticket` 文件内容、先放预备票据或延迟发布文件，都不能使启动时已经固定的完整原文摘要适配真实新身份。旧 R56 在派生 `LOCAL_APPROVAL.json` 时还写入 `_root_sha`；后继口应继续传递最终票据的实际摘要。直接忽略整票摘要或真实身份比较会丢失原绑定义务。 [H 派生授权字段](D:/毕业设计/auth-lifecycle/scripts/run_r53_local_main_host.py:767)

## 可审的最小后绑定接口

既有 H→L 把预先已知的 `LOCAL_POLICY.json` 路径交给挂起出生的 L，实际内容等到 L 真实身份返回后才写。既有 L→W 还把包含 W 实际 PID、策略摘要及 nonce 的引导消息，经专用继承管道交给 W，再恢复 W。选择第二种标准能力作为优先评审对象，给 ROOT→H 增加一个受信的后绑定输入。两种工程接法为在 H 入口消费该输入，或由独立且获准的启动入口先消费、再调用原 `main(argv=...)`，后一种仍须重新锁定实际入口、同进程身份和运行来源。两者当前均只作纸面筛选。 [H 为 L 固定路径及后派生记录](D:/毕业设计/auth-lifecycle/scripts/run_r53_local_main_host.py:691) · [L 向 W 的实际传递顺序](D:/毕业设计/auth-lifecycle/tests/test_r51_driver_main_fault_contract.py:1347) · [W 的实物引导绑定](D:/毕业设计/auth-lifecycle/tests/test_r51_driver_main_fault_contract.py:1130)

保留预先签署的 master、ROOT provider、H/Python、固定票据路径和资源表。ROOT 应在取外部纪元后挂起创建 H，并保留真实进程及根 Job 的能力；从同一个进程柄核验实际身份与确切 R、来源和资源。按合同发布一次完整票据，使最终摘要进入只为该次 H 建立的受信输入，再恢复一次。H 取得摘要后在同次准入执行原整票比较、ROOT/H 身份、时钟、批准与资源检查；派生审批写入最终摘要。缺少任何回执即停止、记录已实际发生的请求及未知项。实际 ROOT 在 Python 初始化前完成的来源与控制责任仍须独立成立，仅有 H 自检不提供该资格。 [原 ROOT 各阶段责任](D:/毕业设计/research_g2_dsat_implementation/2026-11-17_r57/R57_ROOT_TRUST_AND_QUALIFICATION.json) · [H 实际准入与检查](D:/毕业设计/auth-lifecycle/scripts/run_r53_local_main_host.py:975)

两种具体数据接口按相同能力比较。采用专用继承输入传输 64 个小写 ASCII 十六进制字节时，固定形状的候选费为一次 64 字节写请求、一次 64 字节读请求和一次 1 字节终结检查。若原 ROOT 已有能满足同等授权、身份与独占性条件的 stdin，计其替换成本；新建专用管道则同时有两个新端点对象及创建、核验、发布、终结、关闭开支。必须实证一次完整传输、独占合法写端及实际终结；短读、未知返回和截止进入原失败分支。整个 ROOT 票据文件的写、同步、读回等仍按实际字节付费。这些 64/65 的数字只覆盖固定摘要消息。另一成熟方法由预锁定的可信发行者在创建后签名，H 从已知路径读取实际签发物并核身份、使用范围、nonce、防重放与签名。它同样打破循环，另需密钥权源、验签依赖、签名宽度和实际读取来源，当前未形成已准入部署。 [现有严格引导管道](D:/毕业设计/auth-lifecycle/tests/test_r51_driver_main_fault_contract.py:1130) · [票据路径与来源约束](D:/毕业设计/auth-lifecycle/scripts/run_r53_local_main_host.py:93)

## 同一外部纪元与收尾窗口

设 ROOT 在 H 创建前采样 `t0`，H 在 L 创建前采样 `tL`。原 `create_launcher` 要求 `tL+30≤t0+90`，所以 `tL≤t0+60`。即使刚好满足启动门，L 的 20／25／30 秒截止也不晚于 `t0+80/85/90`。H 的收集和硬截止依然为 `t0+115/120`。ROOT 的实际创建、身份确认、发布和后绑定花费都占用原外窗；不能把发布成功或 H 开始读票据当作新的 `t0`。这些是入场截点，真实持续时间、等待和同步的全域完成义务另计。 [H 外窗](D:/毕业设计/auth-lifecycle/scripts/run_r53_local_main_host.py:394) · [H 在 L 创建前采样](D:/毕业设计/auth-lifecycle/scripts/run_r53_local_main_host.py:719) · [L 的内窗](D:/毕业设计/auth-lifecycle/tests/test_r51_driver_main_fault_contract.py:383) · [四条流的条件末轮预留](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_TERMINAL_OWNER_AND_NATIVE_RESERVE.md)

`R56_FROZEN_DIRECT_ROOT_TICKET_BOOTSTRAP_CAUSAL_CONFLICT`。Task E 的首个启动责任收敛为选定具名 ROOT 和获准的后绑定摘要入口，保留实际全票摘要、出生身份及原纪元，再把它们纳入同一次 14/20 的来源、失败及资源审定。旧冻结直接 argv 无法满足这一顺序，保持 `RUN_NOT_ADMITTED`。旧源码、角色审签和八类批准未改。本轮未运行 H、L、W、原生资格或 CC02 正式恢复。 [R56 后续范围](D:/毕业设计/research_g2_dsat_implementation/2026-11-17_r56/R56_NEXT_AUTHORIZATION_REQUEST.json)
