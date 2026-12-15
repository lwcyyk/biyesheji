# Root 逐个转交的可达性与 trace 条件

本核对针对 V222 未发布候选的源代码与既有组件，属于静态条件推导。

## 当前入口可达性

`--observe` 在接管继承向量及参数处理后，会在 `ROOT_PENDING_INTEGRATION_QUALIFICATION_PENDING` 无条件转入收尾。`--inspect` 完成来源检查后进入收尾。`--binding-inspect` 与 `--origin-inspect` 可在其他条件满足时进入 `root_start_S`，但二者令 `root_binding_check=true`，因此跳过 `g2_formal_provider_move_to_S`。此外，在第一个资格门未来具备消除条件后，`FORMAL_PROVIDER_S_FORWARDING_PENDING` 仍是后续停止门。故 V222 的实际 22 柄转交由组件直接调用函数获得，正式候选入口完整转交仍待接通和验证。该结论来自控制流，未执行正式入口。

## 具名状态下的必要条件

固定假设：进入转交前登记活体 43、待登记 0，清理附加槽 4，报告快照尚未发生，清理时钟保护已启用；22 对象逐个复制、查询继承属性、关闭旧柄均成功，且转交期间没有其他 trace。设转交前已有 trace 数为 T。每次复制后活体为 44，关闭后回到 43；22 轮共产生 66 条已发出调用记录。源码对非关闭调用预留 `活体+待登记+4+1`，对关闭调用预留 `活体+待登记+4`。

最后一轮的属性查询开始前已有 `T+64` 条 trace，活体 44，需要 49 槽，因而必须满足 `T+64+49≤704`；最后一次关闭之前已有 `T+65` 条，活体 44，需要 48 槽，给出同一必要条件：**T≤591**。T=592 时，在其他门均允许且执行到该处的条件下，最后一次属性查询会因 `592+64+49=705` 超过 704 而在调用前拒绝。T≤591 只覆盖本项 trace 预留，还须至少有 66 个工作调用及对应时钟、native、时间、句柄和后续预算；任何一个门都可以更早拒绝。

旧批量版本转交工作为 44 次复制／查询，原来源句柄保留至报告后的 `release_all`；新版本将 22 次原柄关闭移至报告前。该差额描述具名正常路径的源码时序，不能跨版本推定完整路径的 22 次净增，因为候选资格门、其它调用、尾部与失败分支均未闭合。

完整发行者来源守卫、同次 Root/S 全链资源、报告宽度及 B–H 仍待证；实际运行能否达到该条件与实际溢出状态均为 UNKNOWN。正式 Native 启动 0 次，剩余 1 次。

- [转交函数](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ROOT_PROVIDER_MOVE_GUARD_CANDIDATE_V1/g2_formal_provider_root_v3.h:158)
- [调用前预留](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ROOT_PROVIDER_MOVE_GUARD_CANDIDATE_V1/core_trace_guard_diagnostic.c:200)
- [当前正式入口资格门](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ROOT_PROVIDER_MOVE_GUARD_CANDIDATE_V1/root_cap_candidate.c:490)
- [四项实际组件](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ROOT_PRES_S_MOVE_COMPONENT_V1/terminal.json)
