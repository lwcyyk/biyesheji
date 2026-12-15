# R56 V13 的 T13/BASE 独立本地替身对照

在独立输出目录中，V13 的非正式 W 夹具执行 **`R52-MF-T13/BASE`**，本地判据返回 PASS，记录 **2 次合成回调和 3 次故障注入**。原生保管方在同窗持有 94 个来源、19 个只读节；四个角色共完成 76 项映像同物检查及四项错配对照，均退出 0。[同次回证](R56_NATIVE_SOURCE_GUARD_V8/actual.json) · [独立审计](R56_NATIVE_SOURCE_GUARD_V8/audit_actual.json)

退出后对 5 份产物逐一按同一打开柄核对长度、摘要及前后元数据，正文合计 **4468 字节**。`RESULTS.json` 中前两行分别为 PASS、ERROR，其余 26 行为 NOT_RUN；`EARLY_FAILURE.json` 的类型为 `MarkerFault`，状态 ERROR、retry 为 false。这些是该合成失败路径的预期输出。[产物清单与摘要](R56_NATIVE_SOURCE_GUARD_V8/audit_actual.json) · [输出目录](R56_W_T13_LOCAL_EXPERIMENT_V1/outputs/R52-MF-T13__BASE)

本地判据包含错误登记与格式化顺序检查，但此次回证只序列化事件数量 **75**，没有保存逐事件序列；独立重建该顺序的状态为 **UNKNOWN**。五份文件的实际内容与摘要已核对，该检查不能补作缺失的事件序列。

同次已列请求局部合计 **26280642 字节**，其中 W 具名来源请求 **534267 字节**；原生保管方登记 2335 次已列操作，W 本地账为 245 次 I/O 和 4468 字节 payload。V12 的 T14 属于另一变体，不能直接用两次总量差当作 V13 的实际节省；单次固定 Driver 读取的请求差额另有[同文件对照](R56_W_DRIVER_BOUNDED_READ_V13/read_audit_actual.json)。初始化、隐式 I/O、外层保存及失败收尾仍待合账。

本次使用普通研究目录中的原生夹具；正式发行者和完整 R1–R8 仍为 UNKNOWN。原始 28／54 回归及正式 14／20 验收保持 NOT_RUN，历史 T01、V319 和 88 项 UNKNOWN 未重跑。正式 Native 启动 0 次、剩余 1 次，G2 继续 active。