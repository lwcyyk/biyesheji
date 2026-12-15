# Keeper 报告与声明的合成文件合入

在独立研究目录创建六个空的合成原始流，再生成两份合成报告及两份读回声明。组件实际调用 V205 后继 `g2_keeper_join_claimed_receipts` 的文件打开、File ID／长度、完整读取与 EOF、SHA-256、声明匹配、Root trace 解析、角色身份检查及四路快照合入。结果为 **PASS_SYNTHETIC_CLAIMED_IO**。

本组件的报告和声明均由当前普通账户创建，四次 ACL 判断使用显式 `TEST_STUB_ONLY` 替身；报告中的角色身份、流的已封存状态也为夹具数据。该结果验证文件与解析调用路径，受保护 ACL、可信发行者、真实角色终态和正式来源资格仍需独立证明。V206 的历史保护文件对照可支持历史对象的权限和身份观察，不能替代本组件对新合同的真实保护路径验证。

| 合成对象 | 长度 | SHA-256 |
| --- | ---: | --- |
| Root 报告 | 73,918 | `fc8bd9f33427e4bfa96b00f6d590dce8d62b769947130819bb5e8a880edf5cfe` |
| S 报告 | 73,687 | `b691ae6575ec6aef0dfac128c98f03f879a6421bcfa53a3d5bf51fdfb6200018` |
| Root 及 S 声明 | 各 285 | 按实际文件身份、长度、Attempt 和正文摘要生成并读回 |

组件记录写入请求 148,175 字节、正文与四次 EOF 读取请求 148,179 字节、元数据缓冲请求 15,712 字节、工作调用 120 次。六个空流文件的准备、外层采集和隐式加载不包含在上述组件计数内。原进程 PID 36792 以同一原柄确认出生与退出，退出 0，两路 EOF，已知句柄终态 0。

另外在现有合成文件上进行两个独立只读失败对照：错误 Attempt 在 Root 声明匹配处拒绝；错误 Root 摘要在 Root 报告解析处拒绝。两个进程分别退出 0、双 EOF、已知句柄终态 0。错误 Attempt 分支记录读取请求 74,205 字节、工作 54／收尾 2 次；错误摘要分支记录读取请求 74,205 字节、工作 55／收尾 1 次。这两条依旧采用同一个显式 ACL 替身。

首次编译因夹具在设置 Unicode 宏之前包含 Windows 头而被 `/WX` 拒绝；V2 在夹具入口前设置宏后通过。负例夹具初版因重复定义 `main` 编译失败，V2 调整测试包含方式后通过。失败源码及编译原始输出均保留，未产生正式启动。

后续须使用合格发行者和受保护新合同报告及声明，在同一构建上补齐原柄连续性、完整失败收尾和 R1–R8／2 MiB／32 MiB 联合账。正式 Native 启动 0 次、剩余 1 次，G2 未完成。

- [正向组件原始回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_KEEPER_CLAIMED_IO_COMPONENT_V1/terminal_v2.json)。
- [两项拒绝及收尾回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_KEEPER_CLAIMED_IO_COMPONENT_V1/failure_v2.terminal.json)。
- [正向夹具源码](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_KEEPER_CLAIMED_IO_COMPONENT_V1/probe_v2.c)，SHA-256 `0af849f78ac17e7ec0fd5ff01760d1fbecde82b5585b7f677303e7b33a34c3dc`。
