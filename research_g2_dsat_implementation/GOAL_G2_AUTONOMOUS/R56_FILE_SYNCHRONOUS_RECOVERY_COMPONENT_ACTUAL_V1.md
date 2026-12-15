# R56 文件创建返回槽接线组件

候选将固定 `CREATE_NEW` 文件创建接到 R56 的句柄预留和 SDK `OwnedHandle`，并在同线程同步调用展开后，对确认已返回的原始柄进行至多一次接管。原始调用状态保留 UNKNOWN，接管开始后的中断状态禁止重复接管。候选另外检查文件创建待处理记录；正式接入时，调用方须使用该检查并避免重复登记同一柄。此处使用标准接口和既有返回槽，未提出新的研究机制。

[隔离回证](R56_FILE_RECOVERY_COMPONENT_V1/actual.json)使用实际 R56 `Bridge`、`Protection.close` 和 SDK `OwnedHandle`，以及合成目录和模拟额度：

- 正常文件创建后通过 SDK 写入七字节并落盘，关闭后回读一致；同名创建返回 Win32 80，原内容保持。
- 原生创建返回后注入 `MemoryError`，原异常和 UNKNOWN 结论保留；原始柄登记一次并关闭，重复接管被拒绝。
- 接管失败保留 `RECOVERY_ADOPTING`，受检清理返回 `FILE_RETURN_SLOT_UNKNOWN`；未证明无副作用的其他创建失败也被拒绝。对应合成夹具的已确认原柄随后单独关闭。

正常夹具的 SDK 账记录 7 次调用、7 字节写入；异常夹具记录 5 次调用。源码读取、解释器和模块初始化、父柄创建、对照回读、外层监督及其余失败路径不在该局部账中。路径资格、真实额度和提升角色由外层证明。

| 文件 | 字节 | SHA-256 |
| --- | ---: | --- |
| [文件桥接候选](R56_FILE_RECOVERY_COMPONENT_V1/file_bridge.py) | 5250 | `6344342c98edd12a176d54993d1d01c66fdef4e46185d04c2e476b995a796315` |
| [组件程序](R56_FILE_RECOVERY_COMPONENT_V1/component.py) | 6762 | `cef0546f53e0426903ef45e20136757de5c588fae5d4c6f59e4586b9c39b083a` |
| [组件回证](R56_FILE_RECOVERY_COMPONENT_V1/actual.json) | 1589 | `3e413f60579336cfa5ff523c930c105f78143fd7534bf290c8eb9036623d163c` |

候选尚未接入正式 ROOT；进程崩溃、跨进程恢复、独立恢复权源和 R1–R8 全链资格仍待证明。正式 Native 启动 0 次、剩余 1 次；G2 目标继续 active。
