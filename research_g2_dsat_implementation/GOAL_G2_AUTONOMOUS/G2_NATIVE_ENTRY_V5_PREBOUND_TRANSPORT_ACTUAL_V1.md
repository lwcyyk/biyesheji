# V5 挂起期间单次派发与双路原柄收集

本机普通角色夹具保留创建返回的原进程和原线程句柄。先按精确三个继承柄挂起创建，再从原进程柄取得实际 PID、出生 FILETIME 和映像。命名管道两端均回读到外层创建者 PID，子进程只继承原读端及两路输出写端。外层按实际出生标识生成固定合成摘要，写入一条消息。写入已经成功且发送端仍打开时，恢复门拒绝并且恢复调用数为 0。确认写端关闭后，才发出唯一一次恢复。

| 实际结果 | 正确摘要 | 错误摘要 |
| --- | ---: | ---: |
| 派发消息，单次写入 | 207 字节 | 207 字节 |
| 子角色的接收请求 | 4,096 字节 | 4,096 字节 |
| 原进程退出码 | 0 | 2 |
| stdout／stderr 原字节 | 114／28 | 115／34 |
| 双路 EOF | 各自 `ReadFile` 返回 Win32 109 | 各自 `ReadFile` 返回 Win32 109 |
| 外层读请求，含两个 1 字节 EOF 请求 | 144 字节 | 151 字节 |
| 外层选定工作／收尾调用 | 40／3 | 40／3 |
| 峰值／末态已知句柄 | 8／0 | 8／0 |

子角色直接调用冻结 V5 的消息接收函数，独立生成自身出生标识的合成摘要。外层把原句柄的真实退出与子侧回报中的 PID、出生时刻绑定。每路先按 `PeekNamedPipe` 的实际可用量读入有界缓冲，再独立核对末次 EOF。两组均保全 stdout、stderr 原字节及 SHA-256，各角色退出与最终关闭实测通过。

V110 已列的一次接收请求仍按 4,096 字节计。新增实测明确了外层回读两路及 EOF 的独立计费责任。当前 144／151 字节和 40／3 调用仅覆盖两条具名合成路径。正式外层仍须绑定实际可信发送者、实际受保护载荷、完整回报与失败并存上界、超时保管，以及同次来源账。V113 的 5,691 字节条件余量尚未作正式分配。

本轮未生成正式计划，V5 正式候选产物原字节已复核。正式 Native、原 R56 和原 28／54 启动均为 0，Native 余 1 次。G2 保持 active。

- [挂起、单次发送和原柄收集夹具](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_NATIVE_ENTRY_V5_PREBOUND_TRANSPORT_COMPONENT_V1.c)
- [两组独立验收回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_NATIVE_ENTRY_V5_PREBOUND_TRANSPORT_BUILD_V1/acceptance.json)
- [正向 stdout 原字节](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_NATIVE_ENTRY_V5_PREBOUND_TRANSPORT_BUILD_V1/valid.child.stdout.raw)
- [错误摘要 stderr 原字节](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_NATIVE_ENTRY_V5_PREBOUND_TRANSPORT_BUILD_V1/wrong_digest.child.stderr.raw)
