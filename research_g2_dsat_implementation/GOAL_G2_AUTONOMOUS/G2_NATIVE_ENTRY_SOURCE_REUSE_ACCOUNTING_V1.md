# 原生入口来源费用与复用边界

V8 为入口及收集器预留 262,144 字节，另有 161,848 字节尚未分配。若维持其余各角色的候选数值，这两项共提供 423,992 字节。本次以 Origin15 的两份原回证为依据，按规范路径、卷与 File ID、文件长度逐项匹配 Root19 映像和 S22 的正文散列记录。

| Root19 所见系统 DLL | S22 已列同物正文长度（字节） |
|---|---:|
| ntdll.dll | 2,575,008 |
| KERNEL32.DLL | 862,016 |
| KERNELBASE.dll | 4,288,152 |
| apphelp.dll | 678,520 |
| ADVAPI32.dll | 795,272 |
| msvcrt.dll | 716,104 |
| sechost.dll | 716,136 |
| RPCRT4.dll | 1,182,928 |
| 合计 | 11,814,136 |

Root19 的第九个映像是自身 EXE，由 Root19 单独散列。上表中最小的单件为 678,520 字节，已比外层的条件剩余量多 254,528 字节。若后继入口实际加载全部八件，并保持 S22 现有读账，同时对八件各完整复读一次，则仅以八件正文替换现有入口份额，条件小计为 33,392,584 − 262,144 + 11,814,136 = 44,944,576 字节。比 32 MiB 多 **11,390,144 字节**。入口 EXE、EOF 请求、引导输入、失败收尾和收集器费用还需计入。实际后继依赖集合和正式运行费用均待证。

新的工程约束是先解决正文核证的归属和时序，再冻结后继入口。标准 Win32 路线可采用按物理对象只散列一次、由受信角色持续持有原件的方式。对上表八件，若把一次散列从 S 移到更早的有权角色，联合账须在 S 减去对应正文读取，并在该角色完整计入同一笔。此次合账只证明重复读取的条件下限，台账中的任何旧预留均未据此扣除。

现有 Authority7 AddLease 从创建 Root 前开始固定原件，终态再核同物，但它的租约只提供身份和持有窗口。S22 catalog_reference／pin_file 仍完整散列，Root19 root_provider_metadata 只比对映像与受信目录项。接线需保留以下依赖顺序。

1. 在首次受监督执行前，由合格的早期角色绑定实际代码提供体、保护链和可核的完整散列。后续角色必须核对独立证据的发行者、实际映像与同一原件的映射，并覆盖原件从使用前到终态的连续保管。
2. 对后续角色仍需解析或执行的正文，保留实际读取及其费用。若使用继承或复制 File Handle，应保持 SHA 读取和数据消费的文件偏移责任独立。事后散列只能用于有已证前部信任和完整连续性记录的情形。
3. 同一外层角色还要维持 R57 的独立终止权。为保证停止期间的字节锁连续性，优先继续评估 V75 已列的停止域外保管方案。每路写句柄继承、写者终态、保管柄关闭和读回各自按实际代码计费。

本记录为已知八个对象的配对实证及条件账。通用迁移适用最新的范围决定。后继代码和最终引导权源尚未验收，正式 Native 启动 0 次，剩余 1 次。

- [Origin15 的 Root19 映像记录](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ORIGIN_COMPONENT_V15_ROOT/ROOT_RECEIPT.json)
- [Origin15 的 S22 物理原件散列](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ORIGIN_COMPONENT_V15_S/supervisor_receipt.json)
- [V8 原候选费用](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_TIGHT_NATIVE_JOINT_RESOURCE_CANDIDATE_V8.json)
- [迁移指令最新决定](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_NATIVE_CREATOR_INSTRUCTION_SCOPE_DECISION_V2.json)
