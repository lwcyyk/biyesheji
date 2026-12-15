# 保护路径 Entry6 的实际加载观察

提升观察器从 V118 发布的保护路径启动 Entry6，并在原进程执行期间接收 Win32 加载事件。观察器以完整散列过的同一保护原文件句柄保管 Entry6，逐个比对加载事件提供的系统文件原柄、实际路径、File ID、长度和 SHA-256。观察范围从进程创建到宿主权限门拒绝后退出。

| 项目 | 实际结果 |
| --- | --- |
| 观察器原进程 | PID 33628，出生 `134404460318079994`，退出 `134404460319426344`，退出码 0 |
| Entry6 原进程 | PID 47420，出生 `134404460318655190`，退出 `134404460318905912`，退出码 2 |
| Entry6 初始令牌及 Job | 同账户提升主令牌，恢复前实际位于 Job 内 |
| 映像事件 | Entry6 与 8 个系统 DLL，15 个调试事件，卸载 0 |
| 系统对象比较 | 8／8 与 V117 工作区观察的路径、卷／File ID、长度及 SHA-256 一致 |
| Entry6 回报 | `ENTRY_EXPECTED_HOST_AUTHORITY`，Root 创建与恢复均未发出 |
| 原始输出 | stdout 682 字节、stderr 0 字节，各自同物读回并核到 EOF |
| 加载观察器末态 | 选定工作／收尾调用 162／151，已知句柄 0 |
| 观察器正文及 EOF 请求 | 11,498,709 字节，含 Entry6、8 个 DLL 和两路输出 |

本次使用受控加载事件观察，Entry6 继承工具 Job，结果覆盖拒绝前的保护路径实际加载。V120 对 `kernel.appcore.dll` 等九个来源对象的限权映射交接覆盖的是独立合成作用窗，两次记录通过相同的物理身份和摘要关联。正式无 Job 宿主下的完整加载、从最早受信角色起的连续保管、全部角色的联合费用及失败收尾仍待验证。

本次计划读取、Root／S／P 启动、新 Job 和正式 Native 启动均为 0，正式 Native 剩余 1 次。原 R56 和原 28／54 回归启动仍为 0，G2 保持 active。

- [提升观察器及原进程终态](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_PROTECTED_ENTRY6_LOAD_CENSUS_BUILD_V1/terminal.json)
- [Entry6 原始 stdout](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_PROTECTED_ENTRY6_LOAD_CENSUS_BUILD_V1/child.stdout.raw)
- [九对象限权交接对照](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_SHARED_SOURCE_NINE_PROVIDER_ACTUAL_V1.md)
