# R56 目录创建返回槽接线组件

候选桥接函数沿用 ROOT 的父目录柄、目录额度预留和 `pending_creations` 记录，将 `NtCreateFile` 候选的返回帧在派发前放入待处理记录。标准 Windows 接口与既有返回槽用于工程接线，未提出新的研究机制。

[隔离组件回证](R56_DIRECTORY_ABI_BRIDGE_COMPONENT_V1/actual.json)覆盖正常创建、同名冲突、无效 SDDL 和原生调用返回后的 `MemoryError`。故障对照中，原调用方状态保持 `CALL_DISPATCHING` 和 UNKNOWN；保留的原返回帧显示原生调用已返回、目录柄已取得且描述符已释放。随后使用该原始柄读取 File ID 并显式关闭，期间未重复创建。

合成桥接器在组合调用前预留目录额度：即使后续 SDDL 转换失败，该夹具仍保守计入一次目录额度。正常夹具对转换及释放计两次调用，对目录创建计一次调用及 24 字节请求。实际 R1–R8、异常恢复责任、内部辅助调用及所有源文件的读取费用仍待联合计量。

| 文件 | 字节 | SHA-256 |
| --- | ---: | --- |
| [桥接候选](R56_DIRECTORY_ABI_BRIDGE_COMPONENT_V1/directory_bridge.py) | 3120 | `b792230d49e5725055661654edf6a2371816298a83c40e43a1ee4f124f466b96` |
| [组件程序](R56_DIRECTORY_ABI_BRIDGE_COMPONENT_V1/component.py) | 6010 | `4487b3448d3aaf15b9783adb4e5a616c2c1c71a474c193b0220d269ee72b0a4d` |
| [组件回证](R56_DIRECTORY_ABI_BRIDGE_COMPONENT_V1/actual.json) | 1023 | `c514e2dbb2e95fa6d1dc7e336d7e09bf6e99a2e8f080c8b98cb4713ed38386b7` |

该测试使用模拟 Protection、账本和 OwnedHandle；真实 SDK 对象、提升角色、独立恢复权源及 ROOT 全链尚未接入。正式 Native 启动 0 次、剩余 1 次；G2 目标继续 active。
