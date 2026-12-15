# Root 句柄型 API 调用前预留

在 V217 未发布 Root 后继的现有调用计量入口加入槽位检查。已识别的文件、令牌、复制、Job、进程／线程查询及节对象入口预留一个槽；管道和进程创建入口预留两个槽。检查同时计入已登记活体句柄与待登记继承槽，额度不足时在系统调用前拒绝，并在报告快照前使用既有拒绝记录保存操作号及原因。

此外，Root 查询句柄复制和来源提供者转交分别记录调用是否真正发出：预留门拒绝导致调用未发出时，保留已知拒绝；实际发出后的失败或返回槽不明仍沿用 UNKNOWN 保管。旧文件打开守卫和双句柄守卫保留。

## 组件回证

15 个独立边界对照均取得原柄终态、退出 0、双路 EOF 和已登记句柄关闭返回。实际执行的令牌打开、`DuplicateHandle`、节创建和管道创建，在剩余槽位充足时通过，在额度不足时于调用前拒绝；64 个句柄已满时，不创建新柄的等待调用仍可执行。另有待登记槽计费对照。链接令牌、Root 进程创建编号和父映像节编号在拒绝角点使用了不执行系统调用的夹具表达式；V216 已独立验证实际挂起进程创建的双柄边界。

一条单独的来源转交对照从 42 个实际已登记句柄和 1 个合成待登记槽开始：21 次真实复制成功，第 22 次在发出前拒绝；已取得的 63 个句柄均确认关闭，拒绝路径没有凭空设置 UNKNOWN。实际受保护发行者和完整来源转交未由该夹具证明。

前几次严格编译在一处跨枚举静态断言触发 MSVC `/WX` 警告，失败源码和输出保留；后继用组件显式核对关键操作号与预留槽数，严格编译及上述对照通过。

## 当前候选和限制

Root 发行候选 241,152 字节，SHA-256 `da1a9a8d861748f058fe0db70912d1a7e6683d019d4532f9d430ac6247a52a22`。Entry 已重绑其长度和摘要，发行候选 247,808 字节，SHA-256 `dfb8b7c59a10b698759e17ee4110010f0fdc8da0afe09f65ac71d04aebe3ade1`；Entry 准入／分配自检及两个发行入口拒绝对照通过。候选均未发布。

相对 V217，Root 文件增加 512 字节、Entry 长度不变；若旧条件来源账各包含一次完整读取且其余条件不变，V205 的 31,869 字节条件余量变为 **31,357 字节**。实际清单、额外读取、失败收尾和隐式系统费用尚未闭合。

分类检查覆盖本轮列出的计量调用，不代表所有继承、失败返回槽、未登记对象、视图／内存、快照后的拒绝证据或全部代码路径已经证明。真实发行者、完整受保护报告合入及 R1–R8／2 MiB／32 MiB 联合账继续待证。正式 Native 启动 0 次、剩余 1 次；G2 未完成。

- [15 个调用边界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ROOT_HANDLE_API_GUARD_CANDIDATE_V1/guard_v5.terminal.json)。
- [来源转交拒绝与收尾](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ROOT_HANDLE_API_GUARD_CANDIDATE_V1/forward.terminal.json)。
- [Root 核心源码](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ROOT_HANDLE_API_GUARD_CANDIDATE_V1/core_trace_guard_diagnostic.c)，SHA-256 `d1e593207dc5e4390a70663d23737c57675ec9093eab8f60bd1558a81d191b2d`。
- [Entry 重绑定自检](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ENTRY_API_GUARDED_ROOT_REBIND_CANDIDATE_V1/verify.terminal.json)。
