# R56 受保护运行包发布准备

现有授权覆盖准备及受保护副本发布。已形成唯一目标 `D:\G2-CC02-FormalHostCode-V1\G2_R56_PY312_V1` 的一次性准备材料：计划绑定 **88 个文件、10 个新目录、9,799,773 字节正文**；目标存在、来源摘要不符或实际管理员身份不符时停止。旧运行包和旧 ACL 保持。

发布者先在只读且禁止写共享的原柄上完整散列并保留全部 88 个来源，成功后才创建目标；每个目标使用新建方式、受保护 DACL，写入后在同物句柄上检查普通令牌有效权限、完整摘要与 EOF。每次目录或文件创建前写同步意向，失败保留部分对象和日志，禁止自动重试。该准备程序不会启动复制后的解释器或正式 Native。

实际普通账户只读对照已同时持有 88 个来源柄，完整散列、复位并复查身份，最终跟踪柄归零。普通令牌执行发布程序的隔离副本在管理员身份门拒绝，目标和发布日志均未创建；子进程退出及两路 EOF 已记录。V5 相对该对照稿只调整外层读取预留，发行正向路径尚未执行。

具名正常路径的算术账包含来源预验、复制和回读三次正文：SDK 工作调用 5,606 次，加前置 11 次及外层 256 次预留为 **5,873 / 8,000**；具名请求读取及外层 524,288 字节预留合计 **30,976,110 / 33,030,144 字节**。正文、日志及最终记录的保守具名写入包络加外层 262,144 字节为 **10,731,613 / 16,777,216 字节**。这些是准备阶段候选账，解释器加载、隐式系统 I/O、全部异常及内存峰值尚未构成完整证书；正式 2 MiB 证据与 32 MiB 来源合同没有改变。

现行系统配置读取到 `EnableLUA=1`、`ConsentPromptBehaviorAdmin=0`。拟由当前账户使用 Windows `runas` 正常提升，隐藏窗口，调用一次。外层保有系统返回的原进程柄直至真实终态；该 ShellExecute 路径没有捕获 stdout／stderr，准备结果依赖发布记录及外层终态，不能充当正式运行的双流回证。若创建、退出或清理结果不明，保留现场，不重试。

独立提升探针已实际启动一次系统 Python 3.14：主令牌类型 1、提升值 1、非 AppContainer，进程位于工具 Job 内；原进程柄确认退出 0 并关闭。现有准备接口使用 `verified_admin(..., job_free=False)`，因此该探针环境可用于评估准备入口；它不证明正式发行者的 Job 资格。 [提升探针回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_RUNTIME_PUBLICATION_V1/elevation_probe.actual.json)

| 材料 | 字节 | SHA-256 |
| --- | ---: | --- |
| 发布计划 | 32,331 | `1ae081f0af13dcfc8dded99302aefb8e1cb3e55ec9bcf1f9e2b08a43dcc4c00f` |
| 发布程序 V5 | 11,989 | `fe7e0774f69b5e9fb2c21c3375c9ce6980832ca9d3e3c17eaf9aa21ebf4797e9` |
| Python 3.14 准备解释器 | 106,328 | `467014615a5255aca450ae88100dd2caf887da87657f00e3c2171ec44a685aec` |

本记录形成时目标尚未创建，正式 Native 启动 0 次、剩余 1 次。受保护运行包发布后仍须核实际输出、完整运行时来源、发行者、连续保管及联合资源，才能评定正式入口。

- [发布计划](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_RUNTIME_PUBLICATION_V1/plan.json) · [发布程序](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_RUNTIME_PUBLICATION_V1/publish_v5.py) · [外层启动与保管](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_RUNTIME_PUBLICATION_V1/launch_admin.py)
- [88 源柄只读对照](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_RUNTIME_PUBLICATION_V1/source_preflight.actual.json) · [普通令牌拒绝回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_RUNTIME_PUBLICATION_V1/denial_v4.terminal.json)
