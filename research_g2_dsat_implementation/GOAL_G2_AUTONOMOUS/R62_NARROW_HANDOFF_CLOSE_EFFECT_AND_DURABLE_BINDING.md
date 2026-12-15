# R62 宽柄移交到窄柄时的关闭证据

复用冻结的 `Native.close`、`Native.call`、`cleanup` 等源函数，得到两种账面状态相同的失败。调用前拒绝时，原宽柄仍有效；底层关闭成功而记时或见证写入随后失败时，原柄已失效。两者均留下 **`close_attempted=true` 且 `owned` 仍含旧柄**。原收尾会把这种条目继续纳入退出观察。另核到通用 CloseHandle 记录缺少实际句柄参数，单条成功行不足以绑定正式交接中关闭的是哪个原柄。所有对照均在内存完成。 [实际内存证据与复现](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_R62_NARROW_HANDOFF_CLOSE_ORDER.json) · [冻结关闭函数](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:597)

## 原函数的失败窗口

原 `Native.close` 先把数值加入 `close_attempted`，随后经 `Native.good` 进入 CloseHandle。底层返回后，`Native.call` 会先填充返回值和计时，再移动 pending 至 log，随后写入并同步 Witness。这些步骤均正常返回时，`Native.close` 才移除 `owned` 项。捕获了调用但尚未返回给接收方的引用，原 `cleanup` 通过 `native.owned` 补入 children，再实际发起退出观察。补入时未排除 `close_attempted`。后续关闭阶段仍会拒绝或跳过这项重复关闭。 [原生调用包装](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:559) · [补记实际捕获和关闭阶段](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:988)

| 故障注入 | 模拟内核中的旧柄 | 原账面旧柄 | 后续原 cleanup 是否尝试退出观察 |
|---|---|---|---|
| 实际下发前的计量拒绝 | 仍有效；CloseHandle 下发数 0 | 已标尝试、仍在 owned | 是 |
| 模拟 CloseHandle 返回失败且没有关闭作用 | 仍有效 | 已标尝试、仍在 owned | 是 |
| 模拟关闭已成功，其后计时失败 | 已失效 | 已标尝试、仍在 owned，pending 已记返回 1 | 是 |
| 模拟关闭已成功，其后 Witness 失败 | 已失效 | 已标尝试、仍在 owned，log 已记返回 1 | 是 |
| 关闭及完整记录均成功 | 已失效 | 已移出 owned | 否 |

前四条的 `CLEANUP_CONFIRMED` 均保守为 false，原程序没有把它们登记为清理成功。在后两种记录失败的对照，访问的数值已非有效原柄。这里只观察了对无效模拟原柄发出查询，没有在真实 Windows 尝试句柄重用。已失效数值不能再代表原进程。确认到的旧事实从已经绑定的同物新观察柄或独立外层持有者获得。 [原等待及退出码检查](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:976)

## 两类记录能承担的证明范围

- 模拟原 `duplicate_query` 的选项 0 在生成新柄后、见证失败前，原柄 `41` 和新柄 `42` 都有效，而且新柄已通过 capture 登记。这支持先保留原引用、独立核对窄副本的持有者和实际对象，再分别处理旧柄。该对照给的是已有不随复制关闭源柄的包装行为，真正从进程宽柄取得同一对象窄观察的实际权限还未验证。旧普通 Windows 实测中，同时自动关闭源的模式在失败时也可能已经关闭源。 [已知复制失败的独立 Windows 实测](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_DUPLICATE_FAILURE_SOURCE_LIFETIME.md)
- 两次成功模拟关闭分别作用于独立夹具中的 `41`、`42`。输出的规范 Native log 行完全相同，均只有 API、序号、角色、返回、时点及 cleanup 等相关字段，`read_handle` 均为 null。这个对照说明，若另无被信任的序号、对象及句柄归属对应，不能凭某条 `CloseHandle=1` 一般性宣称完成了原宽柄的收回。真实退出及身份需要同一对象的独立证据。 [通用 Native 原记录字段](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:560)

## 正式交接需要满足的最小责任

1. 捕获与确认窄副本后，再发起显式关闭旧柄。当次操作在下发前绑定实际进程、原／新持有者、权限和原柄标识。若不能确认副本属于同一对象，保留所有已知权源、实际资源和原失败。
2. 用真实原生返回反映本地句柄状态，并独立记录见证状态。已经确认原生关闭的旧引用应停止用于读、等待和关闭，即使持久证据仍待确认。如果无法证明关闭是否发生，则保守隔离旧引用，不能由已尝试标志推导成功、再发出操作或解除授权。外部对持久化的证据未闭合时继续标记 UNKNOWN。
3. 不以未知收回原宽柄作为放行读入或启动下一角色的条件。仍需观察真实同物、获准的窄柄、旧宽柄不再可用、权限和资源。在正式早失败中有无法观察的接受写、关闭及资源占用，应按原失败后果处理。现有源并未实现该换柄流程，不将本轮分析登记为批准。

在具名 P 正常晚回执分支，若从原保留宽柄改为新增一次窄复制、显式关闭旧柄、最后关闭新的窄柄，相对原只关闭旧柄的方案，P 多两次 Native 操作，且验证交接时至少多持一只句柄。按此前具名类型宽度给两条 P Native Witness 分别预留 1,065 字节，仅此分项就是 **2,130 字节**，较 **14 字节**旧余 2,116。若实际明确替换既有调用，或有已付的真实同物证据，则重新合账。这个差额是原具名具序的预留比较，未把它作为所有窄化方式的字节下界。 [原 Native Witness 预留](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_WITNESS_RESERVE_INTERLEAVING.md) · [晚回执具名费用](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_LATE_RECEIPT_INPUT_ARCHIVE_JOINT_BUDGET.md)

`R62_CREATOR_HANDLE_NARROWING_REQUIRES_CLOSE_EFFECT_AND_DURABLE_BINDING`。下一项是审定正式角色如何从真实窄柄与旧宽柄分别见证本地作用和耐久归属，再按完整资源与前置读门验收。单次普通加载请求仍只覆盖各自独立的启动诊断。本轮未编写候选机制、修改源码或权限、读取原件或运行目标。 [既有创建宽柄范围](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_CREATION_RETURN_HANDLE_AND_PHASE_SCOPE.md) · [当前独立审批](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/HUMAN_APPROVAL_BUNDLE_CURRENT_V1.json)
