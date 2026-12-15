# Native V5 发布构建与计划正文上界

S29 的来源检查入口与正式入口分别读取 `joint_proof`。两个入口在同一次执行中互斥，因此这一检查没有产生正文减项。V5 改用同源构建，诊断产物保留两条自检命令，发布产物在编译阶段省去自检代码。V4 的保护预检、实际派发、消费、创建、封存和回报函数在继承的源片段中逐字保留。

| 产物或实测 | 结果 |
| --- | --- |
| V5 发布产物 | 229,888 字节，较 V4 `/O1` 少 6,144 字节 |
| V5 诊断产物 | 236,032 字节，两条自检和未保护映像拒绝结果与 V4 对应回证一致 |
| V5 发布入口 | 两条诊断命令均未启用，实际派发在同一保护映像门拒绝，创建与恢复均未发出 |
| PE | ASLR、高熵地址、NX、CFG、CET 标记齐备，直接依赖仍为 KERNEL32、ADVAPI32、ntdll |
| 同原进程加载观察 | 实际装载同一组 8 个系统 DLL，卷／File ID、长度和 SHA-256 与 V111 一致 |
| 原进程及双路回证 | 退出 2，stdout 和 stderr 均完成同物读回和 EOF，末态已知柄 0 |
| 观察器正文和 EOF 请求 | 11,498,707 字节，较 V4 `/O1` 的对应观测少 6,144 字节 |

根据当前计划解析器要求的全部字段，以最多六位槽号、被解析数字的最大十进制宽度、固定路径和固定摘要宽度计算规范紧凑 JSON。采用这份字段投影时，正文至多 2,526 字节，含一次 EOF 请求为 2,527 字节。完整研究描述和出处仍保存在锁定的伴随材料中。本轮只推导字节界，正式计划尚未生成。

| 条件 R2 | 字节 |
| --- | ---: |
| V112 保留 `kernel.appcore.dll` 本体和 EOF 的小计 | 33,552,358 |
| 减去一次入口正文的实测缩减 | −6,144 |
| 加入紧凑计划正文与 EOF 上界后的条件小计 | 33,548,741 |
| 相对 32 MiB 条件余量 | 5,691 |

该合账沿用已列来源项，仅覆盖上述计划形状。受保护宿主的自然加载、最早信任链、正式传输与观察者收尾和全员费用继续待证。正式实际用量仍为 UNKNOWN，R2 未作正式分配。V5 发布产物尚未发布到实际保护路径。

正式 Native、原 R56 和原 28／54 启动均为 0，Native 余 1 次。G2 保持 active。

- [V5 同源构建开关](D:/毕业设计/auth-lifecycle/native/g2_native_entry_authority_v5.c)
- [发布构建](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_NATIVE_ENTRY_V5_RELEASE_BUILD_V1/build.json)
- [正式候选的原进程加载回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_NATIVE_ENTRY_V5_RELEASE_LOAD_CENSUS_BUILD_V1/acceptance.json)
- [紧凑计划与 R2 条件账](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_NATIVE_ENTRY_V5_RELEASE_BUILD_V1/r2-compact-candidate.json)
