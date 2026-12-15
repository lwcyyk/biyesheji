# R56 ROOT／SDK 联合句柄准入

原 ROOT 后继的 `Bridge.hold` 把 SDK 活体、远端待登记槽和 Native 活体相加，但 `trusted_h.Native.own` 只核 Native 自身的句柄数。具名组件用 4 个真实 SDK 位置、2 个真实 Native 句柄、4 个合成远端预留及候选上限 10：旧路径实际创建第 7 个本地事件句柄后，联合计数达到 11，`Native.own` 仍接受。这是构造的容量反例，不能当作正式 ROOT 已经超额。

隔离后继给 ROOT 的 `CreateJobObjectW` 预检一槽，两个 `CreatePipe` 和 `CreateProcessW` 各预检两槽；检查、系统调用和句柄登记在同一 `RLock` 内。真实事件与管道组件得到：联合 10 时单槽调用前拒绝；联合 8 时真实管道两端放入后为 10；联合 9 时双槽调用前拒绝。所有夹具实际句柄关闭返回，组件原进程退出 0、stdout／stderr EOF。远端四槽由夹具模拟，未创建正式 Job 或 ROOT/H。

SDK 存在另一独立边界：真实 `CreateFileW` 已产生句柄后，`OwnedHandle` 才调用 `Bridge.hold`。在相同具名上限下，组件实际出现联合 11，SDK 将该句柄登记到 retained 并报 `HostUnknown`。后继进一步为既有 SDK 的 `open`、`token`、`linked_ordinary_token` 和 `pipe` 分别预留 1、1、3、2 槽，并覆盖 ROOT 自身 OpenProcess、原子目录 NtCreateFile、目录接收者 OpenProcess 与本地摘要句柄复制的具名调用。SDK 源码本身保持原字节。

以实际 SDK 方法和真实事件／文件的独立组件核对：联合 10 时 `open` 在 `CreateFileW` 前拒绝；联合 9 时实际打开一柄到 10，随后关闭；token、三槽 linked token 和双槽 pipe 的容量不足各在对应系统调用前拒绝。四个远端槽仍为合成输入，SDK 库装载与夹具自身开销未纳入正式预算。

原子目录状态进一步区分 `NOT_ISSUED`、`CALL_DISPATCHING`、明确失败返回与已接管。内存投影中，未发出且返回槽为空可清理；调用可能已发出而未返回、或失败返回仍带非零槽时保持 UNKNOWN。该对照没有发出真实 NtCreateFile。

## 候选与限制

最新 V2 ROOT 源码 **50,787 字节**，SHA-256 `51e0607f6b212a08c2676b96f4ffbf4dc65b4b89ddc8549bd83bcf9a1f099932`；相对 V234 ROOT 增长 1,917 字节。V233 恢复 UNKNOWN 和 V234 摘要接收守卫均保留。候选未发布，H/L 尚未与该摘要完成实际绑定。

这些检查覆盖列出的调用点，并依赖所有相关本地创建者使用同一锁及远端预留真实有效。其他 SDK 接口、H/L 自己的 Native 创建、外部重复句柄、系统隐式资源、API 已发出后返回槽不明、锁等待和异常保管仍须证明；新检查、闭包和源码读取也要计入同一 R1–R8 与 2 MiB／32 MiB 账。未新增明确的 Win32 调用来完成算术预检，但不能据此把锁、解释器或系统隐式费用计零。

历史 V234／V228 的 UNKNOWN 均保留，无自动重跑。R56 14／20、原 28／54 和正式 Native 本轮未启动；正式 Native 已记录 0 次、剩余 1 次。

- [V2 ROOT 候选](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_ROOT_JOINT_SDK_ADMISSION_CANDIDATE_V2/root_provider.py)
- [Native 真实句柄边界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_ROOT_JOINT_NATIVE_ADMISSION_COMPONENT_V1/outer.terminal.json)
- [SDK 调用后超额反例](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_ROOT_JOINT_NATIVE_ADMISSION_COMPONENT_V1/sdk_gap.terminal.json)
- [SDK 调用前门对照](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_ROOT_JOINT_SDK_ADMISSION_COMPONENT_V1/outer.terminal.json)
- [目录状态投影](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_ROOT_JOINT_SDK_ADMISSION_COMPONENT_V1/directory_state.terminal.json)
