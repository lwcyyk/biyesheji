# R56 识别级令牌复制直接 ABI 组件

在链接令牌候选基础上，新增 SDK 当前使用的固定 `DuplicateTokenEx` 形态：期望访问 `TOKEN_QUERY`、空安全属性、`SecurityIdentification`、`TokenImpersonation`。返回句柄、同线程 LastError 与 OWNED／UNCONFIRMED 状态在恢复 GIL 前记录；原有 42 项索引保持。此工作采用标准 Win32 接口，未提出新研究机制或通用方法之外的优势。

MSVC `/W4 /WX` 构建退出 0。[普通进程组件回证](R56_ABI_DUPLICATE_TOKEN_COMPONENT_V1/actual.json)显示，无效柄返回 Win32 6 与 UNCONFIRMED；对当前进程令牌复制后，`TokenStatistics` 实测类型 2、识别级别 1，原令牌柄和复制柄均关闭。组件未使用返回令牌进行模拟或创建进程。

| 文件 | 字节 | SHA-256 |
| --- | ---: | --- |
| [候选 C 源](R56_ABI_DUPLICATE_TOKEN_COMPONENT_V1/g2_platform_abi.c) | 31926 | `aa004d83832347f5b70368b9e605bb582492636541acef9cc6a88e67df5994c6` |
| [组件二进制](R56_ABI_DUPLICATE_TOKEN_COMPONENT_V1/build/g2_platform_abi.cp312-win_amd64.pyd) | 28672 | `858b93d03c01dd045ab1ae40b5cdf506b3d20c3f15d0d6bc2c483b035cbbccb6` |
| [组件程序](R56_ABI_DUPLICATE_TOKEN_COMPONENT_V1/component.py) | 2403 | `76e2bb95566fb8cc4a9e76781026667e090322dccebc4c7b63f0173c0b23595f` |
| [组件回证](R56_ABI_DUPLICATE_TOKEN_COMPONENT_V1/actual.json) | 570 | `30e75942791638c1908b0d89c2391ae2ead5f26e2438f6a37096c3ab23597902` |

本结果仅覆盖自身普通进程令牌。真实提升角色的链接普通令牌链、`AccessCheck`、其他至少 10 个具名接口、R56 对接、受保护发布、来源连续性和 R1–R8 联合预算仍待证。正式 Native 启动 0 次、剩余 1 次；G2 目标继续 active，尚未完成。
