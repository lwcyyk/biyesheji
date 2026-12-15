# Keeper 现有正向夹具的角色身份反例

复用 V200 的原源码和原始回证，发现其通过的组合样本在进程身份上不可作为真实 Root→S→P 链的正向证据。正式执行仍为 0，剩余 1 次；本轮没有运行实验或改动候选源码。

## 反例和观察

`G2_KEEPER_TRACE_JOIN_COMPONENT_V1/keeper_trace_join_fixture.c` 的 `begin_wire` 对 Root 与 S 两种报告使用同一段格式化参数：Root 报告的 `S.pid` 为 102、`S.created` 为 103；S 报告的 `child.pid` 也为 102、`child.created` 也为 103。两份报告中的 Root 身份均为 PID 100、创建时间 101。假定这两份报告属于同一 Attempt，该样本把 S 与其子进程 P 写成同一个活体进程实例。S 样本还省略了实际 S35 报告产生的 `before_own_report.self`。

原进程回证 `terminal.json` 保存 `passed=true`、`positive=2`、`rejected=25`，进程退出 0，双路 EOF 均为 true。该结果说明当时两个单报告解析与四路原始流内层合入均接受了这组人工数据；它并不证明完整的受保护报告、声明读回及正式发行链接受了该组合。

当前 `g2_keeper_parse_role_receipt` 分别核对每份报告中 Root 与子对象的身份形状和时间，并要求子 PID 不等于 Root PID；`g2_keeper_join_inner` 比较四路流快照。该调用路径没有比较 Root 报告中 S 的 PID/出生时间与 S 报告 `before_own_report.self`，也没有验证 S 报告中 P 的 PID 不等于 S 的 PID。S35 的实际报告源码确实输出 `before_own_report.self.pid` 和 `created`。因此 V200 通过结果的覆盖范围需收窄，保留其对字段解析、25 项拒绝和内层流匹配的原实测结论。

## 后继修复边界

沿用现有报告格式和解析器，在隔离候选中核对 Root 所观察的 S 身份与 S 自身报告的 PID、创建时间一致；核对 P 与同时存活的 S 及 Root 为不同进程，并检查各创建与退出时间的必要顺序。缺失、错配或无法解析时拒绝晋升。先用现有样本确认拒绝，再用具名的不同 PID、正确时间和真实报告字段形状建立正向及边界对照。该检查属于既有进程身份的常规一致性校验，不作研究机制或性能分离主张。

通过组件后还需将其接入实际 `g2_keeper_join_claimed_receipts`，重新计量解析资源和报告大小，取得真实受保护 Root/S 原文及声明的正向同次回证。实际来源、同一原柄、完整 B–H、R1–R8 和联合预算继续待证。

## 来源

- `G2_KEEPER_TRACE_JOIN_COMPONENT_V1/keeper_trace_join_fixture.c`：样本及原组合调用。
- `G2_KEEPER_TRACE_JOIN_COMPONENT_V1/terminal.json`：原进程退出、双 EOF 和 2/25 结果。
- `auth-lifecycle/native/g2_native_keeper_receipts_v1.h`：`g2_receipt_child_terminal` 和 `g2_keeper_parse_role_receipt`。
- `auth-lifecycle/native/g2_native_external_raw_keeper_v1.h`：`g2_keeper_join_inner`。
- `G2_ENTRY_ROOT_S_PARENT_BINDING_REBUILD_V1/supervisor/supervisor_v35_candidate.c`：S 报告 `before_own_report.self`。
