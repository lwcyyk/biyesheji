当前源码ROOT收据正文的静态保守上界为128513字节，在131072字节cap内余2559。此结论不授予整个R7或正式运行资格，原160槽样本142113／差11041及实际UNKNOWN保留。

独立审阅以V550 report_control.c的人工704轨迹／160槽最宽形状为底。当前ROOT在配置前即设置64句柄上限，配置仅接受不超过64，失败恢复旧限；41继承柄预检空间，新开/复制/双柄创建均预留空间，新增issuer打开源前另有双槽检查。关闭槽复用，失败未关闭槽继续占用，因此进入当前root_report的生产路径最多64槽。源码：V572 ROOT/root_candidate.c:100,139–155,832；root_pending_custody_v2.h:22；core_trace_guard_diagnostic.c:201,235；共享g2_bound_issuer_v1.h:129。

快照前最多704轨迹、18项backing记录；固定点格式化后才设置snapshot_done，后续发布／关闭轨迹不再加入已格式化正文。每旧ledger项142字节加逗号143，64字符标签覆盖当前字面量标签，移除96个不可达槽减少13728字节。V572新增witness601、basis82、六组API1625字节。补入旧样本未逐个最大化的小字段总128（45+45+4+3+12+19）。

公式：139805−96×143+601+82+1625+128＝128513。

路径按阶段分离。当前Entry限定固定研究根＋G2_NATIVE_FORMAL_ATTEMPT_＋1至6位十进制，ROOT目录追加_ROOT，manifest须完全一致。keeper固定ROOT_S_STDOUT/STDERR.raw，最宽JSON表示含引号140字节（内容138），旧200字节样本足以覆盖。父图像早拒绝时self/S/raw空；后续self/capture失败时父路径已匹配，S/raw仍空；provider metadata成功后self由完整映像表匹配，宽度≤200，S的511 UTF16单元由3068字节样本覆盖。源码：V572 ENTRY/entry_candidate.c:156–177,254–258；auth-lifecycle/native/g2_native_external_raw_keeper_v1.h:69–90；ROOT/root_candidate.c:200,236,371,848。

后期ACK/notice完整可选内容422加旧API聚合357为779。该阶段capture已成功，旧失败对象5331和超宽完整图像项2868合计8199余量可覆盖779；即使两条后期任意目录raw从200扩至3068，额外5736加779仍≤8199。相互排斥阶段分别由同一最宽底形覆盖，不重复扣减或丢弃失败样本。

当前正文cap头g2_root_receipt_budget_v1.h:3为131072；实际格式化缓冲262144。root_candidate.c:885固定点后设置snapshot标志，887–890按正文长控制发布。891–899的发布失败与无限UNKNOWN保管属于后续尚未闭合责任。组件模式（826–829早分派）与独立S程序另计。所有旧源码和保护副本保持原字节，formal8资源仍null，Native0/余1。

check_bound.py仅复核已审源码摘要、路径转义长度、既有样本与算术，未执行ROOT。审阅保证same-family/provisional；运行时模型和effort未独立证明。
