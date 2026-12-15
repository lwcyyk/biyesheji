# 21 个系统映像当前对象的同柄散列与持有

对 V270 的 21 个当前系统路径对象，独立普通进程使用实际管理员链接识别令牌与现有 SDK，按 `require_unique_link=False` 打开并同时持有只读、禁止写共享的文件柄。每个对象同柄读取完整正文、核 EOF，随后检查 File ID、长度、链接数、受信所有者、受保护 DACL 和普通令牌有效权限；在全部 21 柄同窗持有时再次核末态身份。21 项均与 V270 的当前 File ID 和长度一致，链接数仍为 2，权限条件通过。

本次完整返回正文合计 **25,093,880 字节**，21 项各自 SHA-256 和对象身份见原始回证。SDK 具名账为 **870 次 I/O／Win32 charge、25,251,973 个请求字节、784 次时钟 charge**；解释器初始化、外层和关闭后的进程退出另计。全部 21 个文件柄、识别令牌及进程／令牌查询柄均记录关闭，SDK 跟踪活体和待确认保留对象为 0。

该对照证明本次观察窗口内，现有 SDK 可在允许已知硬链接的条件下读取并保持这些当前对象；生产 ROOT 的默认单链接门没有改变。结果尚未把这些文件柄绑定到先前或未来进程的实际映像加载对象，也未排除持有前已存在的可写映射。它不能直接作为完整发行者资格或正式来源复用证明。

此次读取属于独立研究核验。V269 所列“运行包并集和全部 21 个系统对象各读一次”的条件价格仍超 32 MiB；实际正式清单和超限状态保持 UNKNOWN。正式 Native 启动记录 0 次、剩余 1 次。

- [21 项同柄摘要、权限与完整 SDK 事件](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_SYSTEM_IMAGE_GUARDED_HASH_COMPONENT_V1/actual.json)
- [核验程序](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_SYSTEM_IMAGE_GUARDED_HASH_COMPONENT_V1/probe.py) · [前次对象形态](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_SYSTEM_IMAGE_AUTHORITY_ACTUAL_V1.md)
