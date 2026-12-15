# R62 持久消费槽的实际令牌与跨重启保护

**同一个 NTFS `authority` 对象在普通所有者令牌下允许六项管理权限，在历史受限 AppContainer 下对六项实际打开均拒绝。** 本轮对当前实际令牌作只读 `AccessCheck`，与旧准备结果的卷及 File ID 完全相符。冻结 R62 的角色创建没有改变主令牌。因而若监督者和 R62 运行树共用当前普通令牌，不能借另一进程、Job 或同路径摘要为消费槽建立持久隔离。本轮没有试图写入、删除或更改任何对象。 [本轮读证及复现命令](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_R62_STABLE_SLOT_OWNER_ACCESS.json) · [上一轮稳定消费键证明](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_PLAN_EXCLUSIVE_PUBLICATION_AND_ONE_SHOT_BOUNDARY.md)

## 同一目录的权限证据

固定 CPython 3.12.14 在普通只读组件中，获取当前进程令牌的查询／复制权限，并以该令牌的临时引用将原安全描述符输入 Microsoft `AccessCheck`。目录元数据经 `GetNamedSecurityInfoW` 读取，检查前后 `lstat` 的设备和 inode 相同，均无重解析。没有用这些权限打开目录，没有实际对文件发出写或删除，也没有给别的进程加权。权限结论限于该描述符与所核令牌；真实文件打开仍受文件分享、祖先、对象身份和活动句柄的限制。 [Microsoft AccessCheck](https://learn.microsoft.com/en-us/windows/win32/api/securitybaseapi/nf-securitybaseapi-accesscheck) · [本轮原结果](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_R62_STABLE_SLOT_OWNER_ACCESS.json)

| 精确的目录及请求 | 本轮普通令牌 `AccessCheck` | 历史受限 AppContainer 在 `authority` 的实际打开 |
|---|---|---|
| `authority`, `FILE_ADD_FILE` `0x2` | 允许 | 拒绝，Win32 5 |
| `authority`, `FILE_ADD_SUBDIRECTORY` `0x4` | 允许 | 拒绝，Win32 5 |
| `authority`, `FILE_DELETE_CHILD` `0x40` | 允许 | 拒绝，Win32 5 |
| `authority`, `DELETE` `0x10000` | 允许 | 拒绝，Win32 5 |
| `authority`, `WRITE_DAC` `0x40000` | 允许 | 拒绝，Win32 5 |
| `authority`, `WRITE_OWNER` `0x80000` | 允许 | 拒绝，Win32 5 |

旧 `CC02_EARLY_ARCHIVE_V1/authority` 的 128 位 File ID 以字节序记录为 `ed4d1b00000002000000000000000000`。本轮以数值表示为 `000000000000000000020000001b4ded`，按小端转换完全相同；卷序列均为 `ea66413a66410931`。目录及其保护根仍采用受保护 DACL，普通所有者与 SYSTEM 有 `0x001f01ff`，而许可验证的 AppContainer 不是同一个有效访问上下文。本轮同样只读核到 Archive 根的六项均允许；Goal 根对增加文件／子目录、`DELETE` 及 `WRITE_DAC` 允许，对 `FILE_DELETE_CHILD` 与 `WRITE_OWNER` 拒绝。不能把 Goal 根某一项拒绝推断为其他对象已经安全。所有旧目录只用于已批准的 CC02 合成范围。 [旧实物身份与实际受限访问 70 项](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_EARLY_ARCHIVE_NAMESPACE_PREPARATION_RESULT.json)

## 对正式启动和重启的影响

冻结 `spawn` 在实际 `CreateProcessW` 时仅设置把三个标准柄和适用 Job 载入的属性。Microsoft 原文明确普通 `CreateProcessW` 使用调用进程的主安全上下文。令 P 确实由拟议签发者以这份普通令牌启动，而且各角色沿冻结的相同创建接口。此时 P/H_s/L_s/W_s 对上述对象若仍处于同一有效访问条件，目录 DACL 无法按进程名区分它们。禁止继承消费槽柄也不会撤销按路径由该主令牌赋予的操作权。Job 归属继续提供执行和终止范围，不能据此登记槽的跨进程写入隔离。若实际根监管者与运行树仍是同令牌但属于同一已授权可信执行边界，应在这份故障合同中清楚给出责任，以及目标 Worker 没有获得保护存储的真实条件。本轮没有把普通令牌的读证套成已运行的 P 或 Worker 权限。 [冻结 `spawn`](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:803) · [CreateProcessW 主安全上下文](D:/毕业设计/research_g2_dsat_implementation/2026-11-17_r57/sources/official/W06.txt:20)

有一种必须排除的恢复混淆。第一条执行中本来就没有消费对象。第二条已经创建和确认同一 `K` 的消费对象并发起过 P，旧外层随后退出。如果另一个可破坏根绑定的访问上下文能够移去、覆盖或替换该消费证据，新外层最后也可能只看到缺失。对该次缺失的相同观察，无法推回尚未消费的真实历史。因此标准 create-new 的一次性证明以持久同物、禁止回滚和真实防删除为前提。已有自有临时目录实验核实，能否删除还取决于父目录 `FILE_DELETE_CHILD`。原文件 ACL 不授 `DELETE` 时，父目录有该权限仍使 DELETE 打开获准。去掉父项后真实返回 5。本轮没有制造或执行上述消失历史，仅明确正式验收要覆盖的状态。 [自有 NTFS 的父目录访问反例](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_CC02_NTFS_RETENTION_ACCESS_BOUNDARY.json) · [R62 原独占槽的条件证明](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_PLAN_EXCLUSIVE_PUBLICATION_AND_ONE_SHOT_BOUNDARY.md)

## 两条现有工程条件的责任

- 保护柄和共享围栏可以在仍由外层持有期间支持已核同一对象的连续性。其持续条件要付实际句柄、权限、检查、实际取消与关闭费用；外层退出后还须能以持久保护根与另一个获准主体核对旧事实。把失效的保护柄当作永久的消费防重用会产生上述恢复歧义。 [同物读子集别名连续性实测](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_FINALIZER_READ_ALIAS_SHARE_CONTINUITY.json)
- 使用已测过的受限有效令牌是平台基线之一。在 R62 适用前，须真正将候选 P 和其后代绑定到不同于外层的已授权安全域，并逐项核对正式可写输出、只读输入、源加载、外层受信控制及 `PLAN` 私有根。原 AppContainer 的批准有自己的具体作用范围。冻结 R62 的绝对解释器和真实 R/O/I 链各有独立准入责任。已有或拟选的独立系统主体也须明确其实际范围、故障和费用。 [现有准备运行时的源及 ABI 职责](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_PREPARED_RUNTIME_ROLE_BINDINGS_AND_ABI_COVERAGE.json) · [R62 真正全案的角色与费用条件](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_FOUR_ROLE_D_ACCEPTANCE_MATRIX.md)

`R62_SAME_TOKEN_PERSISTENT_SLOT_CUSTODY_EXCLUDED_UNDER_NAMED_CONTEXT`。下一项是由实际外层签发者明确其与运行树的有效访问上下文及跨重启保护，逐物核定私有消费对象和祖先的真实权限。若考虑稳定已有 `PLAN` 作为唯一消费持久记录，仍须先以真实作用域固定实际 signer、持有者和写入后启动顺序。现有批准范围、源码、ACL 和各项正式运行均未改变。 [当前统一批准与执行状态](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/HUMAN_APPROVAL_BUNDLE.json)
