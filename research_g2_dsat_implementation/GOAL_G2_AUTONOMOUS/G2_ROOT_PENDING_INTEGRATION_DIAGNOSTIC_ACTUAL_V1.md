# V185：Root 继承接管的隔离接线候选

基于 Root30 的隔离副本，接入 V181 的 54 项参数／39 句柄形状检查、V182 的预登记以及 V184 的诊断时钟预留。候选允许原有 `root_arguments` 将两个已登记的父进程／Job 句柄各认领一次，重复认领仍进入原有重复句柄错误。报告适配器加入父来源相关六类操作和标准句柄查询名称；真实父来源接收函数保留明确的发行者、内存和映像范围资格门，当前三项条件均未取得。

候选明确在完成预登记及父／Job 参数接管后停止，保留 `ROOT_PENDING_INTEGRATION_QUALIFICATION_PENDING`；它不会继续进入正式 Root 派发。原因包括：后续 `root_configure` 收紧资源额度之前尚未证明仍覆盖全部已登记对象的关闭，提供者接管也尚需识别预登记槽。Entry24 仍发送旧参数布局，尚未与此候选接通。该源码与构建只在研究目录，未发布保护副本。

MSVC `/W4 /WX` 编译通过。使用 39 个继承合成事件句柄的独立子进程对照，在实际 Root 派生代码中完成向量登记、父／Job 两槽认领和显式关闭：账本由 39 槽保持为 39 槽，关闭后存活数 0，工作和收尾调用各 39 次；外层以原进程句柄确认终态、退出 0 和两路 EOF。参数中的 PID 与创建时间为合成数值；该对照没有声称事件句柄拥有真实进程或 Job 权限。

首次夹具使用非数字 PID／创建时间，子进程完成 39 次关闭后退出 3；外层保留了原始失败回证。第二份夹具补齐合成数字，独立对照通过。此项没有启动正式 Native。

下一步须解决资源收紧前的关闭保留、预登记与提供者及原始流接管的重复登记、真实句柄类型和权限、Entry→Root 实际继承与来源连续保管，并重算 39 槽报告及全链预算。形式化来源资格和各类资源结论仍待证；正式 Native 启动 0 次、剩余 1 次。

- [隔离 Root 候选](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ROOT_PENDING_INTEGRATION_DIAGNOSTIC_V1/root_pending_diagnostic.c)，SHA-256 `e4aa14bd30a29c7c476541ec48209add6acca93ea1488c726f425fcef00239aa`。
- [首次失败回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ROOT_PENDING_INTEGRATION_DIAGNOSTIC_V1/terminal.json)，SHA-256 `c80753a67a7568ad15bd6d226f389c7a836a51e161b775f0866efc37e5465176`。
- [第二次组件对照](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ROOT_PENDING_INTEGRATION_FIXTURE_V2/terminal.json)，SHA-256 `7355a267942e119c9d2a394c07b3f40a857c3318d84f753bda2eaa4303aea797`。
