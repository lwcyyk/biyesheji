# R56 H／L 与 SDK 的联合句柄准入

V237 的 ROOT 修复覆盖 ROOT 的具名创建点；H 与 L 各自的 `Native.make_job`、`Native.pipe` 和子进程创建仍只按本角色 Native 集合检查，未把同进程 SDK 持有量纳入调用前联合门。三文件隔离后继将共享 Protection 的同一把 `RLock` 接到 H/L 的 Job 和双柄管道创建，并在 H 创建 L、L 创建 W 前预检两槽。创建入口已到达后的异常保守标记 `ownership_unknown`；L 新增该字段并要求它为 false 才能报告清理确认。

H 的 `VALIDATOR_SHA` 已按生成后的 L/W 源码实际摘要重绑定。新链的工作区源码为：

| 角色 | 字节 | SHA-256 |
| --- | ---: | --- |
| ROOT | 55,248 | `dfba5020d9d4e34fbcc8170330e7147567b08313af736710b7948374ffc862fc` |
| H | 61,666 | `94007d9fec718319696d628b9103addec16ea608881c89c7cb731d9a54e63ee3` |
| L/W | 77,818 | `eb20d36b7d2fa129435cd8ceb74e1898beddd80bfaa153773258e14a820815a2` |

它们仍指向待资格的原运行目录，尚未发布或执行正式角色。与各自上一候选相比依次增长 775、82、397 字节；若一个具名账恰各完整读取一次且其余条件不变，正文请求增量为 1,254 字节。额外闭包、锁等待及错误路径的内存／时间和真实载入费用需另证。

## 组件回证

- H 和 L 各用真实 Windows 管道验证：联合已满时在 CreatePipe 前拒绝；联合恰有两槽时两柄登记；创建成功后注入首次登记异常时记录所有权 UNKNOWN。夹具原柄均确认关闭。
- 同一把锁下，H 和 L 各进行 SDK 文件打开与 Native 管道的两个线程对照。自然调度样本中 SDK 先取得一槽，Native 双槽被拒绝；另一个具名调度让 Native 在持锁时先创建并登记两柄，SDK 被拒绝。两个对照均未超过合成联合上限 10，远端预留 4 是替身。
- 子进程创建的额度拒绝、返回丢失、失败返回、登记异常及成功通过实际 AST 的内存投影；未在该组件发出 CreateProcessW。L 清理投影在所有权 UNKNOWN 时从旧的可确认改为不可确认。
- 21 个 Subject／Oracle／case 等节点、14／20 矩阵与 cap、H 的两个原准入函数 AST 保持一致。组件与投影各自原进程终态和双 EOF 已记录。

这些对照只覆盖具名接口和调度。H/L 真正 Job 与子进程出生、外部重复句柄、SDK 其他返回槽、锁内系统调用阻塞、完整失败保管及独立外层仍待实测；不能把局部上限提升为 R1–R8 全域证明。`RLock` 本身、SDK 库装载和隐式系统开销没有计零。H/L 新输出字段与全部证据需重新计入 2 MiB／32 MiB 合同。

正式 R56 14／20、原 28／54 与正式 Native 本轮未启动；正式 Native 已记录 0 次、剩余 1 次。V228 与 V234 历史 UNKNOWN 保留，未自动重跑。

- [三文件候选及摘要](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_HL_JOINT_ADMISSION_CANDIDATE_V1/source.json)
- [H/L 真实管道](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_HL_JOINT_ADMISSION_COMPONENT_V1/pipe.terminal.json)
- [并发自然顺序](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_HL_JOINT_ADMISSION_COMPONENT_V1/concurrent.terminal.json) · [Native 优先顺序](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_HL_JOINT_ADMISSION_COMPONENT_V1/native_first.terminal.json)
- [子进程与清理投影](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_HL_JOINT_ADMISSION_COMPONENT_V1/creation.terminal.json)
- [原 Oracle 与准入 AST 核验](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_HL_JOINT_ADMISSION_CANDIDATE_V1/static_acceptance.json)
