# G2-R52：十二条要求与最小补充范围

R51申请的12条原始requirement字符串、spec_number和来源路径逐项原样进入R52_REQUIREMENT_TRACEABILITY.json。每条包含输入、预期、证据、已有/缺失覆盖、建议用例、执行范围与授权状态，全部具有映射。

本轮冻结 **14个新测试模板、20个执行变体**。T03和T05各有PRE/POST两变体，T10和T11各有三个BaseException变体，其余10项各一个，故2+2+3+3+10=20。每个变体只有一套固定输入，均为NOT_RUN；这些标识属于本轮新规格。

“最小”限定为冻结的分支与确认边界覆盖：14个模板分别负责表中独立控制位置/状态区分，成功对照用于约束测试器的判定能力。这里没有任意验证框架上的全局数量最优结论，也没有有限测试证明全称命题的结论。

| 新规格ID | 独立责任 | 变体数 | 覆盖原要求编号 |
|---|---|---:|---|
| R52-MF-T01 | real formatter / same D in two files | 1 | 01, 07, 09, 10, 11, 12 |
| R52-MF-T02 | primary formatter Exception | 1 | 02, 03, 08, 09, 10, 11, 12 |
| R52-MF-T03 | ERROR store acknowledgement failure | 2 | 04, 09, 10, 11, 12 |
| R52-MF-T04 | formatter marker registration fails | 1 | 02, 03, 08, 09, 10, 11, 12 |
| R52-MF-T05 | diagnostic attachment acknowledgement failure | 2 | 08, 09, 10, 11, 12 |
| R52-MF-T06 | RESULTS write refusal | 1 | 05, 09, 10, 11, 12 |
| R52-MF-T07 | RESULTS fsync refusal | 1 | 05, 09, 10, 11, 12 |
| R52-MF-T08 | EARLY fsync refusal | 1 | 06, 09, 10, 11, 12 |
| R52-MF-T09 | outer output fault and D1 coexist | 1 | 08, 09, 10, 11, 12 |
| R52-MF-T10 | formatter BaseException | 3 | 02, 03, 09, 10, 11, 12 |
| R52-MF-T11 | callback BaseException control | 3 | 09, 10, 11, 12 |
| R52-MF-T12 | outer formatter failure | 1 | 02, 03, 08, 09, 10, 11, 12 |
| R52-MF-T13 | attachment marker registration fails | 1 | 03, 08, 09, 10, 11, 12 |
| R52-MF-T14 | all synthetic callbacks succeed | 1 | 01, 09, 10, 11, 12 |

完整输入、注入点、预期和独立判定见R52_SUPPLEMENTAL_TEST_PLAN.json。负向19个执行变体各调用两个合成callback，正向对照调用28个，总调用66；固定故障抛出19+18=37次。注入属于测试规格，当前触发次数0。

原PoisonClassification28的28个test_T方法调用execute/execute_variant，检查Runner checkpoint/refusal/字节/poison等路径；类内没有调用Driver.main。原54变体、预期和选择器保持原字节。它们给本轮main故障规格提供的已有动态覆盖为0，历史静态证据独立复用。

T01合并formatter成功、全串结果保持与同D双文件；T02合并formatter失败、ERROR保持、outer描述及无虚假PASS；跨用例检查退出和持久化未知。因此原12条需求具有交叉覆盖，数量不按一要求一用例计算。

新增T05/T13覆盖R51实际新增的诊断挂接及其marker故障分支。T06区分写入前拒绝，T07区分文件已有完整可读内容却缺fsync确认；T08处理EARLY失败时RESULTS尚未输出的真实顺序；T09检验已取得D1与outer D2共存。

T10/T11各冻结SystemExit(0)、SystemExit(17)、KeyboardInterrupt。前者在formatter内发生，既有ERROR保持；后者从callback直接发生，原Exception handler不会把它转成ERROR。原生进程退出、subject异常及测试器PASS分别记录。

全量要求12的原预算及必需证据责任继续生效。20个有限变体可提供局部路径证据，完整R37全文/容量、任意OS故障和全局资源保证保留独立证明责任。
