# 8 个系统 DLL 的一次散列和跨进程元数据交接

本轮实现了标准 Win32 来源保管组件。保管方以 FILE_SHARE_READ 打开 Origin15 已绑定的 8 个对象，依次核对规范路径、卷与 File ID、精确长度、完整 SHA-256 和 EOF。查询端通过显式句柄列表继承同一文件对象的窄权副本，校验后清除继承标志。原保管柄持有到查询进程的原句柄证实退出后，随后复核身份与长度并关闭。

| 验收项 | V3 实际结果 |
|---|---:|
| File ID、长度和 SHA-256 全部匹配 Origin15 | 8／8 |
| 完整读请求字节，含 8 次 EOF 请求 | 11,814,144 |
| 保管方正文读取调用数 | 103 |
| 每个查询副本授予的访问掩码 | 0x00120080 |
| 保管方记录的工作／收尾调用数 | 215／37 |
| 保管方记录的峰值／末态持有句柄 | 18／0 |
| 原句柄核验的查询进程退出码 | 0 |

0x00120080 为 FILE_READ_ATTRIBUTES、READ_CONTROL 和 SYNCHRONIZE。查询进程以零正文读取额度进入测试，逐件匹配物理身份并成功关闭，其原进程句柄的 PID、出生时间、退出时间和退出码均落盘。表中的 215／37 为保管方所记调用。查询端另有 64 次工作调用和 8 次关闭调用，按成功源路径计算。该费用仍须与真实入口与各执行角色一起计价。

V1 首次测试的手工输入表有 5 条 File ID 宽度错误，组件在第三条输入检查时拒绝，实际读取 3,437,026 字节，原柄全关，退出码 2。V2 由 Origin15 原回证重建 8 条绑定，全部通过同进程对照。V3 复用这组绑定完成跨进程检验。三个版本的源码和已有输出均可复核。

这份证据覆盖相同文件对象、限权交接和该测试作用窗中的一次散列。正式接线仍缺受信入口自身从装载开始的来源证明，以及实际加载映像与被保管对象的绑定。Root 和 S 目前仍按原路径核证，正式 R2 账尚未执行费用转移。R57 的停止域外保管和全故障预算仍待验证。正式 Native 启动 0 次，剩余 1 次。

- [保管组件](D:/毕业设计/auth-lifecycle/native/g2_source_lease_v1.h)
- [V3 源码](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_SHARED_SOURCE_LEASE_COMPONENT_V3.c)
- [V3 原始输出](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_SHARED_SOURCE_LEASE_BUILD_V3/stdout.raw)
- [V3 外部终态记录](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_SHARED_SOURCE_LEASE_BUILD_V3/terminal.json)
