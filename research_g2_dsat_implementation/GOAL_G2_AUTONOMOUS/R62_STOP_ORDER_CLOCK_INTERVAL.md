# R62 停止下发与实际退出的时钟区间

**同柄 ExitTime 在具备可靠时钟误差界时可证明提前退出。** 仅靠有限的计时配对或观察到停止之后的退出，仍无法建立完整终止归属。两次普通自有进程对照取得相对观察点先后不同的真实 ExitTime，退出码均为 `1`，且均由进程自身异常退出。此证据提供具名取证方法；R58 原验收的独立请求、回值、退出、R 空与清理事实仍按各自条件验收。 [R58 冻结停止合同](D:/毕业设计/research_g2_dsat_implementation/2026-11-17_r58/R58_BARRIER_AND_TERMINATION_CONTRACT.json) · [上一轮退出码碰撞](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_TERMINATION_ATTRIBUTION_AND_EXIT_CODE.md)

## 冻结通过判据与可主张范围

R58 的合同要求 P 在 R 外，获真实 Barrier 后按进程柄复核身份、成员和当时仍未 signaled，随后按正常轨迹发起一次 R 终止并记录实际回值，再通过原进程句柄观察各退出与 R 空。规范把请求、回值、退出和清理明确分列，证据合同还写明停止期间的子异常／未知前缀是单独的完整证据责任。上一轮反例限于「三个退出均由该次 Stop R 造成」这项较强结论。它说明不能用 `local_ok` 证明该因果说法。将所有退出归于同一次停止需要额外取证，该要求不改变已有 R58 的具名本地判据或给旧报告添加批准条件。文稿可把验证过的 OS 事实照实报告，把额外因果归属单独列为 `UNKNOWN`。 [R58 原四类观察与预期码](D:/毕业设计/research_g2_dsat_implementation/2026-11-17_r58/04_BARRIER_TERMINATION_AND_EXIT_EVIDENCE.md) · [R58 本地结果和错误流的边界](D:/毕业设计/research_g2_dsat_implementation/2026-11-17_r58/R58_NATIVE_PROBE_EVIDENCE_CONTRACT.json)

R62 的 `Native.call` 先通过工作或清理门登记 `admitted_monotonic`，还要争用锁、保存 pending 后才进入实际函数。`returned_monotonic` 在该函数返回、LastError 和适用结果已采以后登记。若两次时钟均有效且属于同一批准域，二者给实际下发时点一个包围区间。最早时间是允许入场的时间，实际 ABI 尚未进入。最后时间含函数执行以及返回后操作。未获返回或时钟确认时不能以预定截止补齐一端。R62 固定 CPython 使用 GetTickCount64 的既有观察仍适用。外层若选原生 QPC 或墙钟观察，应保留相应单位、读源和转换证据。 [原 `Native.call` 时间记录](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:560) · [原已观察到的不同单调时钟](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_HOST_TARGET_CLOCK_DOMAINS.md)

## 有界误差时的严格判定

令 `q` 为同一实际 QPC 域的整数计数，`F` 为真实频率，`s=10^7/F` 把 QPC 单位换算成 FILETIME 的 100 ns 单位。写出 `A(q)=s·q+K(q)`，其中 `A` 是真实该域对应的墙时、`K` 可在轨迹中改变。每个已认证的锚点 `(q_i^-,a_i,q_i^+)` 由 QPC、精确墙钟、QPC 三次读取按实际顺序取得。若读值误差绝对值有上界 `ε_i`，锚点时刻的 `K` 落在 `[a_i−ε_i−s·q_i^+, a_i+ε_i−s·q_i^-]`。

若在覆盖该次实际子退出的区间内，还能证明 `K` 相对每个锚点最多改变 `ρ_i`，则对每个锚点扩大上述区间左右各 `ρ_i`，再求交得 `[K_lo,K_hi]`。交为空表示前提或证据不相容。若同一已退出进程柄的读回时间为 `e`，且这个 ExitTime 与实际退出事件的时间戳误差有可信上界 `ε_E`，则退出 QPC 时段为

`E = [(e−ε_E−K_hi)/s, (e+ε_E−K_lo)/s]`。

此式须用整数或精确有理数并带出可信舍入，实际频率和时间读取实现也须可核。若停止进入区间是 `S=[S_lo,S_hi]`，比较结论为

- `E_hi<S_lo`，已证该子在本次 API 下发前退出，不能把这次退出归于该调用。
- `E_lo>S_hi`，已证该子在下发之后退出。对导致退出的机制仍需其他事实。
- 区间接触或交叠、校准不相容、任一误差域缺失，顺序保持 `UNKNOWN`。

