# 停止域外保管六路上限锁的 Windows 实测

在普通账户的固定合成组件中，外层创建六份空文件，逐件在偏移 64 上排他加锁。三个写者各继承两份追加专用柄，外层保留原锁柄。使用明确的 Job 属性列表挂起创建时，三个原进程均在恢复前通过同一 Job 的成员核验。每个写者成功填满两路各 64 字节，追加第 65 字节遭遇 Win32 33 并实际转移 0 字节，然后在仍持有追加柄时发出就绪信号。

外层已证明自身不属于该临时 Job。它发出一次 TerminateJobObject，使用返回的原进程柄核对三个出生标识、退出和退出码。Job 会计活跃数归零且实际 PID 清单为空后，外层以同 File ID 的独立文件柄逐件探测。所有上限重叠锁仍冲突。原锁显式解除后，原柄同步并关闭，重新打开的同物文件读回预期 64 字节、SHA-256 和 EOF，重叠锁也可以重新取得。

| 项目 | CREATE_NO_WINDOW | DETACHED_PROCESS |
|---|---:|---:|
| 停止前实际 PID 清单 | 3 个写者、3 个 conhost.exe | 3 个写者 |
| Job 会计活跃数／停止后数 | 6／0 | 3／0 |
| Stop 后仍有效的外层上限锁 | 6／6 | 6／6 |
| 保全、同步、同物读回 | 6／6 | 6／6 |
| 外层工作／收尾选定调用 | 153／208 | 144／208 |
| 外层峰值／末态已知持有柄 | 17／0 | 17／0 |
| 外层正文读取请求 | 390 字节，含 6 次 EOF 请求 | 390 字节，含 6 次 EOF 请求 |
| 外层退出 | 2，实际成员向量超出写者集合 | 0，实际成员向量通过 |

初版在只有会计计数的情况下，于 6 个活动计数处拒绝完成，随后停在保管状态。我用原 PID、出生 FILETIME 和确切影像重新取得同一组件的观察柄，确认两个条件都已有证据才结束该组件，即原三个写者终态及 Job 活跃数 0。独立探针先观察到六处锁都有效，组件退出后六处都可重新获取，原始六份文件各为预期的 64 字节。保留该初版部分结果及独立处置记录。

本轮结果支持将六路锁留在停止域外，以及在本机采用分离控制台启动方式控制这类额外成员。初版保管者持有原锁跨越停止，对照还核清了新增成员均为 conhost.exe。完整接线需在实际受限令牌和正式 Root/S/P 树上保留继承白名单，计价每个真实主体的工作、失败和收尾。临时合成文件的权限、停止返回未知、残留写者以及最早保管方来源继续分别验收。正式 Native 启动 0 次，剩余 1 次。

- [首轮独立锁观察](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_EXTERNAL_RAW_KEEPER_BUILD_V1/independent-lock-check.json)
- [首轮保管者终态](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_EXTERNAL_RAW_KEEPER_BUILD_V1/keeper-retirement.json)
- [无窗口组原始回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_EXTERNAL_RAW_KEEPER_BUILD_V2/no-window/stdout.raw)
- [分离控制台组原始回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_EXTERNAL_RAW_KEEPER_BUILD_V2/detached/stdout.raw)
- [Win32 Job PID 清单](https://learn.microsoft.com/en-us/windows/win32/api/winnt/ns-winnt-jobobject_basic_process_id_list)
