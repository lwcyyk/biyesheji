# V193：Entry、Root、S 父来源布局的隔离重建

按依赖顺序构建未发布候选：S35 固定 Root31 路径；Root31 固定 Entry v4、S35 路径及 S35 实际摘要；Entry25 固定 Root31 路径、长度及实际摘要，并发送 54 项参数和 39 个继承句柄。Root 的五个新增夹具入口从该候选中移除；已有正式资格门仍关闭。编译器包含记录核对了 Root 和 Entry 的本地候选头文件。

| 候选 | 文件长度 | SHA-256 | PE 映像范围 |
| --- | ---: | --- | ---: |
| S35 | 302,080 | `500424399c6e8470a47aaefa5e47872a1aa58f85a20e2af3868e1b0c3597f3e0` | 1,474,560 |
| Root31 | 265,216 | `45c58fe97f4381b1fba1e29da02a0c7311b6ba8df0c4ab66028ea33a3b845aaa` | 1,441,792 |
| Entry25 发行版 | 244,736 | `758e4acfb5169a1dee7fd289c230a3103bc16afef837cade6b82c7f7198f5d9d` | 1,449,984 |

S 自检、计量自检及 Entry 诊断版准入、分配自检通过；S／Root 缺参以及 Entry 发行版诊断入口／缺参均以 2 拒绝。八个独立进程均记录原柄终态和 stdout/stderr EOF。这些检查未执行受保护的 Entry→Root→S 链。

Root31 比 Root30 长 **9,728 字节**，S 与 Entry 发行文件长度不变。若沿用 V171 的单次完整 Root 映像读及 EOF、其他费用不变且没有额外覆盖，则原分项余量 1,395 字节变为 **8,333 字节的条件缺口**；若直接与旧全局条件余量 4,733 比较，则缺口为 **4,995 字节**。两项比较包含同一笔增长，不应相加。最终清单、证明、其他来源和失败收尾尚未统一，实际正式超额保持 UNKNOWN。

Root 报告仍采用 107,520 字节预留；V191 的新宽度与 2 MiB 联合证据上界仍未闭合。Entry 的发行者与后继绑定门、Root 的待接管与父来源资格门、S 的发行者门继续关闭。新路径仅作为候选，目标目录中尚无这三份文件；本轮未发布保护副本。正式 Native 启动 0 次、剩余 1 次。

- [重建与包含核对](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ENTRY_ROOT_S_PARENT_BINDING_REBUILD_V1/builds.json)，SHA-256 `43832fcff176fa8c02c099737b148ce43bdff77f2ff8e84bbbccc685bad4ec16`。
- [自检与拒绝回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ENTRY_ROOT_S_PARENT_BINDING_REBUILD_V1/verify.terminal.json)，SHA-256 `04ed6bf3acf7deeb63897171186e8452bdcb25d09275b01e68a7fa5a15c80c7e`。
