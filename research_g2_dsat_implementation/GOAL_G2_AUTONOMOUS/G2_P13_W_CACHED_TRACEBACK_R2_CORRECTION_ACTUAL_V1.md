# 更正 P13 W_s 已准备来源视图的 R2 条件账

V123 和 V124 引用了 P12 首次拒绝时的物理源码正文读取几何，未纳入已有的 P12 来源视图更正。在所分析的 W_s READY 路径中，若 `SourceFileView` 已对准确的受保护 `SELF` 原文成功准备，C 回溯正文由已付费的内存字节提供。编码探测仍访问真实文件并计费。

P12 与 P13 的 `runtime`、来源视图打开及准备函数、`read_input`、`admit`、`child_role` 和 `main` 经 AST 比较一致。此前八帧的位置映射仍成立。按该具名路线，P13 的八次 4,096 字节编码请求合计 **32,768 字节**，原条件投影中的 **581,632 字节**正文请求来自内存，不能再次计为物理文件读取。

| P13 W_s READY 来源视图条件账 | 字节 |
| --- | ---: |
| 固定前缀，含 P13 每角色增量 | 1,959,598 |
| 八次真实文件编码探测请求 | 32,768 |
| 具名管道请求上界 | 935 |
| 修正后 W_s 条件上界 | 1,993,301 |
| V8 W_s 候选份额 | 2,055,560 |
| 条件余量 | 62,259 |

在 V123 的 Entry8 1,000 行示例中，用该 W_s 已准备视图条件上界替换 W_s 正常路径上界，保留其它角色的具名正常上界及既有来源假设，联合条件上界为 **33,451,393 字节**，相对 32 MiB 余 **103,039 字节**。V124 所述 478,593 字节条件缺口及 V123 沿用的 P12 W_s 正文重复读取比较，均由本更正承接。旧文件保留用于追溯。

该结论要求准确的 P13 `SELF` 路径和原文、来源视图成功准备、正常编码探测以及相同八帧回溯路线。来源视图尚未准备、适配器构造失败、额外回溯帧及其它角色故障仍需独立计费。本轮为源码和既有实测的条件转移，没有执行 P13 正式失败路径，也没有证明各角色上界同次发生。完整 R1–R8 和实际正式用量继续为 UNKNOWN。

正式 Native、原 R56 和原 28／54 回归均启动 0 次，Native 剩余 1 次。G2 保持 active。

- [修正后的逐项算式与前提](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_P13_W_CACHED_TRACEBACK_R2_CORRECTION_ACTUAL_V1.json)
- [可复核的 P13 源码对照](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_P13_W_CACHED_TRACEBACK_R2_CORRECTION_V1.py.txt)
- [先前 P12 来源视图更正](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_P12_SOURCE_VIEW_ACCOUNTING_CORRECTION_ACTUAL_V1.json)
