# R56 ROOT 出生后 manifest 摘要接线与共享边界

在 V233 隔离 ROOT 候选基础上，新增 `--manifest-digest-stdin` 模式，保留原 `--manifest-sha256` 模式。新模式在 ROOT 自己的前置计数器中预记请求，从继承的只读普通文件无缓冲读 64 个小写十六进制字节和一次 EOF，查询实际句柄权限，并在解析 manifest 后把文件卷号／File ID 与独立入口回证预先绑定的对象比较。随后对同一路径打开只读、禁止写共享的守卫，核实际物理身份和摘要回读，并持有该守卫至 ROOT 收尾。入口回证的新字段记录出生前后的预绑定对象与继承观察，不能提前包含依赖最终 manifest 摘要的关闭结果。

候选源码 **48,870 字节**，SHA-256 `6df1dfc9d92386ef0591b976f39b83151afbc73feafd442f5aa0823281a68887`；相对 V233 增长 4,891 字节。除 `main`、新增摘要读取及一个 Protection 方法外，既有顶层 AST 相同，V233 的恢复 UNKNOWN 守卫保留。候选未发布，完整 ROOT／H 也未运行。

## 已证和未证

- 固定 Py312、真实继承文件的独立读取组件：只读小写 64 字节通过；大写输入在读取后拒绝；有写权限的继承柄在正文读取前拒绝。正常分支记录 7 项前置操作、121 字节请求，其中正文请求 65 字节、`NtQueryObject` 返回缓冲请求 56 字节。三进程原柄终态及双 EOF 已记录。
- 同一文件守卫组件使用真实 `CreateFileW`、File ID、`ReadFile` 和 EOF，ACL 为替身。身份错误、摘要错误及写者仍持有写打开句柄分别拒绝；守卫持有时新写打开被 Win32 32 拒绝。该结果未证明正式目录 ACL 或预先存在的可写映射。
- 另一独立共享语义组件显示，从写文件对象复制的窄权限只读句柄仍存活时，新建无写共享守卫得到 Win32 32；关闭该副本后守卫可打开。采用**单独打开的只读文件对象**时，写句柄关闭后可在只读对象仍存活的期间建立守卫，随后新的写打开被 Win32 32 拒绝。两种组件柄均确认关闭；文件均是普通账户夹具。

因此未来发行者需以单独打开的只读对象交给 ROOT，并在关闭最后写者后、释放 ROOT 前持有可验证的无写共享守卫。独立实际发行者、出生前来源连续性、共享权限和已存在可写映射的排除仍待证；文本中的角色声明及普通夹具不能替代资格。

## 合成交接的 UNKNOWN

本轮另启动一组身份后产生 manifest 的合成演示。子进程 PID 8756、创建 FILETIME `134404910022469733` 已由独立查询确认退出 1；保管父进程 PID 9504、创建 FILETIME `134404910021064765` 仍活体，原子进程柄由其保留。父日志只定位到子进程创建后、发布确认前出现 Win32 32；具体 API 缺少逐步骤回证。只读重开确认 64 字节摘要与该合成 manifest 相符。对父进程管道的 `PeekNamedPipe` 非消耗式复制 374 字节；复制前后可读量均为 374，内容显示子进程等待释放事件的断言失败。子进程两路原输出尚未完整封存，父进程继续驻留保管；状态保持 **UNKNOWN**，未自动重跑或停止。外层工具会话 ID `1560` 仍存活。

## 局部资源

新增 ROOT 前置摘要读取的具名成功样本为 7 项前置操作、121 请求字节。按已列 SDK 的静态 charge，ROOT 守卫正常路径还需 **17 项工作 charge、7,345 请求字节**，另有守卫关闭至少一项尾部 charge；这里包含两次文件身份查询、描述符、AccessCheck、64+1 的正文请求，不包含父端、解释器初始化、系统隐式 I/O、失败和最终回报。新增源码、缓冲、保持柄、目录保护及时间成本也须纳入同一 R1–R8 和 2 MiB／32 MiB 联合账，当前未证明适配。V232 的直接 argv 因果环只对新模式在语法层有接线；受信发行者和完整独立回证仍未完成。

R56 14／20、原 28／54 和正式 Native 本轮未启动。正式 Native 启动记录 0 次、剩余 1 次。V228 的 UNKNOWN 保持独立，不自动重跑。

- [ROOT 候选](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_ROOT_MANIFEST_BOOTSTRAP_CANDIDATE_V1/root_provider.py)
- [读取与拒绝](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_ROOT_MANIFEST_BOOTSTRAP_COMPONENT_V1/reader.terminal.json)
- [守卫对照](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_ROOT_MANIFEST_BOOTSTRAP_COMPONENT_V1/guard.terminal.json)
- [共享对象对照](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_ROOT_BOOTSTRAP_FILE_SHARE_COMPONENT_V1/outer.terminal.json)
- [UNKNOWN 只读进程核验](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_ROOT_MANIFEST_BOOTSTRAP_COMPONENT_V1/postbirth.readonly_inspection.json) · [非消耗式错误前缀](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_ROOT_MANIFEST_BOOTSTRAP_COMPONENT_V1/postbirth.peek_inspection.json)
