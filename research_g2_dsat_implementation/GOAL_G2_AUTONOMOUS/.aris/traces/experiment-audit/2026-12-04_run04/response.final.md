**增量结论：V4 准备态可派发；未发现新增具体阻断。** 审查为只读、same-family / provisional，运行资格仍待唯一候选回证。

- **外层窗口已扩展。** `run_from_existing_console_v2.ps1:117,130,134` 使用 600 轮、每次最多 200 ms、120 秒观察上限，覆盖 Python 共享 90 秒窗口的名义时长。轮数和时间均为上限，成功仍要求实际原柄终态及双 EOF。
- **外部字节校验边界明确。** wrapper 摘要继续作为关联字段；`SCOPE_V4.md:3` 明确要求派发端校验完整字节长度/SHA，再严格 UTF-8 解码执行同一内容。管理源码与输入摘要已正确更新。
- **峰值口径准确。** 管理源码 `:229–234` 和驱动 `:195–200` 分别通过仍持有的完整原柄读取观察者、发行者。SDK `:855–861` 返回的实际字段对应 **PeakWorkingSetSize、PeakPagefileUsage**；V4 将后者明确命名为 `peak_pagefile_usage`。读取失败记 UNKNOWN，代码及 scope 均保留硬 R5 执行开放项。
- **收尾修复保持。** 相对 V3，阶段切换、受保护函数体调用及等待裁剪没有退化。`tail_deadline.controls.actual.json:4–6` 仅证明实际 SDK 预算时钟分支；`:13–26` 的 26,000 ms、1,000 ms 和第 86 秒拒绝来自显式标注的等待模型，分类准确。
- **封存匹配。** 两份 manifest 中全部源码、输入、wrapper、interop 引用的长度与 SHA 均匹配；输入相对 V3 仅更新驱动引用。检查时候选目录、外层 intent、新 protected witness 均尚未存在。

剩余运行义务：实际记录私有观察者与发行者的原柄出生/令牌/Job/来源核对，管理 ACK 和两次精确控制读取，Entry 从未恢复及 exit 92，发行者 exit 2，观察者与管理宿主成功退出、真实双 EOF、最终关闭、stdout/result 完整关联，以及新 protected witness 的写入与关闭回证。峰值 UNKNOWN 应原样保留。完整 G4、各主体 R1–R8、正式 Native 与正式回归继续开放。
