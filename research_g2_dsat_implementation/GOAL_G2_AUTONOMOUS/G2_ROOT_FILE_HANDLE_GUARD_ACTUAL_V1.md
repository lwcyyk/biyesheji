# Root 文件句柄调用前预留

继双句柄检查后，对 V215 Root 的实际 `open_file` 做容量对照：夹具持有 64 个真实事件句柄时，只读打开历史保护报告成功，随后登记数达到 **65** 并报告 `DECLARED_HANDLE_PEAK`。报告正文未读取，65 个已登记句柄的关闭返回均得到确认。64 个事件是人为准备，正式路径在该位置达到满额的可达性仍待证。

在新隔离候选中，`open_file` 在发出 `CreateFileW` 前检查已登记活体和待登记槽；没有空位时拒绝，并在报告快照前复用既有拒绝记录写入操作号及原因。额度内若已有 UNKNOWN，函数仍可进入收尾读取，继续保留取证机会；UNKNOWN 本身不会被清除。

| 已登记／合成待登记 | 场景 | 结果 |
| --- | --- | --- |
| 63／0 | 工作段 | 文件打开并登记，达到 64 |
| 64／0 | 工作段 | 调用前拒绝；记录一次 `O_OPEN`、原因 3 |
| 62／2 | 工作段 | 调用前拒绝；两个待登记槽未被忽略 |
| 63／0 | 收尾段，已有 UNKNOWN | 文件仍可打开；UNKNOWN 保持 |

四个组件进程均退出 0，原柄终态和双路 EOF 已确认，所有已登记句柄关闭返回均确认。试验使用既有历史保护文件作只读打开对象，没有读取正文或改变文件权限。

## 候选与边界

Root 后继保留 V215 的管道／进程双句柄守卫；核心文件新增文件句柄预留。Root 严格编译为 240,640 字节，SHA-256 `482de72a291ce91cb93db7aad0acbba11ead1d7572a2603f3ab3355ccbfd65d0`，缺参拒绝通过。Entry 后继重绑该摘要并保留角色身份检查；发行构建 247,808 字节，SHA-256 `cf35417fbd82a2759ce3a584fbe6c2cfb27e82402914d16cfa60ba9302a02d66`，原准入／分配自检通过。两份候选均未发布。

本次覆盖 `open_file` 的一次新柄；令牌、映射、复制句柄及异常返回槽等其它入口尚未完成全路径审计。关闭失败、快照后拒绝回证及完整真实收尾仍须独立验证，160 槽报告保守盒继续保留。新 Root／Entry 文件长度与上一候选一致，但新的摘要、物理身份及完整资源账须重新绑定。

正式 Native 启动 0 次、剩余 1 次；G2 未完成。

- [旧候选 64→65 实测](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ROOT_FILE_HANDLE_CAP_COMPONENT_V1/terminal.json)。
- [四个文件预留边界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ROOT_FILE_HANDLE_GUARD_CANDIDATE_V1/guard.terminal.json)。
- [核心修复源码](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ROOT_FILE_HANDLE_GUARD_CANDIDATE_V1/core_trace_guard_diagnostic.c)，SHA-256 `e82257cff1b2d5b8fed6b50621f9e256432a2e0ef42b034775a2844cc5406f4c`。
- [Entry 重绑定自检](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ENTRY_FILE_GUARDED_ROOT_REBIND_CANDIDATE_V1/verify.terminal.json)。
