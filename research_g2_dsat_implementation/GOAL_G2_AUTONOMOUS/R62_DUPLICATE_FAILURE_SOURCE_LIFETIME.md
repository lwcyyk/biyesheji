# R62 句柄交付失败与原引用的保全

本轮实测 `DuplicateHandle` 返回失败时，原进程柄是否仍有效取决于复制选项。两个失败均返回同样的 Win32 错误且未产生副本，但其中一个已经关闭原柄。原 R62 的 Job 查询复制没有使用该关闭选项。该证据用于核定将来由真实批准的观察者接收 W 句柄时，何时能安全释放原引用。 [原句柄关闭后的窄副本正例](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_PROCESS_REFERENCE_TRANSFER_AND_JOB_CLOSE.md)

## 1. 本机独立的两次比较

在同一普通验证进程（PID **45132**）中打开当前进程的只读等待／查询柄。复制目标上下文也只持该观察权限，没有复制上下文所需权限。两次均是当前进程自己的已知柄，没有打开其他进程；在复制调用后、不再打开新对象以前，用 `GetHandleInformation` 核定原柄状态。所有仍存的测试柄均已关闭。

| 对已知自身进程柄的复制选项 | 实际 API 返回 | 输出副本 | 紧接的原柄验证 |
|---|---|---|---|
| 选项 0，原柄不随复制关闭 | 失败，Win32 **5** | 无 | 原柄仍可查询 |
| 启用 `DUPLICATE_CLOSE_SOURCE` | 失败，Win32 **5** | 无 | 原柄已失效，查询返回 Win32 **6** |

这与 Windows 文档中源关闭选项的作用相符。仅凭失败返回和空的目标输出，不能推出原引用仍有效。两个选项测试均为本进程的独立组件验证；未接触正式 H/L/W、没有跨可信进程交付，也没有改任何实际权限。 [Windows DuplicateHandle 选项](https://learn.microsoft.com/en-us/windows/win32/api/handleapi/nf-handleapi-duplicatehandle)

## 2. 原 R62 查询复制的职责

冻结 `duplicate_query` 对实际源进程与已报告的 Job 柄请求一个查询副本，使用非继承、选项 **0**、目标访问 **0x4**。两条纯内存投影分别使该调用成功和失败。成功时原回调登记 Job 查询副本，失败时没有登记副本。冻结 `Native.call` 还会在复制返回失败时保留 `ownership_unknown`。此处没有改变原源码。 [原 Job 查询复制](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:968) · [原调用的未知标记](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:560)

这两个查询柄只用于正常范围的 O、I 归属和资源查询，且按原计划在 W 恢复前关闭。未来 W 的保留**进程观察柄**要用独立的权限、交付和生命周期证据，不能拿旧 Job 查询副本冒充。较早阶段没有见到 `CHILD_SUSPENDED` 也不能排除已经创建的 W。 [原查询柄的关闭点](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1185) · [W 创建后的原失败窗口](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_W_BIRTH_AND_JOB_ATTACHMENT_BOUNDARY.md)

## 3. 对正式交付证据的直接约束

若选择保留原引用到接收方确认的标准交付策略，正式资格需核定以下序列和失败结果：

1. **取得原对象。** 由合法创建方先记录实际出生与其真实进程柄。即使随后身份查询或 I 归属失败，该原引用的所有权与资源费用仍按实保留。
2. **创建独立的窄观察引用。** 真正获准的交付主体只为目标实际确认的角色取得范围受限、非继承的观察能力。复制操作在返回失败前后都要核查原引用状态。当前结果支持采用成功确认后另行释放原柄；启用无条件关闭源选项不能兑现这一保留前提。
3. **核接收方和副本。** 接收方核对同一个真实进程对象、角色、作用域、所获权限和可用状态。其确认与本案信任和失败证据相连，直到可释放唯一原引用。该区间内可能同时持有原、副两项，实际各自计入 R3。
4. **明确失效。** 如果发送方在生成副本或记录结果之间异常停止，仅凭无回证不能知道副本是否存在。关键是保留已占资源、可核句柄与实际错误，继续按既定不补跑、UNKNOWN 和停用权源处置。未核跨角色交付不能以后来重新打开 PID 代替。

这不改变现有 R62 的关停角色。正式 W 的观察引用可用于实际等待和峰值，应该按真实顺序关闭，不为它额外保留改变原末柄假设的 Job 查询柄。在使用前述机制的范围内，仍须独立绑定实际 H/L/P、接收方、读写权限、R3/R5/R8 和真实的退出证据。当前仅证明标准 API 在本案所需失败条件下的组件行为，没有提出新机制分离，也没有核成跨主体交付。 [进程、Job 柄的各自寿命](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_PROCESS_REFERENCE_TRANSFER_AND_JOB_CLOSE.md) · [正式计账顺序](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_JOB_ACCOUNTING_AND_PROCESS_EVIDENCE.md)

下一项是锁定真实创建方与允许接收方的源和授权，并把确切交付、确认及释放记录纳入完整实际审签范围。本轮未改源码、真实权限或运行目标。
