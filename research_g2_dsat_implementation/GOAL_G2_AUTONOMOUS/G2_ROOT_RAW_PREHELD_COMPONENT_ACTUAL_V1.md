# V188：Root 预登记原始流认领对照

在 V187 的隔离 Root 后继中，增加四路原始流参数与预登记向量固定槽位的核对，再复用现有追加句柄／元数据句柄权限、路径和文件身份检查。候选仍保留正式继续门，工程目录与保护副本未改动。

四个独立子进程对照各有 39 个继承句柄，其中 8 个预定槽为四对合成原始流文件句柄。持有方在各自新建的研究子目录中以 `CREATE_NEW` 建立 4 个空文件；共 16 个文件保留在夹具目录，前后卷号、File ID、单链接和零长度一致。子进程结果如下：

| 对照 | 结果 | 工作／收尾调用 |
| --- | --- | --- |
| 四对匹配 | 4 路均认领；39 个槽均取得关闭返回 | 103／39 |
| 首路追加句柄权限错误 | `ROOT_HANDLE_NOT_QUERY_ONLY`，拒绝；39 个槽均取得关闭返回 | 40／39 |
| 首路文件身份错误 | `EXTERNAL_RAW_GRANT_PHYSICAL_OBJECT`，拒绝；39 个槽均取得关闭返回 | 55／39 |
| 登记后交换两个不同的追加句柄位置 | `ROOT_RAW_PENDING_BINDING`，拒绝并保留 UNKNOWN；39 个槽均取得关闭返回，汇总关闭返回为 false | 39／39 |

四个子进程的原柄终态、退出 0 和双路 EOF 均已记录；子进程来源正文读取和写入请求均为 0。夹具没有写入原始流正文，也没有建立受保护 DACL、启动 Writer 或验证锁定与 EOF；持有方准备、文件创建、外围捕获及系统隐式 I/O 的费用不包含在表内。

实际链路仍需把配置收紧、11 对提供者、四路原始流及父来源放进同一次连续保管，核验真实受保护 ACL、原始流锁定、发行者资格、报告容量和全 R1–R8。正式 Native 启动 0 次，剩余 1 次。

- [隔离候选源码](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ROOT_RAW_PREHELD_COMPONENT_V1/root_raw_preheld_diagnostic.c)，SHA-256 `cd41d2f4fb537cf26573909c722449643c034d902432782c811539836131b1ff`。
- [四组对照及合成文件身份](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ROOT_RAW_PREHELD_COMPONENT_V1/terminal.json)，SHA-256 `63d63f485b4aac5c05db49a0d4115f323fea563fd7ab60b6fe7b112120d602b9`。
