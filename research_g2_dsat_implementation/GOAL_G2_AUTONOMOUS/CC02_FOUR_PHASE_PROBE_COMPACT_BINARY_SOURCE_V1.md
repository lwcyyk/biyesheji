# CC02 单文件 Probe 的无损程序集封装

## 可证伪的分离声明

输入族为现有 V14 全四阶段 PowerShell 5.1 源及其固定的 4,608 字节 Native ABI 和 6,144 字节竞争程序集。具体实例是原 SHA 固定的这两件 PE。通用未压缩 Base64 在单一文本载体中分别需 6,144 和 8,192 个 ASCII 单元。本机最强常规做法可用确定的 Deflate、Base64 和精确宽度解码，已有压缩观察为 1,721 和 2,797 字节，对应 2,296 和 3,732 个 ASCII 单元。候选采用同一常规办法，预测两个固定文本载荷在加入解码逻辑前共少 8,308 个源单元。采用同等无损压缩的通用封装可以达到同样效果。

另一具体输入是 V14 中第 2–110 行的历史许可、早期预算和作用域说明。这些内容保留在冻结原件。派生稿保留 #requires 及清楚的来源归属，通过 Windows PowerShell 5.1 的可执行令牌与 AST 对照核定移除该段未改变运行语义。Probe 自读取仍验证实际原柄、原文件 ID、精确长度、完整 SHA 及末态。候选用 26 KiB 作为新稿单一来源读取块，预测实际新稿不超过 53,248 字节，仍只需两笔完整正文请求，比此前 32 KiB 块少 6,144 字节。

度量为完整脚本源字节和 UTF-16 源驻留容量、原程序集逐字节恢复、解析范围、两笔同柄读请求、解码显式数组、失败停止和是否增加保护文件。只有严格解到原宽度、读到编码末端并使完整原程序集 SHA 匹配时才能装载。短、长和等长错摘要都应在 Assembly.Load 前拒绝。R3 单独计入解码期间仍在场的同窗项。生产入口、真实受保护发布、四阶段和凭据均不进入局部夹具。


## 实测及来源冻结

Probe V15 长 **49,903 字节**，SHA-256 为 0b91938f33e8de826244971b7e9a484968d82c287a1c897eaa37b0f8c56987b2。原 V14 继续保存卷首许可和合同。Windows PowerShell 5.1 的差异对照只见卷首、保护叶名、来源分块、解码器及两个直接调用。将确知替换还原后，运行正文逐字节吻合。两份程序集恢复原 4,608／6,144 字节和原 SHA，实际装入原类型。短、长、等长损坏均从生产加载函数拒绝。首次夹具因 5.1 不支持显式泛型调用语法停在解析，更正夹具后实测完成。[候选源](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_QUALIFICATION_PROBE_V15.ps1>) · [实际取证](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_PROBE_COMPACT_BINARY_SOURCE_ACTUAL_V1.json>)

同一 49,903 字节自有 NTFS 文件经 V13 原分块实发四次正文读，经 V15 实发 **26,624＋23,279 两次**。两者都核同物 ID 和全 SHA，含元数据的总请求各为 50,727 字节，工作 9→7 次、原柄回收通过。正式四阶段条件节省八次，尚需实际发布、回读并重新绑定生产链。[实际原柄对照](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_PROBE_COMPACT_BINARY_SOURCE_ACTUAL_V1.json>)

源 UTF-16 较 V14 减 27,966 字节，来源散列块再减 6,144。最大独立解码的显式压缩和输出数组合计 8,941 字节，DeflateStream 的运行时内部开销继续入账。两次解码分别位于来源散列前与 Writer 的来源散列返回后。[联合差额账](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_COMPACT_PROBE_RECEIVER_RESOURCE_DELTA_V1.json>)
