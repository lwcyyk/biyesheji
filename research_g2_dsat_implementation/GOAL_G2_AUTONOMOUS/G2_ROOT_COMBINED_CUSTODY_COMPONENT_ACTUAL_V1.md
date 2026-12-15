# V189：Root 来源与原始流的同次隔离组件对照

在同一个 Root 派生诊断子进程内，依次执行 39 句柄预登记、父／Job 数值槽认领、合成配置收紧、11 对提供者的权限／文件身份检查、四路空原始流认领及父映像来源比较。发行者与映像内存资格标志仅由夹具合成设置；标准流、父进程和 Job 数值槽使用合成事件，未证明正式进程权限。父来源使用持有方实际运行的 Python 映像，子进程未启动正式 Root、S 或 Native Job。

| 对照 | 结果 | 工作／收尾调用 | 元数据请求 | 句柄账本及峰值 |
| --- | --- | --- | --- | --- |
| 父映像节与来源同物 | 接受，四路文件认领 | 268／40 | 25,436 字节 | 41／41，41 槽均取得关闭返回 |
| 父映像节替换为另一来源的节 | `PARENT_SOURCE_BACKING_OR_CLEANUP`，拒绝 | 263／43 | 25,388 字节 | 41／41，41 槽均取得关闭返回 |

两次子进程的显式来源正文读取和写入请求均为 0；持有方各自对自身 Python 原件请求 106,328 字节正文及 1 字节 EOF，提取的映像范围为 106,496 字节，并在子进程终态时继续持有包括该原件、11 个提供者和 4 个空文件在内的 16 个原柄。每次另有诊断程序 280,576 字节正文用于持有方构建摘要核验；其底层请求次数、系统映射／加载隐式 I/O、外围捕获和持有方其他费用尚未完整计入。每次子进程原柄终态及两路 EOF 已记录，正向退出 0，异物拒绝退出 5。两组共新建并保留 8 个零长度合成文件，前后身份一致。

父来源组件产生的附加句柄使本次账本从初始 39 槽增至 41 槽；V179 的 32 槽条件界和 V182 的 39 槽示例均不能直接用于此组合。按旧夹具每新增槽 143 字节的最大宽度形状，仅把 V179 的 32 槽条件上界扩至 41 槽会增加 1,287 字节；该算式还未计入标准句柄查询行或本次新增字段，不构成当前完整报告上界。实际报告超额与否保持 UNKNOWN。

该组件未验证真实受保护 ACL、Writer／EOF、真实 Entry 的 1,449,984 字节映像范围、正式发行者权源、实际 Root 报告或全链 R1–R8。配置与资格均为合成输入，先前受保护生产路径和原件保持原样。正式 Native 启动 0 次、剩余 1 次。

- [组合诊断源码](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ROOT_COMBINED_CUSTODY_COMPONENT_V1/root_combined_diagnostic.c)，SHA-256 `0a514ecb496ed59eb80b235ce243c14df02b60ac62e0aa720ca51708bd19eb57`。
- [同物对照](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ROOT_COMBINED_CUSTODY_COMPONENT_V1/terminal.json)，SHA-256 `a54748b3b07a06c036f483f5315f9deb34b9436feded3d7989448104c4bd00f2`。
- [异物拒绝对照](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ROOT_COMBINED_CUSTODY_MISMATCH_COMPONENT_V1/terminal.json)，SHA-256 `103858a89412711ec31de1c715f0ecb9aeab7df797f3b6a5b2248f3144db7c71`。
