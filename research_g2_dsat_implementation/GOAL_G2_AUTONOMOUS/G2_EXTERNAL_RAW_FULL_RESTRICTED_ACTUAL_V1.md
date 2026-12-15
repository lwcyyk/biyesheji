# 全限制 SID 写者的六路原始流实测

先对当前调用者自己的派生令牌查询原始句柄权限。原夹具使用的 QUERY 与 DUPLICATE 返回 0xA，缺少 CreateProcessAsUserW 要求的 TOKEN_ASSIGN_PRIMARY。对同一主令牌请求这三个规定的访问位后，派生的写受限及全限制 SID 令牌都返回 0xB。这核实了先前 Win32 5 的一个确定缺项，先前返回的完整内部原因仍未区分。 [CreateRestrictedToken 返回的访问权](https://learn.microsoft.com/en-us/windows/win32/api/securitybaseapi/nf-securitybaseapi-createrestrictedtoken) · [CreateProcessAsUserW 参数要求](https://learn.microsoft.com/en-us/windows/win32/api/processthreadsapi/nf-processthreadsapi-createprocessasuserw)

新运行使用全限制 SID S-1-5-12、DISABLE_MAX_PRIVILEGE 和最小启动环境。只给这个新合成 EXE 的限制 SID 读执行权限，并回读确认 EXE 原字节 SHA-256 一致。新合成父目录及六叶的 DACL 均为保护状态。三个写者在分离控制台、挂起创建时通过同一临时 Job 成员核验。对三份真实返回主令牌均核到同一用户、未提升、完整性 8192、限制 SID 和 1 字节限制标志。

| 项目 | 结果 |
|---|---:|
| Job 中的写者／额外进程 | 3／0 |
| 按路径重新取写入、删除和权限管理能力 | 60 次探针均为 Win32 5 |
| 同物只读打开与继承追加柄身份一致 | 6／6 |
| 追加请求／实际已接受正文 | 390／384 字节 |
| 超过 64 字节上限的追加 | 6 次均为 Win32 33，各转移 0 字节 |
| 一次 Job 停止后原写者终态／活跃数 | 3／0 |
| 停止后六路锁仍在，以及同物同步、SHA-256、EOF | 6／6 |
| 保管方选定工作／收尾调用 | 186／210 |
| 保管方峰值／末态持柄 | 19／0 |

每位写者在权限探针、两次同物读取和两路追加均通过后才发出就绪信号。三位写者共请求 60 个按路径打开的权限，每位包含 6 个目录权限与两件各 7 个文件权限。实际覆盖即时父目录的 FILE_DELETE_CHILD、各叶的 DELETE、写入、附加数据、属性、ACL 和所有者权限。原保管柄留在停止域外，写者终态和 PID 清单为空后才进入六路回读。外层结果退出 0，stderr 0 字节。

这次完成了同一个组件内的真实主令牌、路径隔离、继承写入及停止后保护。正式路径仍需绑定独立入口来源、实际 Root/S/P 拓扑、按角色所需的其他文件权限与完整容量证书。未观察的在途失败及源运行时闭包仍属待验收。正式 Native 启动 0 次，剩余 1 次。

- [最小令牌句柄实测](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_RESTRICTED_LAUNCH_MASK_OBSERVATION_V1.json)
- [三路实际写者与六路原始结果](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_EXTERNAL_RAW_KEEPER_BUILD_V5/stdout.raw)
- [合成对象权限回读](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_EXTERNAL_RAW_KEEPER_BUILD_V5/acl-readback.json)
- [组件主令牌与拒绝检查代码](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_RAW_KEEPER_RESTRICTED_V3.h)
