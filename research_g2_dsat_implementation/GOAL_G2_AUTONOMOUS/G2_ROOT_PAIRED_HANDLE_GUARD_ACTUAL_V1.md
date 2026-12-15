# Root 双句柄调用前预留修复

当前 Root 的 `hold` 在取得句柄后登记并检查额度。独立组件先持有 64 个真实事件句柄，再按 Root 的顺序执行一次真实 `CreatePipe` 并登记两端：管道调用成功后，登记数和活体数均达到 **66**，随后记录 `DECLARED_HANDLE_PEAK` 和 UNKNOWN。66 个句柄的关闭返回均已确认。启用当前时钟／收尾守卫后，V2 对照结果相同。

这是人为构造的容量边界；它证明该局部调用顺序可能先取得两个超额句柄，尚未证明正式 Root 会在相同位置达到 64。64 个事件句柄属于夹具准备，不计作正式角色。

## 隔离修复和验证

在未发布 Root 候选中增加已有 Win32 工程语义的双句柄预留检查，并在 Root 的 `CreatePipe` 和 `CreateProcessW` 之前调用。检查将已登记活体句柄及尚未登记的继承槽合计，须至少留出两个位置；状态不明或空间不足时在相应调用前拒绝。

| 已登记／合成待登记 | 管道结果 | 结束时已登记活体 |
| --- | --- | ---: |
| 62／0 | 创建两端，达到 64；关闭返回均确认 | 0 |
| 63／0 | 调用前拒绝 | 0 |
| 64／0 | 调用前拒绝 | 0 |
| 60／3 | 调用前拒绝 | 0 |

四个组件进程均由原柄确认出生与退出，退出码 0，stdout/stderr 各自 EOF。实际管道边界已经运行；`CreateProcessW` 前的相同检查已静态接线，尚未在真实 S 创建中验证。失败返回槽、所有其他单句柄来源、完整峰值与未知保管仍需独立审计，因此不能把 66 当作全路径上界，也不能据此削减 Root 报告的 160 槽保守盒。

## 构建和绑定

Root 候选严格编译成功，240,640 字节，SHA-256 `9bc7fc6f97e0743b68d9a576c0c8e666b0ae8964e3bf66fd4dfd3a7c0c351a26`；缺参拒绝取得原柄终态和双 EOF。Entry 后继只将固定 Root 摘要改为该值，保留 V205 角色身份检查；发行构建 247,808 字节，SHA-256 `bd377bc263ce4c53956bc0d8ace318ba0629e91ccc66e6a25babedf0303dbc77`。Entry 准入／分配组件自检及发行入口拒绝对照通过。

两份发行候选的文件长度及映像范围与此前版本相同；若来源账中各有一次对应完整读取、其余条件不变，文件长度的算术增量为 0。新摘要、物理身份、保护发布、调用／失败成本和完整预算仍须重新绑定与证明。旧候选和历史回证保持原字节。

正式 Native 启动 0 次、剩余 1 次。发行者资格、真实受保护报告合入、2 MiB／32 MiB 及完整 R1–R8 继续待证；G2 未完成。

- [原顺序的 64→66 对照](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ROOT_HANDLE_CAP_OVERFLOW_COMPONENT_V1/terminal_v2.json)。
- [四项预留边界回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ROOT_PAIRED_HANDLE_GUARD_CANDIDATE_V1/guard.terminal.json)。
- [Root 候选源码](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ROOT_PAIRED_HANDLE_GUARD_CANDIDATE_V1/root_cap_candidate.c)，SHA-256 `4c63c5e58ae6141803f27377b4dc0a318e8d64f0fd2086a0b6ed5cdd7f6f16e8`。
- [Entry 重绑定与自检](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ENTRY_PAIR_GUARDED_ROOT_REBIND_CANDIDATE_V1/verify.terminal.json)。
