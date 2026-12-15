# P13 原文已缓存、来源视图未完成时的回溯对照

使用受保护的 P13 原文和冻结 CPython 3.12，先实际调用原 `main([])`，取得无 Policy 的预 Writer 拒绝。在同一个进程中保留原异常，直接调用原 `sys.__excepthook__`，比较源码原文未缓存与已按 SHA-256 校验后注入缓存两种状态。两次完整回溯均为 **1,702 字节**，逐字节一致；完整来源视图在两次比较中均保持 `NOT_PREPARED`。

| 对照 | 真实文件打开／关闭 | Python 层正文读取请求 | 请求字节 |
| --- | ---: | ---: | ---: |
| 原文未缓存 | 5／5 | 39 | 319,488 |
| 原文已缓存，视图未完成 | 5／5 | 0 | 0 |

缓存分支继续保有真实文件描述符，供原 C 编码探测使用。单独注入适配器构造异常后，已打开的原文件描述符实际关闭，异常继续向外传播。本次没有对这些编码探测进行原生 `ReadFile` 跟踪，费用继续单列。

P13 的 `pinned` 先完整读取并验证来源摘要，再把 `SELF` 原文字节放入 `_source_raw`。静态复核定位到准入中缓存调用位于第 314 行，完整视图准备位于第 349 行，两者之间有 17 条顶层语句。`_source_view_file_open` 按准确 `SELF` 路径和已缓存的原文字节选择内存正文，完整来源视图是否 READY 不参与该选择。后续完整视图准备仍负责源码行和标准库来源。对照中的缓存是抓取首次拒绝后由夹具放入，用于复现这一输入状态；它尚不证明 P13 正式准入的每条失败路径都到达了缓存赋值。

Policy、Approval 在原拒绝中均为 `UNREAD`，Native 构造与新 Job 均为 0。夹具进程原柄退出 0，两路输出结束并留存；P13 正式 Native、原 R56 和原 28／54 回归仍为 0，Native 剩余 1 次。G2 保持 active。

- [实测结果、原异常和计数](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_P13_PREPARED_RAW_BEFORE_VIEW_BUILD_V1/acceptance.json)
- [原 C 回溯基线](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_P13_PREPARED_RAW_BEFORE_VIEW_BUILD_V1/baseline.trace.raw)
- [已缓存原文的同字节回溯](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_P13_PREPARED_RAW_BEFORE_VIEW_BUILD_V1/cached.trace.raw)
