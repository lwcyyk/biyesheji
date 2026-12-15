# R62 外层原始文件的条件接受量上界

**在已限定的 NTFS 追加路径上，追加专用句柄与持续持有的越 EOF 排他字节锁可以给单个原文件的已接受正文建立上界。** 已有普通对照完整经历 382,610 字节处的拒绝及解锁后的续写。本轮结合 Windows 原规则给出只在锁连续有效时成立的全称不变量。正式方案还须证明每条获准输入的完整原文可在上界内交付，并支付锁持有、故障和外侧取证；拒绝后只留前缀的状态继续是 `INCOMPLETE` 或 `UNKNOWN`。 [已实测窄柄输出](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_R62_APPEND_ONLY_STDERR_FALLBACK.json) · [累计接受量等式适用范围](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_APPEND_ONLY_STDERR_ACCOUNTABILITY.md)

## Windows 原规则与正式前提

- `FILE_APPEND_DATA` 在本地文件未授予 `FILE_WRITE_DATA` 时不能覆盖旧数据。`NtWriteFile` 文档进一步明确，仅有 `FILE_APPEND_DATA` 写权限时忽略传入 `ByteOffset`，从当时 EOF 追加。文件元数据读取和同步的附加权利仍按实际对象证明；给普通角色的写柄保持这一窄权。 [文件访问权常量](https://learn.microsoft.com/en-us/windows/win32/fileio/file-access-rights-constants) · [NtWriteFile 的 EOF 规则](https://learn.microsoft.com/en-us/windows-hardware/drivers/ddi/ntifs/nf-ntifs-ntwritefile)
- `LockFileEx` 允许锁住超过当前 EOF 的区间。排他锁阻止其他进程读写该区间，锁持有进程另开文件柄也不能在持锁期间通过该新柄访问被锁区间。锁不覆盖映射视图，持有进程退出或对应文件关闭后系统会清理锁。证书须锁定原 File ID、成功获得排他锁的真实同一保护柄及其完整生存区间。 [LockFileEx 原文](https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-lockfileex)
- 将候选原文件从零独占建立。先验证 `L=0`、同一个确权 NTFS 对象、所需无重解析保护，随后在零起偏移 `B` 持续锁定区间 `[B,B+1)`。实际写者持不同的追加窄柄。保护者不会写目标区、提前解锁或被同一 Job 一并回收；受信观察证明全部可写映射、拥有可覆盖写权限的别名、独立扩展或截断和改写能力均处于禁止状态。对实际故障路径还须核真实继承、外侧主体隔离和所有偶发文件句柄。 [已有继承、同 File ID 和收尾要求](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_W_STDERR_OBJECT_FINALIZATION_AND_CAPACITY.md)

## 接受量证明及不能合并的验收

用 (L_k) 表示截至第 (k) 次有实际文件增长的原生写之后的逻辑文件长度。先有 (L_0=0≤B)。若 (L_k≤B)，合规追加从 (L_k) 连续发生。要使 (L_{k+1}>B)，该次写必接受从零计数的第 (B) 字节，或者以另一种能力跨过该位置增长文件。仍受有效排他锁的追加写不能接受这一字节，其他增长方式已由实际对象合同排除。无论原写整体拒绝或只接受锁前的一段，均有 (L_{k+1}≤B)。归纳得到整个已核持锁期 (0≤L_k≤B)。在已接受段不可覆盖、不可裁剪的条件下，上一轮的累计等式仍成立，故同一空对象的 `R6_accepted≤B`，`R7_body≤B`。锁的位置是从零计数，`B=0` 时从第一字节开始拒绝。 [WriteFile 与文件锁](https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-writefile)

这份上界依赖实际持锁者在整个写能力存续期间保持同物锁。已有追加专用普通对照中，`B=382,610`，故障在锁持续时使文件仍为 382,610 字节。释放锁后，UCRT 回退和刷新实际追加 **382,489** 字节，使最终长度变为 **765,099**。这条观察直接展示了提前释放时动作会越过原界，不能事后以「早期曾加锁」证明全程上界。正式收尾应在真实子进程终止、在途 I/O 已核、所有写端封闭后，才能释放保护，再按原顺序同步、同物精读和核持久化。锁位处于原文之外时，合法 EOF 哨兵的位置与该锁重合，应在无写能力后安排释放和独立读回，保留写者隔离。 [实际锁持有、失败、解锁及续写](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_APPEND_ONLY_STDERR_ACCOUNTABILITY.md)

上界只限于写入已接受的正文与对象中共存的原文件。较大的原消息、被拒绝的写请求、未知返回、等待、线程回收、CPython 可能的后续回退和外侧见证，都不是这一个数能覆盖的量。触边时，原终端仍可能在进程内先构造完整异常、再次尝试输出或在失去 writer 前缀时拒绝。应保持原 R6/R7/R8 的分别计费和外侧错误证据。若目标是完整恢复每条获准路径的全部正文，须独立证明这些路径的期望产物总量≤B；触边只交付前缀就进入失败或未知。此处没有扩大允许失败的合同。 [上一轮已核 CPython 回退与原物读回](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_APPEND_ONLY_STDERR_ACCOUNTABILITY.md) · [原完整证据与 2 MiB 合同](D:/毕业设计/research_g2_dsat_implementation/2026-11-17_r58/R58_NATIVE_PROBE_EVIDENCE_CONTRACT.json)

## 具名先前预算的上限代入

沿同一晚 Receipt、`Q=32,U=0` 的条件表。剔除已单列的原 stderr `765,099` 字节，旧 R6/R7 其余部分分别为 **1,288,252／1,285,696**。假设已列 G4 认证 **35,183／23,919** 和 Witness 的 **7,455** 额外预留仍同时存在且无重叠，能够分配给全部尚待落盘的外侧 raw 与外部新增开销的空间为：

| 规划账 | 固定已列费用 | 剩余预算 |
|---|---:|---:|
| R6 | 1,288,252 + 35,183 + 7,455 = 1,330,890 | 766,262 |
| R7 | 1,285,696 + 23,919 + 7,455 = 1,317,070 | 780,082 |

令 `B_o`、`B_e` 为尚未计入的外侧 stdout、stderr 两个实体上限，`X_6`、`X_7` 为同次其它真实外部费用。须同时有 `B_o+B_e+X_6≤766262` 和 `B_o+B_e+X_7≤780082`。若给 stderr 具名旧样本的 765,099，较紧 R6 只余 **1,163** 字节。这份算术不把 `766,262` 当成已批准的 stderr 单独额度，也不把外侧实体、锁调用、其它原文或观察者本身计零。旧 R62 的四条全帧预留仍独立约束原始准入。 [旧同一 R6/R7 表](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_SINGLE_COPY_R6_R7_BUDGET.json) · [G4 认证分项](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/EXECUTION_LOG.md:1245) · [Witness 交错预留](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_WITNESS_RESERVE_INTERLEAVING.md)

`R62_NTFS_APPEND_ACCEPTANCE_CEILING_CONDITIONALLY_PROVED_COMPLETE_PAYLOAD_OPEN`。此工作只组合现有 Windows 标准语义和已观察的普通对照，对可用成熟工程给出标准基线。不构成新机制分离，也没有编写候选代码、设置新锁或启动目标程序。下一项是验证实际权限保持上述前提所需的真实监督者及所有写端，并给原合同中全部获准终端分支确定字节上界、关闭和外侧费用。正式 CC02、Native Job 和 G2 回归仍待各自实际验收。 [原监督者及独立权限范围](D:/毕业设计/research_g2_dsat_implementation/2026-11-17_r57/R57_ROOT_TRUST_AND_QUALIFICATION.json)
