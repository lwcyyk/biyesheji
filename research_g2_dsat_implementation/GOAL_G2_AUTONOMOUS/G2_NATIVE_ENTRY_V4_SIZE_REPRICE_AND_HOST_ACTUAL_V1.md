# V4 缩减构建、R2 差额与宿主原柄复核

在同一份 V4 源码和同一 MSVC 工具链上核对体积选项。严格编译中，`/O1` 产物最小，为 236,032 字节，较冻结的 `/O2` 小 24,576 字节。PE 输出仍含 ASLR、高熵地址、NX、CFG 和 CET 标记，直接依赖仍为 KERNEL32、ADVAPI32 和 ntdll。

| 构建选项 | 实际产物字节 |
| --- | ---: |
| `/O2` 冻结基线 | 260,608 |
| `/O1` | 236,032 |
| `/O1 /GL` 与 `/LTCG` | 237,056 |
| `/O1 /Ob1` | 236,544 |
| `/O1 /Ob0` | 236,544 |

`/O1` 的计划自检、分配自检及未受保护映像拒绝，与冻结基线结果一致。用固定原进程观察该产物，8 个系统 DLL 的路径、卷／File ID、长度及 SHA-256 与 V111 相同。原进程退出码 2，完整回读 stdout 和 stderr 后核到双路 EOF。观察器正文请求降至 11,504,851 字节，恰少 24,576 字节。实际正式保护宿主的自然加载仍待验收。

| 条件 R2 归因 | 字节 |
| --- | ---: |
| V111 小计，含 `kernel.appcore.dll` 本体及 EOF | 33,576,934 |
| 缩减一次入口正文读 | −24,576 |
| 压缩后已列条件小计 | 33,552,358 |
| 分配保护计划读取之前的余量 | 2,074 |
| 仅计算 V4 必要字段的保护计划最短正文及 EOF | 至少 2,366 |
| 若保护计划读取仍独立未计，最小剩余缺口 | 292 |

计划下界用最短槽名、最小字段宽度和紧凑 JSON 推导，其中若干数字以比正式值更短的宽度代入。只记录字节数。入口最早加载、正式传输和失败收尾仍待计费。上述条件数值尚未写入正式分配，正式实际超额仍为 UNKNOWN。

独立只读原柄核验确认 PID 14132 的出生 FILETIME 为 `134401493420937842`，映像为系统 Windows PowerShell，主令牌已提升，确认时仍存活且位于 Job 外。控制目录、输入目录和 V4 保护映像尚未建立。V6 模板仍为未批准状态，真实 Grant 尚未签发。这份瞬时身份回证可用于下一轮宿主绑定，正式派发时仍须核对同一活体及源保管。

本轮选择 `/O1` 作为后续候选，复用此前的原产物作为历史基线。正式 Native、原 R56 和原 28／54 启动均为 0，Native 余 1 次。G2 保持 active。

- [较小产物与摘要](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_NATIVE_ENTRY_V4_SIZE_OPT_BUILD_V1/build.json)
- [原进程与加载回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_NATIVE_ENTRY_V4_SIZE_OPT_LOAD_CENSUS_BUILD_V1/acceptance.json)
- [条件预算记录](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_NATIVE_ENTRY_V4_SIZE_OPT_BUILD_V1/r2-conditional-reprice.json)
- [实际宿主只读回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_NATIVE_ENTRY_V4_HOST_READONLY_ACTUAL_V1.json)
