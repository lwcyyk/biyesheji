# R56 H 无 ctypes 摘要启动组件

候选用既有直接 ABI 的固定 `NtQueryObject(ObjectBasicInformation)` 返回槽替换 H 在读取上游摘要前的 ctypes 查询，保留文件类型、64 字节长度、只读访问掩码、十六进制内容和 EOF 检查。查询前登记返回帧；调用中断时保留 UNKNOWN。该工作使用标准 Windows 接口，未提出新的研究机制。

[五个合成子进程回证](R56_H_DIRECT_BOOTSTRAP_COMPONENT_V1/actual.json)显示：只读柄通过，局部账为 6 次调用、121 字节请求；可写柄在读取摘要前拒绝；非法十六进制和 63 字节文件分别拒绝。原生查询返回后注入 `MemoryError` 时，原调用保持 UNKNOWN，保留帧显示原生查询已返回，文件位置仍为 0。五个子进程均退出 0，`communicate` 完成，标准错误为空；这些子进程均未加载 ctypes。

该 121 字节仅包括组件显式查询和摘要读取请求。五个测试进程的启动、解释器及模块初始化、ABI 二进制读取、父进程监督和原始流封存费用尚未纳入正式账。组件从普通候选目录加载 ABI；初始化前来源保管、受保护发布、实际 H 接线及后续完整执行仍待证明。

| 文件 | 字节 | SHA-256 |
| --- | ---: | --- |
| [启动候选](R56_H_DIRECT_BOOTSTRAP_COMPONENT_V1/h_bootstrap_direct.py) | 1998 | `5b7a5bbedfabfc2eef58c827566928ba53d73500e1e8c1f291b0948a0b52756c` |
| [子进程程序](R56_H_DIRECT_BOOTSTRAP_COMPONENT_V1/worker.py) | 2052 | `1538c1ee454f060319c0506969c46813a5744e00df08a68f6a0e55cd4629347e` |
| [监督程序](R56_H_DIRECT_BOOTSTRAP_COMPONENT_V1/component.py) | 3541 | `a780f34553b5de92c003413e59022167b1224d77041165533f8ca67449c60b00` |
| [组件回证](R56_H_DIRECT_BOOTSTRAP_COMPONENT_V1/actual.json) | 4465 | `6d127cf4df977021145cd7ab006bc6858f1494ee26e3ef0ab6081a662f8cd665` |

正式 Native 启动 0 次、剩余 1 次；G2 目标继续 active。
