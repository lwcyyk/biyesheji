# R56 T14/BASE 的独立本地替身对照

已将固定的本地夹具规格和 R42 28 项清单原字节发布到受保护目录，并独立回读两文件的身份、摘要、EOF 和普通令牌权限。[输入发布](R56_W_T14_FIXTURE_INPUT_PUBLICATION_V1/launch.actual.json) · [输入回读](R56_W_T14_FIXTURE_INPUT_READBACK_V1/actual.json)

一次新的非正式运行选择此前 T01 失败尝试未执行的 **`R52-MF-T14/BASE`**。原生保管夹具持有 94 个来源及 19 个只读节，直接创建四个导入角色；W 在合成边界下调用冻结 Driver 的 `main`，本地独立判据返回 PASS，记录 **28 次合成回调、0 次故障注入**。四角色此前完成 76 项映像同物及四项错配检查；工作负载后的模块来源快照未发现未持有路径。[同次回证](R56_NATIVE_SOURCE_GUARD_V7/actual.json) · [审计](R56_NATIVE_SOURCE_GUARD_V7/audit_actual.json)

W 产生 7 份文件，正文合计 **3265 字节**。退出后逐文件按同一打开柄核对长度、摘要及前后元数据；`RESULTS.json` 的 28 行状态均为 PASS。[文件清单与摘要](R56_NATIVE_SOURCE_GUARD_V7/audit_actual.json) · [本地输出目录](R56_W_T14_LOCAL_EXPERIMENT_V1/outputs/R52-MF-T14__BASE)

这 28 行来自替身边界的合成回调；原始 28／54 回归和正式 14／20 验收继续记录 **NOT_RUN**。76 项映像检查发生在 T14 工作之前；工作后的模块路径快照不能证明工作期间新增映像的同物关系。

同次已列请求局部合计 **28315884 字节**；原生保管方登记 **2338 次**已列操作，W 的本地预算记录 **331 次 I/O、3265 字节 payload**。原生编码输出请求 **181203 字节**另计；解释器初始化、隐式 I/O、外层保存、失败收尾和完整 R1–R8 尚未闭合。夹具输出目录及监督器位于普通研究环境，未取得正式发行者资格。

旧 T01 工作负载、V319 和 88 项 UNKNOWN 保持原字节，未重跑。正式 Native 启动 0 次、剩余 1 次；G2 继续 active。