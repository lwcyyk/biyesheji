# R56 链接令牌直接 ABI 组件

在隔离目录中从已核验的 41 项 `g2_platform_abi.c` 派生 42 项组件，旧源码和已发布受保护副本保持原字节。新增固定调用使用 `GetTokenInformation(TokenLinkedToken)` 和本地预初始化返回结构，在恢复 GIL 前记录原始返回值、同线程 LastError、句柄、返回长度及所有权状态。普通原始元数据调用继续在派发前拒绝此类别。候选仍使用 Windows 标准接口，未提出新的研究机制，也未宣称相对通用实现的性能优势。

MSVC `/W4 /WX` 构建退出 0；[非正式组件回证](R56_ABI_LINKED_TOKEN_COMPONENT_V1/actual.json)显示无效句柄返回 Win32 6 和 UNCONFIRMED，旧元数据入口在调用前拒绝类别 19；当前普通进程的真实查询返回 8 字节结果和一个 OWNED 句柄，该句柄及用于查询的自身令牌句柄均明确关闭。返回的链接令牌仅用于确认返回与关闭，未用于模拟、创建进程或访问其他对象。

| 文件 | 字节 | SHA-256 |
| --- | ---: | --- |
| [候选 C 源](R56_ABI_LINKED_TOKEN_COMPONENT_V1/g2_platform_abi.c) | 31502 | `2eb083eb1af816182b16311bee000c2fa5e65a65be166d6f4b264e78f151d5b1` |
| [组件二进制](R56_ABI_LINKED_TOKEN_COMPONENT_V1/build/g2_platform_abi.cp312-win_amd64.pyd) | 28672 | `d65e10210af441bdc392cb0411413a67f0ca1af48722410da79517b2675e02bb` |
| [组件程序](R56_ABI_LINKED_TOKEN_COMPONENT_V1/component.py) | 2783 | `d1f6aff7c111731dd2f158fe662b10d436bcc3c9112d30a5d29b146498fceb99` |
| [组件回证](R56_ABI_LINKED_TOKEN_COMPONENT_V1/actual.json) | 726 | `bbf92891dc9a132dd0f22a40990e22554eb9c41bca5d21cb92b5e8ecfcf3968a` |

本结果仅覆盖一个普通进程的成功和无效句柄对照。提升令牌链、线程异常时的完整保管、R56 SDK 接线、受保护发布、其余至少 11 个具名接口、映像差额及 R1–R8 联合预算继续待证。正式 Native 启动 0 次、剩余 1 次；G2 目标继续 active，尚未完成。
