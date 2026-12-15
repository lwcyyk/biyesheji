# R62 直接留存 stderr 的追加权限和累计接受量

**普通 Windows 对照确认，追加专用句柄能承载较大 stderr 的完整三段输出。** 固定 CPython 在原受控字节锁故障下，通过 `FILE_APPEND_DATA | FILE_READ_ATTRIBUTES | SYNCHRONIZE` 写入正常前缀 **382,610** 字节、UCRT 回退 **382,450** 字节和最后刷新 **39** 字节。原总长仍为 **765,099**。比较只隔离解释器诊断中的两个动态地址字段，其余字节与已封存宽权限样本逐字相等。这补齐了直接留存候选的具名兼容性以及用最终文件长度核对累计已接受量的必要条件。 [本轮观察及复现](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_R62_APPEND_ONLY_STDERR_FALLBACK.json) · [旧宽权限样本与读回](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G2_NATIVE_FILE_LOCK_STDERR_FALLBACK.json)

## 真实普通 Windows 对照

原封存的较大样本在普通父进程里用 `path.open('x+b',buffering=0)` 创建文件，`Popen(stderr=evidence)` 给子进程同物的普通读写柄。之前追加专用样本已经证明普通 W_s 形状的 2,532 字节可经窄柄落盘，但未覆盖这一组默认 C/UCRT 回退。此轮使用同一固定 CPython 3.12.14、同一个源内合成异常组、同一受控文件锁与相同输入顺序，只替换本轮自有临时路径和子进程实际继承的 stderr 写权限。宽权限父柄仅用于本轮建物、同物锁定、关闭后同步和回读。子进程在 `FILE_APPEND_DATA` 下没有 `FILE_WRITE_DATA`。相关 Windows 文档明确本地文件在该访问组合下的写入不会覆盖现有正文。 [旧 2,532 字节窄柄对照](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_W_STDERR_OBJECT_FINALIZATION_AND_CAPACITY.md) · [Microsoft 文件访问权](https://learn.microsoft.com/en-us/windows/win32/fileio/file-access-rights-constants)

最终普通观察如下。固定样本在锁内正常显示 `doserrno=33`，当时的文件仍为 382,610 字节。释放原确权的锁后，同一子端通过 UCRT 写出回退，再完成最后的 39 字节。等待子进程实际终结并得到预设普通退出 `37`，受控父端对同一个 File ID 同步和回读。后验验证中 `object address` 和 `object type` 两段分别占绝对字节区间 `[382628,382644)`、`[382683,382699)`；保留两次原样本各自的 SHA。只为了普通比较，按固定宽度置换这些数值再逐字核对。两个源文件样本在真正证据口径均以各自实际字节为准。 [原分段及保守失败边界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/EXECUTION_LOG.md:1178)

| 项 | 原宽权限样本 | 本轮追加专用样本 |
|---|---:|---:|
| 正常前缀 | 382,610 | 382,610 |
| UCRT 回退 | 382,450 | 382,450 |
| 末次刷新 | 39 | 39 |
| 原件正文 | 765,099 | 765,099 |
| 原始 SHA-256 | `3494212849d851078d4747244ab36cfad545012650156c3df5095df8771ee19b` | `91bdb42069c431c7d2f72859f80cd49c2a1795abe4671e6ed4fd6a35397a1ab6` |

本轮有三次普通子进程诊断。第一份比较错误地要求跨进程原摘要严格相等。第二份在整个文件上按行首查地址，漏掉紧接前缀、位于分段首部的第一个地址。修正为在冻结的回退边界之后核两处地址并保留原摘要后通过。三个自有临时目录和对象均已清理。上述三次均为普通合成程序启动，没有运行 P/H/L/W、建立 Job 或读取正式 Policy/Approval。 [两次测试核对错误及最终命令](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_R62_APPEND_ONLY_STDERR_FALLBACK.json)

## 累计接受量的适用条件

R59 的 R6 单位按实际 payload 写调用被接受的字节累计，同一对象的 R7 则按实际共存。程序内部 `Meter.take('payload',len(data))` 还有完整请求的保守记录，故已发请求、实际接受量、持久化状态和最后正文长度须分别观察。一次普通测试以完整可写柄对同类空对象分别写入 64 字节，或写 64、归零、再接受 64 个字节。两个最终对象都精确含 64 个 `B`，而两条真实已接受累积分别为 **64** 和 **128**。即使对象身份固定、同步和末次回读均真实成功，允许覆盖的最终正文也只支持最后状态。 [R59 累计接受量单位](D:/毕业设计/research_g2_dsat_implementation/2026-11-17_r59/R59_EIGHT_RESOURCE_COST_AND_APPROVAL.json) · [原 R62 请求前置扣费](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:427)

对于从零字节独占建立的同一 NTFS 文件，如果追踪到所有写者均只能追加、在各自阶段实际结清、没有其他写源、转移、截断、稀疏扩展或写视图改变正文，并且实际接受的每段都原样增长该对象，那么每一步满足 `L_next = L_previous + accepted_i`。逐步求和得到 `final_size = Σ accepted_i`。这项等式允许已完成的部分写，并保留多次真实输出实际占的每个字节。它只描述这个对象的累计接受，所有其他对象、管道传输及截断状态都须按所属分支另计。物理正文已见也须与实际读取、写端封闭、文件同步和独立的外部证据相结合。 [原同物写域及最终读取](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_W_STDERR_OBJECT_FINALIZATION_AND_CAPACITY.md)

在本轮普通对照，受控失败时文件仍为 382,610 字节，随后两段确实增长到 765,099。因此在上述追加、写者均明确的条件下，该对象的具名累计接受量可以核到 **765,099**。受控程序没有记录失败请求的原生 DWORD、各次隐式 CRT 重试和等待；文件尺寸只覆盖已接受字节。正式预算中的已发未知返回按原范围预留，写入前的容量判断需要提前取得上界。追加权限本身也不限制未来写入长度。如果要在事前支持 2 MiB，仍须给每条允许故障下的隐式发送、外侧回退及其他对象建立真实联合上界。 [原 R6/R7 具名布局和约束](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_LATE_STDERR_LOSSLESS_CAPTURE_FRONTIER.md)

`R62_NAMED_LATE_STDERR_APPEND_HANDLE_COMPATIBILITY_AND_ACTUAL_BYTES_BOUNDARY_VERIFIED`。下一项是把这一可观测窄权限取得、真实所有者和停止后的写端封闭接进获准的外层 supervisor 规格，用于保持同一 raw 文件且不重复写。现有三源与角色审签的授权范围独立，完整 B–H、正式 CC02、原生 Job 和定向回归保持原待验收状态。 [外侧 ROOT 原始合同](D:/毕业设计/research_g2_dsat_implementation/2026-11-17_r57/R57_ROOT_TRUST_AND_QUALIFICATION.json)
