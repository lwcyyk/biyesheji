# R56 相对目录创建直接 ABI 组件

隔离后继采用 R56 已有的 Windows `ConvertStringSecurityDescriptorToSecurityDescriptorW`、`NtCreateFile` 和 `LocalFree` 调用，记录转换、原始目录柄、NTSTATUS、创建信息和描述符释放状态。目录名与 SDDL 在派发前进行有界检查；目录创建使用已持有的父目录柄、`FILE_CREATE` 和原有目录选项。该工作沿用标准接口，未提出新的研究机制。

[普通账户合成夹具回证](R56_ABI_NTCREATE_DIRECTORY_COMPONENT_V1/actual.json)显示：一个新目录创建成功，`Information=2`，原始柄与重新打开的柄返回同一 File ID；同名再创建返回 `0xc0000035`，原目录身份保持。无效 SDDL 在目录调用前返回 Win32 87，七种不合格叶名在派发前拒绝，相关目录及父目录柄均已关闭。两次已转换描述符均报告 `LocalFree` 成功。

另用 R56 冻结的管理员所有者 SDDL 做[普通账户对照](R56_ABI_NTCREATE_DIRECTORY_COMPONENT_V1/admin_owner_actual.json)：转换成功，创建返回 `0xc000005a`（`STATUS_INVALID_OWNER`），未返回目录柄，描述符释放成功。这证明当前普通角色的该次尝试被拒绝；提升角色的实际成功路径仍需独立验证。

| 文件 | 字节 | SHA-256 |
| --- | ---: | --- |
| [候选 C 源](R56_ABI_NTCREATE_DIRECTORY_COMPONENT_V1/g2_platform_abi.c) | 40417 | `d98579e7e28d07e1cee9d7b3b4ea3982ab5f9b79b3d799b9b9362e94308fe289` |
| [组件二进制](R56_ABI_NTCREATE_DIRECTORY_COMPONENT_V1/build/g2_platform_abi.cp312-win_amd64.pyd) | 32768 | `21508237cf667664e8857e182bfb573f1a170273d76b05c02264a99525a34448` |
| [创建和冲突对照](R56_ABI_NTCREATE_DIRECTORY_COMPONENT_V1/component.py) | 4384 | `85beeb9d8411d1ce9ad8e69a269574404207fcc763a8d832db86f547345cac04` |
| [创建和冲突回证](R56_ABI_NTCREATE_DIRECTORY_COMPONENT_V1/actual.json) | 1703 | `c3fc46d443247a0c7fd25098bee996d2679c5983515d742b0b1d36c4a76650b5` |

转换成功但 `LocalFree` 返回未释放指针时，候选保留该指针和失败状态；其真实失败与中断恢复路径尚未实测。整个调用分阶段保留 UNKNOWN，实际 ROOT 的父柄保管、提升角色和正式 SDK 接线仍待验证。附带的本地描述符与目录创建调用须计入 R1–R8；正式 Native 启动 0 次、剩余 1 次，G2 目标继续 active。
