# V186：Root 预登记后的配置收紧对照

V185 的隔离 Root 后继在 39 个句柄预登记之后，原 `root_configure` 会逐项写入新的调用、时钟、句柄、来源读取和输出额度。若中途拒绝或新额度不足以支持关闭，已写入的较小值可能影响收尾。

本次在隔离后继中加入配置快照／恢复包装：调用原配置函数后，检查存活和待登记对象的句柄、收尾调用、原生调用、时钟和现有计费是否仍有关闭余量；配置失败或关闭预留不足时恢复旧配置并保留拒绝结果。绑定检查与只读检查继续使用原配置路径。正式继续门保持关闭，工程目录和保护副本未改动。

使用独立子进程、每次 39 个继承合成事件句柄，取得以下结果。所有对照的原进程句柄均确认终态、退出 0 和 stdout/stderr EOF；每次组件工作调用和收尾调用均为 39 次，最后存活数 0。

| 条件 | 配置结果 | 关闭结果 |
| --- | --- | --- |
| 有足够余量 | 接受新额度 | 39 个关闭返回 |
| 时钟、收尾调用、原生调用或句柄额度分别不足 | 拒绝并恢复旧配置 | 每例 39 个关闭返回 |
| 输出额度小于原合同下限 | 原配置函数拒绝，包装恢复旧配置 | 39 个关闭返回 |
| 时钟、收尾调用和原生调用恰好达到组件关闭下限，句柄上限为 39 | 接受边界额度 | 39 个关闭返回 |

组件使用构造的 JSON 清单与事件对象，配置中的路径只作字符串解析，未访问或创建那些路径。下限只覆盖该组件的已登记句柄与预留量，实际 Root 的其他收尾、报告写入、时限、未返回调用、真实句柄访问权及进程树仍须计费和验证。快照占用的栈空间和构建体积变化也需纳入实际 R3/R5；39 槽报告容量及 2 MiB 联合证据预算仍待重新证明。

正式 Native 启动 0 次、剩余 1 次。提供者和原始流的预登记认领、Entry→Root 实际句柄与来源资格继续待完成。

- [隔离后继源码](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ROOT_CONFIG_TRANSACTION_COMPONENT_V1/root_config_diagnostic.c)，SHA-256 `4c8b64f48907eccf804e440460eded8928f3a82ba968323fd0e583112584187a`。
- [六组配置对照](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ROOT_CONFIG_TRANSACTION_COMPONENT_V1/terminal.json)，SHA-256 `b9dbd5fb22f8f0195d4a1027c64427bbf07cd1440074e937fb9f8b788bfbcaf5`。
- [恰好下限对照](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ROOT_CONFIG_BOUNDARY_COMPONENT_V1/terminal.json)，SHA-256 `855520f84fa487fc7655ba001e9b3dcbcb104de14f4fa947d54eeec6bd870e90`。
