# CC02 V15 冻结后迟到字节与收尾归属

## 可证伪的具体对照

固定输入为同一帧已提交的 stdout 23 字节、stderr 7 字节，各自仍有第二次实际异步读挂起。冻结后两个持有者再各写一字节，构造真实迟到完成。度量为独立原文前缀、已借用缓冲与截止时的 EOF 事实。允许原读取结束后再整段存储的强常规捕获方案，若以真实截止前缀为要求，就必须另外保存冻结时的确切范围，否则可能把这两个迟到字节算进去。现有 V15 分开已提交计数和未确认区，预测在两条借用仍成立时冻结，晚返不会改变已封存原文或当时 EOF。采用同样冻结语义的标准方案可达到这一点，本轮只直接检验当前代码。若迟到字节改变已提交范围、在借用期间能复用帧，或把等待结束当作原流 EOF，则否决该边界。 [现有 `Freeze` 与 `ReadCore`](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RUNNER_V15_NATIVE.cs.txt:891)

测试只调用已锁 V15 DLL 的数据方法，管道在同一公开进程内自建。保留原帧两路读取、冻结和渲染。负例以自建假回执字段隔离帧复用守卫。原病例、真实角色入口及凭据均不进入。

## 已证的真实迟到读取与待证的记录

编译后的 V15 在 23 字节 stdout 和 7 字节 stderr 提交后，两次再次读取均被实际观察为仍借用。冻结时禁止复用帧，即使传入人工造的全终态回执。冻结后各写一字节，实际迟到值只到了 stdout 未提交位置 23 和 stderr 暂存区位置零。两个读取原任务均真完成，已编码原文与完整摘要保持。冻结时和迟到返回后两路 EOF 均为 false，真正关闭两个原写端后，独立原读端才分别到 EOF。实际计量四次、40,960 字节。 [冻结借用原始回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RUNNER_V15_FROZEN_BORROW_ACTUAL_V1.json)

现行收尾 `finally` 以 `a/z.IsCompleted` 判读端归属，任一未结束均记统一 `PIPE_OWNERSHIP_UNKNOWN`。具体输入取相同已提交 23／7 字节、相同原角色末态，但只有 stdout 未结束或只有 stderr 未结束这两个位置。当前只持有旧记录的强常规审计者无法从完全相同的记载区分哪个原句柄待保管；若想补回事实，至少须在快照仍存活时重新取得原任务观察。一枚在同一快照生成的两位掩码可直接保留这个差异，无新增原生调用。最强常规逐通道标记也能保存同一事实。先用真实 V15 `JsonBytes` 核最坏元数据不超过原 320 字节；仅对存在未结束任务的分支附加掩码，成功和已结束分支的原字节不动。掩码只证明任务观察，实际读仍在进行、I/O 效应和物理 EOF 各自照原标准。 [当前合并状态](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RUNNER_V15_NATIVE.cs.txt:1220) · [当前相位记录](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_RUNNER_V15.ps1:113)

首次以任意 96 字符错误加掩码试过原 320 字节上限，真实触发 `RECORD_LENGTH`。逐项复算表明任意组合可到 325，不能任意添加。只有该快照为非零，现行代码必将理由设为 22 字符 `PIPE_OWNERSHIP_UNKNOWN`，后续关闭异常最多改成 19 字符 `CLEANUP_UNCONFIRMED`。这个实际可达域里的最宽值为 251 字节。掩码零保持已有最坏 308 字节。三种掩码的摘要均能区分，额外 17 字节，成功回证原样。允许在 V16 仅保存这个实际任务观察，并只在这两个可达理由和非零掩码同现时序列化。原 320 字节门、后续保管和准入条件保持。 [实际容量矩阵](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RUNNER_V16_PENDING_PHASE_CAPACITY_ACTUAL_V1.json)

## 候选接线与验证

| 候选 | 字节 | SHA-256 |
|---|---:|---|
| Native V16 源 | 72,998 | `eb78b46caef98b4787a1d48ac0c9f4a57b14e3b57e50fbadc444febd5e7ac255` |
| Native V16 DLL | 44,032 | `d66006e948214067f844314265af36749f1ead5fc3a7cad6233f3ed1fe323903` |
| Runner V16 | 23,335 | `27c01eee013405286933c8ba3ea9a7d1a3bc8dbc8b5b3e13b19622e02388b935` |
| Entry V9 | 17,785 | `68e7c3af04e9d53a92f228022ce39c3c21aa1a98af3f27e0c6b141f305fb37a1` |

Native 从原关闭决策已计算的两个 `unread` 得到 `PendingReads`，无新增原生观察。Runner 仅在非零时检查该字段和可达理由并保留。Runner AST、Native 与 Entry 联编均零诊断。只在隔离中验证原入口仍拒绝不完整联合证明。候选 Scope V7 路径未发布，未调用正常入口。 [Native 代码](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RUNNER_V16_NATIVE.cs.txt) · [Runner 记录](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_RUNNER_V16.ps1:114) · [Entry V9](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_SUPERVISOR_ENTRY_V9.cs)

从真实 Runner 提取序列化片段并用生成的 .NET `PhaseReceipt` 做七个数据对照，成功及无挂起两项逐字节等同 V15，三类挂起各保留约定掩码，两类非法组合均在序列化前拒绝。首版测试把 CLR null 经 PowerShell 字段赋值转成空串，兼容性结论仍相同；V2 以反射保留真正 null，完成形状精确对比为 **211→211**，原始两份记录各自保留。 [初次回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RUNNER_V16_PENDING_PHASE_SERIALIZER_ACTUAL_V1.json) · [已核 null 的回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RUNNER_V16_PENDING_PHASE_SERIALIZER_ACTUAL_V2.json)

Runner V16 源增长 283 个实测文本单元。若源仍驻留，先前已列 261,037 的同窗口径变成 **261,603／262,144 字节**，余 **541**。这是组合条件下的实测差量，完整 R3 仍待证；不把字段见证等同于真正关闭挂起 I/O、Runner 或其他角色。保护命令、原进程句柄继承、实际跨账户终结及无 Job 的提升宿主尚待。四阶段、凭据读取、生产发布和受保护写入均为零。 [前次条件同窗](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_SCOPE_ON_CAPTURE_LANE_V1.md) · [公开借用执行原文](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RUNNER_V15_FROZEN_BORROW_EXECUTED.ps1.txt)