作为同域的另一条可证路径，若用真实保留进程柄已经在 STOP 前取得 signaled 回证，且该回证发生先于 STOP 的严格时序可证，则可直接证明早退，不必换算墙钟。没有及时观测到 signaled 不会形成正向因果证据。 [原同柄 ExitTime 的 API 义务](D:/毕业设计/research_g2_dsat_implementation/2026-11-17_r57/sources/official/W29.txt:30) · [原等待和退出观察](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:976)

用精确有理数检查 `s=1, ε_i=1, ρ_i=2, ε_E=1`，锚点 `(0,1001,2)`、`(100,1101,102)` 得 `[K_lo,K_hi]=[996,1004]`。在同一 `S=[60,62]` 下，`e=1050,1055,1061,1075` 分别得到 `[45,55]`、`[50,60]`、`[56,66]`、`[70,80]`。四个判定依次为早退、接触未知、交叠未知、晚于下发。把第二锚点的墙值改为 `1120` 会令交为空且应停止判断。

没有全域 `ρ_i` 约束时，有限配对可以漏掉中间的墙钟变化。取同一 QPC 采样点 `0,60,100`，三次原墙值均为 `1000,1060,1100`，STOP 位置是 `q=60`。第一条轨迹的墙钟正常，进程在 `q=50` 退出，显示 `e=1050`。第二条轨迹在 `q=65` 时墙钟减少 20，`q=70` 时进程退出得到同一 `e=1050`，在 `q=90` 恢复原偏移。因此锚点一致、退出原值一致，真实先后相反。本轮只核这个算式，没有修改实际时钟。实际样本可支持某次同时刻相关，不能用有限样本量宣称未来调度、漂移或时钟调整的上界。 [既有 CC02 墙钟与运行时间比较](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_CLOCK_AND_COMMIT_RECOVERY.md)

## 真实普通进程对照与须计成本

固定解释器以 `-I -S -B -X utf8` 启动两个普通子进程。每个只等待父进程给 1 字节，随后按原普通 Python 异常退出。父进程用创建时返回的同一真实进程柄等待后取得 ExitTime，读取 QPC 频率均为 `10,000,000`。以下给出原始中间锚点；`a` 为 FILETIME。对照使用观察点代替实际 STOP，且已分别控制释放一字节是在观察点之后，或已在观察点前完成整个退出观察。没有创建 Job、调用 TerminateJobObject、运行任何项目入口或读取原件。 [固定解释器锁](D:/毕业设计/research_g2_dsat_implementation/2026-11-17_r56/R56_COMMAND_AND_MASTER_TEMPLATE.json)

| 普通轨迹 | 观察点 `(q^-,a,q^+)` | 同柄实际 ExitTime | ExitTime 减墙锚点 |
|---|---|---:|---:|
| 自行退出早于观察点 | `(1193232378393,134395582082603117,1193232378426)` | 134395582082569572 | −33,545 × 100 ns |
| 自行退出晚于观察点 | `(1193232478968,134395582082703700,1193232479024)` | 134395582083214465 | +510,765 × 100 ns |

这两个具名差值分别为 **−3.3545 ms** 和 **+51.0765 ms**，均由已核普通角色顺序独立确认。后一条直接示范「晚于标记」能够与纯自行退出同时成立。未用这两项样本推断未来误差或真实的 Windows Job 终止归属。

记录两个 QPC／UTC／QPC 锚点的具名明示费用至少有 **6 次时钟 API 调用**；若临界窗口不与所记录锚点重合，真实 STOP 参数提交和返回还需其自己的观察。正式三子 ExitTime 仍可由现有 24 入口中的 `GetProcessTimes` 读取。上轮旧 P 包装具名增加的三次费用为 `15/9/3/0`（clock/io/native/polls），不能将锚点用量静默吸收进去。当前 R62 Native 表没有 `QueryPerformanceCounter` 或 `GetSystemTimePreciseAsFileTime` 专用入口；正式方案应明确由具名外部观察者或独立已许可的入口承担、计费和验证这些观测，保持当前直接 ABI 申请的原作用范围。 [上一轮三子查询费用](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_TERMINATION_ATTRIBUTION_AND_EXIT_CODE.md) · [冻结 R62 Native 表](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:529)

`R62_CONSERVATIVE_EXIT_ORDER_WITNESS_PROVED_CONDITIONALLY`。Task D 可照原 R58 案件收集成员、STOP、退出和结清证据。若论文要主张各退出由该次 R 终止造成，先固定停止前的真实可观测顺序及有权发其他退出的来源，再选择能给全域因果的独立证据。两种时钟的实际授权、完整额度、CC02 与正式 Job、定向回归均未生效，本轮无工程改动。 [真实单次任务合同](D:/毕业设计/research_g2_dsat_implementation/2026-11-17_r58/R58_BARRIER_AND_TERMINATION_CONTRACT.json)
