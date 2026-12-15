# CC02 Probe V16 源内程序集数据和目录描述符生命周期

## 可证伪的分离声明

输入族之一为同一 V15 单文件、同一 Windows PowerShell 5.1 解析器、固定 Native ABI 和竞态程序集。具体支撑实例是两个长度为 2,296 和 3,732 的 Base64 可执行字符串字面量。已实际观察文档 AST、函数位置的 GetFullScript 与独立字面量字符串；两段数据既存在于全源，又在语法树保留 12,056 UTF-16 字节的独立值。强常规使用全源中确定的区间临时解码，可以避免在语法树留同一份可执行字面量。候选把两段已固定的同一 Base64 原文放在明确的源数据注释行，按唯一固定边界精确取用，继续在原宽度与 SHA-256 都通过后才调用 Assembly.Load。预测原数据完全一致，装载函数退出后没有为两段数据创建常驻的可执行字面量。实际解码期间仍须付两段各自的临时 Base64、Deflate 和 PE 数组。允许同一源切片的常规实现可达到同赛果。

另一输入族为通过身份与权限验证的八个固定目录。具体实例为旧稿每份描述符持有 320 字节请求缓冲、所有最后的 AccessCheck 已完成但探针尚未开始自身散列。长期保留原数组的常规做法在此要保存 2,560 字节。强常规在同一已通过门后释放原数组，继续持原目录句柄、完整 File ID、摘要和所有者。候选采用后者，预测可证明清除八个原数组引用且描述符验证以前的失败均不进入释放和下一阶段。

度量为源与 AST 的实际 UTF-16 对象、动态解码原字节、目录状态引用、原句柄及预算。标记重复、实际输出过长或短、错 SHA、权限或目录不一致继续原位拒绝。V15 历史原字节保留。只验证实际本机解析、受限函数和合成临时资料，正式发布、凭据读取与四阶段仍为零。


## 原位局部实测与可知差额

正式派生源码 V16 长 **50,717 字节**，SHA-256 为 3c1b2e7af985a8e860f65b5a1d229d711b37ae504d3f78e568bccb2e54da46c6。Windows PowerShell 5.1 新 AST 中不再有两段大的可执行数据值。两段源数据与旧文本完全一致，实际恢复同一类型和 MVID。重复标记、越界和错误摘要均拒绝。按上文声明的四处编辑复原后，旧 V15 原文逐字节吻合。以新源码原字节填充的自有文件仍实发 **26,624＋24,093 两笔**，同物和身份通过，含元数据及关闭为 7 次。[候选 Probe](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_QUALIFICATION_PROBE_V16.ps1>) · [实测对象与调用数](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_PROBE_DATA_LIFETIME_ACTUAL_V1.json>)

八个实际普通临时目录验证对象中，执行候选原语句后，原字节引用全清，同柄可再次查询准确 File ID，摘要、所有者和保护标志一致。原句柄全部回收。夹具继承 ACL 大于 320 字节时保留原拒绝，用 4,096 字节只读夹具重核生命周期。正式 320 字节读取保持原代码，2,560 字节是八份的源分项。夹具另一次在清理处撞到 PowerShell 变量名大小写不敏感，退出后工具自动审查拒绝直接清理遗留临时目录，返回 blocked by policy。原件留在 C:\Users\a1887\AppData\Local\Temp\cc02-probe-lifetime-9eab2d8b4cc745c7ae225e175f31e044。已独立核实其中九件自有项目及脚本 SHA。修正后的独立夹具顺利回收自身对象。[可复核夹具](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_PROBE_DATA_LIFETIME_FIXTURE_V1.ps1>)

V15 AST 两个独立源数据串加入旧同窗后，已列 272,859 字节。V16 删除两串和八份原图像，完整源增加 1,628 UTF-16 字节，已列 **259,871 字节**，目前余 **2,273 字节**给其他同窗对象。瞬时解码、其他小字符串、物理内存与原柄长期保管继续分账。下一步要证明 Supervisor 的已验证源资料与 Binder 在首个 Probe 开始前实际解除持有，并核清旧 JsonDocument 持有期。当前不具备完整 R3、R5 或正式运行准入。[联合差额](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_PROBE_DATA_LIFETIME_R3_DELTA_V1.json>)
