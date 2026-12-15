# R56 ROOT 源码受保护位置与发布准备

原候选 ROOT 位于研究目录下。对现有父目录的实际 `AccessCheck` 显示，普通令牌当前最大权限为 `0x1701bf`：其中 `FILE_DELETE_CHILD` 位未授予，但包含 `WRITE_DAC`；该目录由普通用户所有且 DACL 未保护。已有受保护代码根由 Administrators 所有，普通令牌最大权限为 `0x1200a9`，通过当前来源保护门。原父目录不作 ACL 修改。

后继候选将 ROOT 三份源码定位到新建目录 `D:\G2-CC02-FormalHostCode-V1\G2_R56_ROOT_SOURCE_V1`。H 的控制路径门仅额外接受该目录内精确的 `root-ticket.json`；H 与 L 的来源路径门仅额外接受精确 `root_provider.py`。原研究目录内控制路径保持，目录外其他文件、路径遍历及备用流继续拒绝。12 项路径对照通过；文件系统元数据在该对照中为替身，正式对象另需实际核验。

| 文件 | 字节 | SHA-256 |
| --- | ---: | --- |
| ROOT | 58,220 | `3c66764114cde6cc43dbdbbf6815c11da47e6264c817561f77689b2075709c47` |
| H | 61,392 | `319d177f60d5f8f2dc28e6c87f6c2e76f2431b556583125725aeeff0164a7c38` |
| L/W | 77,359 | `f899b753c18432bc55da6f524e5a5860a9b16ba2ab09dad9400565407544eff1` |

一次性准备计划绑定上述 **3 个文件、1 个新目录、196,971 字节**，沿用已实测的受保护运行包发布程序：先同时固定、散列并复位全部来源，再新建、按实际令牌检查 DACL 和读回；失败留存现场。三源柄只读对照和普通令牌的创建前拒绝均已通过。目标目录在本记录形成时不存在。

准备阶段具名正常路径的条件账，加外层预留为 **494 / 8,000 次调用、1,358,468 / 33,030,144 个请求读取字节**；正文、最大日志与最终记录及外层写预留合计 **743,787 / 16,777,216 字节**。解释器加载、隐式系统 I/O、全部异常和内存峰值仍须独立观察；这些准备费用与正式 2 MiB 证据及 32 MiB 来源合同分开。

该准备不启动正式 ROOT、H/L/W 或 Native。发布后须独立复核真实对象、源码与实际发行者连续性；原 28／54 Driver 路径和完整联合预算继续待证。正式 Native 启动记录 0 次、剩余 1 次。

- [父目录实际权限](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_SOURCE_PARENT_ACCESS_COMPONENT_V1/actual.json) · [12 项路径对照](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_PROTECTED_ROOT_REBIND_CANDIDATE_V1/scope.terminal.json)
- [发布计划](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_ROOT_SOURCE_PUBLICATION_V1/plan.json) · [发布程序](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_ROOT_SOURCE_PUBLICATION_V1/publish.py) · [三源柄对照](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_ROOT_SOURCE_PUBLICATION_V1/source_preflight.actual.json)
