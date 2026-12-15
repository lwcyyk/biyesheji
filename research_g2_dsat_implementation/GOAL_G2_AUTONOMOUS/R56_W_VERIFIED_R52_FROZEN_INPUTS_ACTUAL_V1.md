# R56 W 冻结 R52 输入的局部对照

从隔离候选抽取 `read_r52`，使用带 SHA-256 和长度核对的只读替身读取当前冻结 R52 锁及其四份指定输入、原 28 项清单。六项实际文件内容均匹配来源锁；函数得到 26 条与已验证锁一致的路径，核对到 14 组、20 个变体。未执行变体、完整候选、Native 或正式准入。该对照没有建立 Windows 文件句柄同物、受保护保管或并发变更证明。

[原回证](R56_W_VERIFIED_R52_GUARD_PATHS_V1/frozen_inputs_actual.json) 的 `bytes_read_actual=243425` 仅覆盖抽取函数中的六次读取。独立比较路径集合时还重读了 13250 字节的 R52 锁，七次读取的已返回文件字节共 256675；请求长度和隐式 I/O 未测量。[计数更正](R56_W_VERIFIED_R52_GUARD_PATHS_V1/frozen_inputs_accounting_audit.json)保留了原回证摘要。

候选保持未发布；正式发行者、动态来源、R1–R8 联合账及其生命周期仍待证。正式 Native 启动 0 次，剩余 1 次；历史 UNKNOWN 保留。
