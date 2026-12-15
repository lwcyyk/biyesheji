# W_s 独立 stderr 对象与最后写端确认

## 本轮裁决

标准 Windows stderr 文件继承和同流外侧收尾具有已实测的普通组件。该组件可保留上轮反例里已到达物理输出的原文。冻结 R62 尚缺它在 L_s 实际出生边的接线、独立外侧权源、原协议兼容性及全故障容量。与最强适用的标准直连文件、定向继承和外侧收尾相比，本轮无新的机制分离。工作仍处于证明与审定。 [此前完整性反例](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_W_SOURCE_EOF_FIRST_CAPTURE_AND_BUDGET.md) · [标准 Windows 句柄继承](https://learn.microsoft.com/en-us/windows/win32/procthread/inheritance)

## 已观察的标准原文路径

普通外侧持有者排他创建了自有文件，并在首次启动前记卷及 File ID，保持共享读写但禁止共享删除的读锚。用 CPython Windows 标准子进程路径、`close_fds=True`，给 stdin 和 stdout 保留原管道，把 stderr 定向到只具有 `FILE_APPEND_DATA | FILE_READ_ATTRIBUTES | SYNCHRONIZE` 的实际文件柄。标准包装会把选中的标准流作为实际 Windows 继承列表传给子进程。子进程报告的 stderr 文件身份与外侧原对象一致。本次仅用这一报告辅助核对已知自有组件，正式结论仍须由独立受信观察者绑定，不接受目标自报授权。 [普通句柄继承和完整回读](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_STDERR_EXACT_INHERITANCE_AND_WRITE_FENCE.json) · [本机标准子进程句柄表](C:/Users/a1887/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/Lib/subprocess.py:1480)

观察到 stdout EOF 时，子进程仍在运行，stderr 原文文件大小为零。放行后同一子进程通过已定向的 stderr 写出 **2,532 字节**，随后真正退出，状态为 19。父侧故意保留一份已知追加句柄。此时尽管已观察子进程退出，外侧以 `GENERIC_READ | GENERIC_WRITE` 和仅 `FILE_SHARE_READ` 申请排除其他写者，仍得到 Win32 **32**。关闭那份父侧追加柄后，先取得只读不分享写的句柄，实际 `FlushFileBuffers` 返回 Win32 **5**。再由被信任的外侧同物取得允许自身同步的排他写资格，实际 flush 和读取均成功。对同 File ID 的 2,532 字节发出 **2,533 字节**请求，回读与原文一致。期间新的冲突写打开仍返回 32。当前收尾能确认此次外侧同步和回读，对子进程先前是否自行同步仍按原证据登记。 [原始收尾回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_STDERR_EXACT_INHERITANCE_AND_WRITE_FENCE.json) · [FlushFileBuffers 的权限](https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-flushfilebuffers)

### 关闭外侧可写句柄与连续留存

单独重新打开的只读保护句柄不能与同物原 `GENERIC_READ | GENERIC_WRITE` 最终写者同时以仅共享读方式取得。第二个自有样本中，这个重新打开实际返回 32。如果先关闭最终写者再重新打开，中间会缺一段共享保护。普通样本另验证了同一个底层文件对象内的受信只读子集别名。持有原有可写资格时，取得实际同 File ID、显式只读子集且不可继承的别名；关闭原可写句柄后，别名仍保持冲突写打开被拒绝，返回 32。通过该别名真实回读成功。释放最后别名后，冲突写打开才可获得。别名始终留在同一自有可信宿主。后续 read 若共享底层文件位置，须明确唯一读者、读偏移和字节付费。 [文件对象连续性回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_FINALIZER_READ_ALIAS_SHARE_CONTINUITY.json) · [DuplicateHandle 的文件对象与位置语义](https://learn.microsoft.com/en-us/windows/win32/api/handleapi/nf-handleapi-duplicatehandle)

这里的保护观察只覆盖当前 NTFS、同一身份、正常共享规则和没有另一个有权覆盖的主体。给不受信角色交付该别名或其宿主进程句柄须另做有效权限审查。生产路径从预建对象、写端清单、实际退出、未完成写、无其它写者或可写映射、外侧真实 flush，到留存期最后一次可信消费依次核验。若文件身份或权限不明、冲突写端存在或真实同步未返回，留存原文与前缀，终态保持 `UNKNOWN`。合法所有者指明后续取证责任。 [已有共享与映射的局部验证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_OWNED_ARCHIVE_GUARD_AND_READ_ADMISSIBILITY.json)

## 与原 stdout 和失败协议的关系

P 在所列子分支处于 R 外，已有 W_s 的实际进程柄和原生退出观察。这个能力可作为角色结束证据。W 实际由 L_s 创建，冻结创建函数选三根管道端点。若可信外侧预建原文件，仅靠先前等待或关闭本方文件无法让 L_s 手上出现真正获准的 W stderr 写柄。外侧到实际父方的授权责任、句柄传递、真实身份和所有可写别名的关闭均须证明。若 P 本身终止，外部还要保留能够继续确认和读回的真实位置。当前代码把 P 的证据限定为八个文件，尚无该外部 W 原文对象。 [W 出生、P 复核及控制戳](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1185) · [冻结 spawn 句柄列表](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:803) · [冻结固定文件集](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:18)

标准直写的肯定命题如下。在两条原 W stderr 不同但经 H_s 转发首块相同的具名迹中，若 W 实际把完整已提交字节写向事先物理绑定的外部私有对象，且该对象只保留这一角色的原文，外侧完成退出、写者围栏、存储同步和独立精确回读后，两条原文在外部可区分。 stdout 消息及 EOF 仍由原管道观察。普通原文档收尾使用实际进程与文件状态。上轮已证明普通文件临时读零时写者仍能继续，并且冻结循环把读零当作 EOF。把文件直接交给旧 stderr 管道读者会误判。若只将标准写端替换而让原 stderr 管道丢失唯一写端，旧读者也会产生提前 EOF。保持同等可观察的失败语义需要另立已审阶段合同。 [两种原文与同首块](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_EOF_FIRST_AND_NESTED_STDERR_PREFIX.json) · [暂空反例](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_OWNED_STDERR_FILE_ZERO_WITH_LIVE_WRITER.json) · [原读线程规则](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:735)

| 对照 | 能力和费用 |
|---|---|
| 冻结 R62 先由 L/H 转述 | 可记录各层已看见的合法前缀。前次反例显示，及时终止可以使已生成的 W stderr 留在角色进程内。 |
| 现成独立标准流收集后再持久化 | 依赖真实终止、端点绑定和提前排空；同一原文字节在生产者管道和外侧持久化各付一次。若收集器停止或没取得全部 EOF，终态留未知。 |
| 标准预建文件、独占最终同步和保留同对象读别名 | 在所列前提下可单次留存物理原文。另付真正的绑定、同步、读回、角色桌面及失败回证。组件已普通可行，尚未获得四角色正式接线权限和全部资源证明。 |

具名直接原文保全相对于冻结 R62 有实证输入和失败观察的区别。最强成熟对照已经包含标准单次写入和相同的最终封存能力。证据仅支持继续验证系统接线，独立创新资格仍未成立。 [原强通用基线与授权要求](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_ARCHIVE_ONE_WRITE_PREFIX_ADMISSION.md)

## 增量费用和全部失败的硬缺口

继续使用上轮 EOF 先到的具名基础。R6 的 **987,816** 已有 W 原始 2,532 字节的实际写入占位。把该写直接定向到唯一实体，R6 消除未授权的复制义务前仍只计同一笔 2,532。R7 原基础 **995,346** 未留存 W 原文，单份原件增加 2,532 后为 **997,878**，其它失败和终态再加。R2 的一次具名实际回读为 2,533 请求字节。第二个验证者若要重新读全文，需另外付完整请求及读入费用。上轮 L_s 的 49,028 具名占位暂不抵扣，实际变化作为规范控制和失败形状差分另算。两个新组件新增的 R3 状态为围栏与低权别名、读锚的实际重叠。不能用三只示例句柄替代正式外侧及四角色的最大同时持有量。R2/R3/R8 各自尚无完整上界。 [早终止账](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_W_SOURCE_EOF_FIRST_R6_R7_LEDGER.json)

令 (W) 为全部实际被接受的本角色 stderr 原始字节，已列基础中先去掉旧 W 占位。在维持同一其它前缀项且允许实际故障差分 (\Delta_6,\Delta_7) 时，具名公式为：

- (R6 = 985284 + W + \Delta_6)。
- (R7 = 995346 + W + \Delta_7)。

实际要核定 W 的可接受上界和还需要保留的全部原件、数据拷贝、身份、签名及错误回证。旧 R59 的 R6 单位为所有者累计实际接受的 payload。未知短写的可能副作用仍须保守留额。文件最终读回的 `n+1` 是读取和完整性检查。仅在结束时读到超出容量，无法防止此前已经发生的超额写入；仅从短写和丢弃的错误推断原文完整也无依据。旧普通原生 byte-lock 实验表明，拒绝一段终端写入可令 CPython 走额外 CRT 回退及尾部追加。对真实终端可达全域的宽度必须逐一核定，保持下游 stdout 事务与授权阶段。 [R59 原已冻容量单位](D:/毕业设计/research_g2_dsat_implementation/2026-11-17_r59/R59_EIGHT_RESOURCE_COST_AND_APPROVAL.json) · [真写拒绝触发另路输出](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G2_NATIVE_FILE_LOCK_STDERR_FALLBACK.json)

下一项只检查 W_s 实际前置失败终端的完整写入上界，分开标准 C 路径、可达的 CRT 回退、累计原进入点以及取证者确认的真正尾部。先给出在已有强基线和同一失效模型下的最大需要字节数，再决定独立 stderr 单写是否有真实完整容量。现有审批事件、工程源码和正式执行状态均未改变。
