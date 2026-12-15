# 新 Entry 构建与现有 Keeper 的合成交接

将已有 Keeper 诊断组件绑定至 V205 身份检查后继的 Entry 诊断映像，完成两次独立组件对照。Keeper 持有来源原柄及 11 项提供者，挂起创建 Entry，以子进程实际 PID／创建时间生成合成摘要帧，关闭发送端和启动副本后恢复 Entry。帧内计划路径与摘要仍为夹具，组件没有创建正式计划或激活正式 Native。

| 对照 | 实际结果 |
| --- | --- |
| 正确出生摘要 | Entry 接受帧、核对实际父进程、匹配提供者及自身映像，退出带合成成功标记；Keeper 退出 0 |
| 错误出生摘要 | Entry 以 `JOINT_SYNTHETIC_BIRTH_DIGEST_MISMATCH` 拒绝，退出 4；Keeper 退出 0 |
| 继承句柄收尾 | 两条均登记 25 个待处理柄、关闭 25 个、未解决 0；错误摘要在提供者接管前发生 |
| 终态与原始流 | 两条 Keeper 和 Entry 均由各自原进程柄确认终态；每个进程的 stdout／stderr 分别到 EOF |

正确样本中 Entry 观察到的发行者 PID／创建时间与 Keeper 的原柄一致，提供者掩码为 2295，Keeper 在核验后仍存活。该诊断 Keeper 处于普通工具环境，`no_job=false`、`formal_issuer_qualified=false`；其合成帧、普通工作区原始流及诊断命令不能作为真实发行者、受保护计划或完整正式执行的证明。

正确样本 Keeper 显式来源请求 **12,578,766 字节**，元数据缓冲请求 **99,920 字节**，工作 586／收尾 40 次、已知句柄峰值 48；Entry 管道来源请求 4,096 字节，元数据缓冲请求 33,804 字节，工作 285／收尾 25 次、已知句柄峰值 25。独立外层、加载器、子进程原始写入及全部失败域仍单列。

与 V177 的不同诊断构建比较，Keeper 来源请求增加 **7,347 字节**：Entry 映像增加 7,168 字节，Entry stdout 回读增加 179 字节。Keeper 元数据和工作／收尾调用在该具名对照中不变；Entry 元数据增加 100 字节、工作增加 28 次、收尾不变。该对照不构成正式构建完整预算上界。

新组件使用的 Keeper 诊断映像为 50,688 字节，SHA-256 `9598426c32bfdbc5681557eb07607d735d6affae2a324e883a26e0908980671f`；Entry 是 V205 诊断映像，PE 映像范围 1,466,368 字节。两个文件均只在研究目录使用，未发布。

当前仍需合格的实际发行者、受保护动态计划和来源原柄连续保管、完整故障／关闭及 R1–R8 与联合预算。正式 Native 启动 0 次、剩余 1 次，G2 仍未完成。

- [正确帧原始回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_KEEPER_LINEAGE_ISSUER_HANDOFF_COMPONENT_V1/good.terminal.json)。
- [错误帧原始回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_KEEPER_LINEAGE_ISSUER_HANDOFF_COMPONENT_V1/bad.terminal.json)。
- [组件源码](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_KEEPER_LINEAGE_ISSUER_HANDOFF_COMPONENT_V1/keeper_component.c)，SHA-256 `3601661df7ad3dce76bcdd256fdbb4e8f19e45d12070824220b366203304ae36`。
