# S35 报告前状态对象的宽度上界

针对 V209 发现的 `before_own_report < 65,536` 解析门，使用当前 S35 候选的原 `report`／`wide_json`／`hex` 编码器构造宽字段状态。组件未启动 S 的实际入口、P 或 Job，未读取正式原件。原始报告、进程句柄、双 EOF 和退出回证均保留。

夹具将该对象中的 64 位计数、PID 和类型字段设为各自类型最大值；两条映像路径各设为 511 个须编码为六字节 JSON 转义的 UTF-16 单元，三个 Guardian 原始结构按固定字节长度全部编码，布尔值选较长的 `false`，有限浮点角点取 `-DBL_MAX`。原编码器输出的对象为 **8,060 字节**。其中 `native_context_bytes` 是此构建的常量 1,153,004；保守按任意 64 位无符号数的 20 位十进制再增加 13 字节，得到 **8,073 字节**上界，距 65,536 字节解析门差 57,463 字节。

## 上界依据和适用范围

- 固定格式、对象成员和常量字符串逐项取自冻结 S35 `report`。DWORD 十进制最多 10 位，转换为 `unsigned long long` 的字段最多 20 位；较长布尔字面量为 5 字节。
- 每条正常终止的 `PATH_CAP=512` 宽路径最多 511 个单元，`wide_json` 每单元最多输出 6 个 ASCII 字节，含引号最多 3,068 字节。未终止路径的 `UNKNOWN_UNTERMINATED_UTF16` 对象包含 2,048 个 Hex 字符，整个对象 2,128 字节，短于该上界。
- 固定 Guardian 结构的三条 Hex 内容分别为 288、288、96 字节。限定已输出有效 JSON 且使用该构建的 C 区域设置和有限 IEEE-754 双精度时，`%.17g` 的最长表示按 24 字节计；夹具产生的 `-1.7976931348623157e+308` 达到这一宽度。非有限值或无效 JSON 继续由解析器拒绝。
- 该对象具名样本的结构对应 81 个 JSON token。即使两个路径都取未终止的三成员对象，按相同字段结构最多增加 12 个 token，总计 93，低于解析器的 4,096 token 限额；路径错误状态仍不得解释为正常合格运行。

此界针对所列 S35 源码和当前编码器／结构，不替代整个 S 报告、全生产者 2 MiB、时间、真实受保护回证或 R1–R8 的证明。字段结构或编码器变化时须重新计算。

宽字段组件的完整报告为 13,733 字节；原进程 PID 46288、退出 0，原柄出生及终态一致，stdout/stderr 各自 EOF。正式 Native 启动 0 次、剩余 1 次，G2 继续 active。

- [夹具与构建](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_S_BEFORE_REPORT_WIDTH_COMPONENT_V1/probe.c)，SHA-256 `c4631052c60a4d8d922d2e750af7e167466928ee37e6d2dbf808de7028b2eadf`。
- [组件终态和计数](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_S_BEFORE_REPORT_WIDTH_COMPONENT_V1/terminal.json)。
- [S35 源码](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ENTRY_ROOT_S_PARENT_BINDING_REBUILD_V1/supervisor/supervisor_v35_candidate.c)，SHA-256 `19c921a58a92b1f700641203f84f1f773b9aa29273c73122ce9d0ad9fc78b805`。
