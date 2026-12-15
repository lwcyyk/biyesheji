# R62 写受限令牌对固定解释器和输出路径的实际裁决

**已具名 `WRITE_RESTRICTED` 令牌能够通过 R62 固定解释器的读／执行描述符检查，但当前原样 R62 仍无法由它取得第一层输出目录的创建权限。** 同一令牌在现有消费保护候选的 `authority` 上还获授 `FILE_DELETE_CHILD`。因此两种初步假设可以排除，即「读到原解释器就能够按冻结路径运行」以及「所有修改和删除能力均因写限制而消失」。结论来自本次只读现机检查与历史普通合成观测。 [新观察和复现](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_R62_WRITE_RESTRICTED_TOKEN_ACCESS.json) · [上轮实际目录和角色边界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_ONE_SHOT_SLOT_CUSTODY_AFTER_RESTART.md)

## 现有 Windows 能力与历史结果

Microsoft 的 `CreateRestrictedToken` 文档将 `WRITE_RESTRICTED` 定义为仅在评估写入时使用限制 SID。历史 CC02 普通合成环境已分别试过全限制和写限制，两种实际子进程均创建成功并报告有限制的真实主令牌，随后退出状态都为 **`0xC0000142`**。当时的记录只给出 DLL 初始化失败的类别，缺少确切的失败 DLL、路径和动作。两种实际令牌在本历史对象情形都能读取已密封合成原文。写限制还允许 staging 的列举和读取，并能以父目录 `FILE_DELETE_CHILD` 以及合成文件 `DELETE` 打开。全限制样本对这些请求拒绝。旧对照中未删除证明文件，范围仅为准备与无害子程序。 [旧真实令牌、访问和子退出结果](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_CC02_PRIMARY_TOKEN.json) · [CreateRestrictedToken 文档](https://learn.microsoft.com/en-us/windows/win32/api/securitybaseapi/nf-securitybaseapi-createrestrictedtoken)

## 本次精确对象和描述符比较

固定 CPython 3.12.14，核已锁解释器 SHA。当前普通进程以自身令牌派生 `flags=0x9` 即 `DISABLE_MAX_PRIVILEGE|WRITE_RESTRICTED`，限制 SID 为 `S-1-5-12`。只对四个具名现有对象的安全描述符作 `AccessCheck`。派生令牌未安装到线程，未用来打开对象、运行 P、启动子进程或生成权限。查询前后卷及 File ID 保持，所有引用均已释放。本表的「允许」只证明当下读取的安全描述符对该令牌授予相应访问；完整打开、父链、属性、锁和实际 loader 仍须相应观察。 [真实四个物理身份及访问矩阵](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_R62_WRITE_RESTRICTED_TOKEN_ACCESS.json)

| 物理对象 | 普通令牌 | 写受限令牌 |
|---|---|---|
| R62 固定 C 盘 `PYTHON` 指向的真实 `python.exe` | `READ_DATA`、`EXECUTE`、`WRITE_DATA` 均允许 | 读和执行允许，写拒绝 |
| R62 冻结驱动的已知 `.py` | 读写均允许 | 读允许、写拒绝 |
| `research_g2_dsat_implementation`，首个运行目录的直接祖先 | 列举、增加文件和子目录均允许，`DELETE_CHILD` 拒绝 | 列举允许，两项增加和 `DELETE_CHILD` 拒绝 |
| 现存 CC02 `authority` | 列举和六项管理均允许 | 列举、`DELETE_CHILD` 允许，增加文件／目录、`DELETE`、`WRITE_DAC`、`WRITE_OWNER` 拒绝 |

这里测到的 C 盘解释器物理 ID 为卷 `5eecea8decea5eb1`、ID `0000000000000000000500000022bf3a`，文件路径仍为原 R62 固定值。`FILE_EXECUTE` 通过只核当前这一个对象。真实映像入口、依赖 DLL、当前目录和完整运行初始化仍须独立验证。历史两次 `0xC0000142` 的精确原因保持未证。 [R62 固定解释器与源路径](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:9) · [原普通与受限启动的记录](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_CC02_PRIMARY_TOKEN.json)

## 现目录和冻结代码的两个阻碍

第一，R62 的 `OUTPUT` 固定为研究 BASE 下 `r57_native_qualification_runs\job_semantics_001`。`Evidence` 先要求此父目录和运行目录都不存在，然后先创建前者、再创建后者。本轮实查 `r57_native_qualification_runs` 不存在。在给定同一实际安全描述符和该写受限令牌时，第一步所需祖先目录的 `FILE_ADD_SUBDIRECTORY` 拒绝。因此即使后续能单独证明库初始化、路径与源加载，当前权限也不能支撑原样成功的 Writer 路径。先人工创建受保护输出父目录又会触发 `RUN_ALREADY_CLAIMED`。未来合格方案须按原作用域和原路径取得实际目录创建能力，或获批重基线到专用受保护输出根、保留单次独占语义。宽化历史目录的写权限不是已许可操作。 [原第一层创建](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:394) · [Windows 目录访问位](https://learn.microsoft.com/en-us/windows/win32/fileio/file-access-rights-constants)

第二，当前 `authority` 具名描述符的写受限访问仍授 `FILE_DELETE_CHILD`。普通旧 CC02 对照在另一个隔离合成父目录里也实测了此位，并对合成密封文件成功获取过 DELETE 权；当前真实 `authority` 上只做了只读 `AccessCheck`，没有获取任何删除或写能力。在正式消费槽模型里，父目录的删除子项权限、文件的 DELETE、ACL 所有者控制和祖先身份都须分别证明，不能用单项 `WRITE_DATA` 被拒绝替代。`authority` 的列举仍允许，也说明同类令牌不能单独承担 CC02 中不允许提前读的源权限；仍由各实际读取者和流程条件负责。在旧受限 AppContainer 中同物 `authority` 的 `FILE_DELETE_CHILD`、增加、删除与写 ACL 实际拒绝，属于另一个已批准的权限上下文。 [旧真实父目录和文件权限](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_CC02_PRIMARY_TOKEN.json) · [同物既有 AppContainer 复核](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_EARLY_ARCHIVE_NAMESPACE_PREPARATION_RESULT.json)

`R62_FIXED_PYTHON_READABLE_UNDER_NAMED_WRITE_RESTRICTION_OUTPUT_AND_CUSTODY_BLOCKED`。对具体 Windows 标准方案，已将既有准入收敛为真实加载闭包、正式受保护输出根以及父链无删除能力。可审后继沿当前 C 路径或已获准准备运行时，逐对象给出实际权限与真实隔离的完整证据；当前各有未解决条件。没有新修改工程、账号、ACL、批准、令牌配置文件和正式任务运行。 [现有 R62 四角色与原生授权点](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_FOUR_ROLE_D_ACCEPTANCE_MATRIX.md)
