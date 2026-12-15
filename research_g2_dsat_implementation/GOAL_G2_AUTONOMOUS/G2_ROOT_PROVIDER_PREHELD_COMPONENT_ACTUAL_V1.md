# V187：Root 预登记提供者认领对照

在 V186 的隔离 Root 后继中，适配提供者接管：预登记模式下逐项核对 22 个句柄与 39 槽向量中固定位置一致，认领已有槽；原非预登记组件路径继续保留。候选在任何来源资格、实际资源和正式继续条件获证之前仍停在原诊断门。

普通账户持有 11 个目录列明的来源文件原柄，并为子进程准备 11 对窄权限元数据／只读节句柄；其余 17 槽使用合成事件。来源原柄持续持有至子进程终态。子进程实际执行现有句柄访问权、继承标志和文件路径／身份检查：

| 对照 | 接管结果 | 子进程计费与关闭 |
| --- | --- | --- |
| 匹配的 11 对 | 接受，22 个槽被认领，账本保持 39 槽 | 工作 171 次、收尾 39 次、元数据请求 13,532 字节、来源正文请求 0；39 个关闭返回 |
| 首个元数据槽使用错误权限的事件 | `ROOT_HANDLE_NOT_QUERY_ONLY`，拒绝 | 工作 40 次、收尾 39 次；39 个关闭返回 |
| 两份来源的元数据对象交换 | `PHYSICAL_PATH_SHAPE`，拒绝 | 工作 131 次、收尾 39 次；39 个关闭返回 |
| 登记后交换两个仍然不同的提供者参数 | `FORMAL_PROVIDER_PENDING_BINDING`，在认领前拒绝，保留 UNKNOWN | 账本显示 39 槽均取得关闭返回；汇总关闭返回为 false，因不确定标志保持 |

四个子进程均由外层原进程句柄确认终态、退出 0 和双路 EOF。持有方在各终态时仍持有 11 个来源原柄；此组件未散列来源正文，也未检查加载映像与节的同物关系。路径及身份匹配、既有 V149/V152 对照和此次预登记验证不能单独构成同一次正式尝试的发行者权源证明。系统加载与映射隐式 I/O、持有方操作、关闭异常和全链 R1–R8 均需另计。

实际 Entry→Root 54 项布局、原始流认领、配置收紧与本组件的同次组合、39 槽报告容量及真实保护 ACL 继续待验证。正式 Native 启动 0 次、剩余 1 次；工程目录与保护副本保持原样。

- [提供者接管候选](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ROOT_PROVIDER_PREHELD_COMPONENT_V1/g2_formal_provider_root_v3.h)，SHA-256 `526bd012ecd20ff86dacab4281fc4ebc74637305e09695f135c35e93d3eb2133`。
- [正向、权限及对象对照](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ROOT_PROVIDER_PREHELD_COMPONENT_V1/terminal.json)，SHA-256 `c868c3871c89704e78f81a083b7c9247d7d64021483fdb61413922533da30942`。
- [登记后位置错配对照](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ROOT_PROVIDER_BINDING_NEGATIVE_COMPONENT_V1/terminal.json)，SHA-256 `3af7f3edc8883ba9002bedb0bba4518ebace9d25f7305479754f6475e04bee3b`。
