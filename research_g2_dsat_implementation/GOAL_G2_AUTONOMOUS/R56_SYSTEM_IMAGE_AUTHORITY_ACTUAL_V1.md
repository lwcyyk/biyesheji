# R56 已观察系统映像路径的当前对象形态

对 V269 的 ROOT 冷启动样本列出的 21 个系统映像路径，使用实际管理员控制台的链接识别令牌逐项打开当前对象，只查询 File ID、链接数、所有者、DACL 和有效权限。结果：

- 21 个当前对象的卷／File ID 各不相同，文件长度合计 **25,093,880 字节**；每项链接数均为 **2**。
- 21 项所有者均在当前 ROOT 的受信集合内，DACL 保护位均为 true；普通令牌的最大权限均不包含 `0x000d0156` 写入类掩码。
- 当前 SDK `hash_and_pin` 默认要求单链接；`Protection.protected` 的对象形态检查也默认要求单链接。因此，如果正式 ROOT 直接按这些当前路径／对象调用现有 `pin_source`，这 21 项均会在单链接形态门被拒绝。

检查进程的 SDK 账为 **287 次调用、133,376 个请求字节**；这是元数据及权限查询，没有读取系统映像正文。相关柄关闭，SDK 跟踪活体与保留柄均为 0。当前对象 File ID 与之前通过进程映像路径观察到的加载对象之间尚未建立同物关系；本次结果不能证明当时加载的映像字节、排除旧映射或认证全部系统来源。

因此，V269 的“21 个路径各完整读取一次”仍是条件性价格；本次补充了这些**当前路径对象**各不相同和各有两个硬链接的事实。不能通过删除或改写系统硬链接处理这一问题。后续需要确定实际加载对象的可核验身份及成熟来源证明，并针对已知系统硬链接审定等效的保管与读取责任，再合入 32 MiB 和故障账。正式 Native 启动记录 **0 次、剩余 1 次**。

- [21 项当前元数据与权限](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_SYSTEM_IMAGE_AUTHORITY_COMPONENT_V1/actual.json)
- [核验程序](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_SYSTEM_IMAGE_AUTHORITY_COMPONENT_V1/probe.py) · [四角色采样及条件价格](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_ROLE_SOURCE_PRICING_ACTUAL_V1.md)
