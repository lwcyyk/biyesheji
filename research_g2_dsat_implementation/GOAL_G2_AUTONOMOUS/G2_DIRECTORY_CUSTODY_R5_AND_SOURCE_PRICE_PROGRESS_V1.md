## Material Passport

- Origin Skill: academic-research-suite / experiment-agent
- Origin Mode: run + evidence analysis
- Origin Date: 2026-11-28 Asia/Shanghai
- Verification Status: ANALYZED；完整 G2 继续 INCOMPLETE
- Version Label: directory_custody_r5_source_price_v1

## 实际目录交接

`R56_DIRECTORY_HANDOFF_COMPONENT_V1/ACTUAL_V1.json` 为 PASS。普通同账户固定夹具中，双方核对接收进程 PID、出生时间与映像，接收者查询同一 File ID 及实际只读权限 `0x120081`。发送者关闭原柄后，接收者副本仍独立保持 Win32 32 的删除权限打开拒绝。接收者退出 0，stdout 1,710 字节、stderr 0 字节，两个 EOF 完整，双方跟踪柄归零。

这项结果支持具名目录原柄的跨进程保管。管理员 ROOT 的正式角色、完整 G4 与全域资源资格继续分别待核。

## R5 的三项实际对照

| 对照 | 结果 | 证明范围 |
|---|---|---|
| 普通令牌设置 Job 工作集 | Win32 1314；子进程 0；已知柄归零 | 缺少本次请求所需资格，原失败保留 |
| 进程级硬最大工作集 | 恢复前 16 MiB、flags=6；子进程自行请求后读回 32 MiB | 进程级配置可以被后续请求改变 |
| 提升令牌＋临时本进程权限＋Job 工作集 | 设置及 144 字节回读成功，子进程出生时已属私有 Job，恢复前 16 MiB、flags=6 | 子进程抬高请求返回成功，真实读回仍为 16 MiB，须按实际配置验收 |

原始记录分别为 `R5_HARD_WORKING_SET_COMPONENT_V1/ACTUAL_V1.json`、`R5_PROCESS_ONLY_CONTROL_V1/ACTUAL_V1.json`、`R5_ELEVATED_JOB_WORKING_SET_CONTROL_V1/ACTUAL_V1.json`。

提升入口回证 `R5_ELEVATED_JOB_WORKING_SET_ENTRY_ACTUAL_V1.json` 保留原进程句柄，PID 47028、创建 FILETIME 十进制字符串 `134402801011965817` 与内层相符，退出 0。实际映像为系统 Python314，主令牌、用户 SID 尾段 1001、Elevation=1、位于工具 Job 中。该接口对照允许这个环境，未迁移旧 CC02 的 job-free 资格。

目标权限为本进程令牌中的 `SeIncreaseBasePriorityPrivilege`，原属性 0，临时启用及还原调用均返回成功。系统策略、账户和服务改变为 0，凭据读取为 0。本机 UAC 值仅作只读确认；实际提升复用已有配置，未改动这些设置。

## 当前工作集和生命周期峰值

| 对照 | 配置上限 | 触页后当前 WS | 触页后报告峰值 | 峰值相对配置 |
|---|---:|---:|---:|---:|
| 进程级设置 | 16,777,216 | 16,715,776 | 16,781,312 | +4,096 |
| 提升 Job 工作集 | 16,777,216 | 16,756,736 | 16,785,408 | +8,192 |

两例均触页固定 33,554,432 字节，上表采样位于子进程抬高请求之前。终结后的同柄生命周期峰值分别为 17,063,936 和 16,785,408；前者后续已获准抬高到 32 MiB。

这些观察反驳了“配置值直接等同于报告生命周期峰值精确上界”的代换。单次两页差额也不能形成通用松弛上界。完整 R5 继续区分配置、实际改限约束、出生区间、生命周期峰值、提交和全角色聚合，完整资格保持 UNKNOWN。

官方接口语义来源：

- https://learn.microsoft.com/en-us/windows/win32/api/memoryapi/nf-memoryapi-setprocessworkingsetsizeex
- https://learn.microsoft.com/en-us/windows/win32/api/memoryapi/nf-memoryapi-getprocessworkingsetsizeex
- https://learn.microsoft.com/en-us/windows/win32/api/winnt/ns-winnt-jobobject_basic_limit_information

## 来源容量差额

H runtime＋完整原 SDK 的只读观察使用标准 `_sha2` 绑定、`-B` 和受保护空 pycache 前缀。29 个映像的实际文件长度合计 32,831,840 字节，73 项非 PE 来源的正文与哨兵为 2,172,819 字节；映像各加一个哨兵后，条件小计 **35,004,688 字节**。

若由同一 32 MiB 账支付这些文件各一次正文，预算证明缺口为 **1,450,256 字节**，其余控制和收尾另计。本次仅查询映像元数据，完整 PE 正文未读取，实际超限状态维持 UNKNOWN。

首个收集包装在 WindowsPath 文本转换处中断，未导出的元数据调用账保持 UNKNOWN，失败记录保留；修正转换后另存 `R56_RUNTIME_SDK_SHA2_SOURCE_PRICE_ACTUAL_V2.json`。

该价格属于完整 ctypes/SDK 的 H 条件档案。现有 R62 直接 ABI 的条件前缀与余量保留原范围。`G2_PLATFORM_ABI_EXTENSION_SCOPE_V1.json` 固定了直接 ABI 后继的两份目标源及原24＋新增17项接口；源码和二进制实际摘要保持待定，实施尚未开始。

## 本轮保存状态与停点

本轮正式 Native、R56 14/20、原28/54运行均为 0。原 Native 八项默认批准值维持 null，三份 R56 草稿和历史基线保留原字节。

自动审批审查拒绝了“生成本报告并追加 GOAL_STATE/SOURCE_LOCK”的组合 shell 命令，仅返回 `blocked by policy`，未给出更具体原因。该命令未启动。本报告随后通过内容文件编辑单独保存，GOAL_STATE 和 SOURCE_LOCK 的本轮追加尚未完成；前述实际原始回证已确认落盘。该停点不影响既有 CC02 两案结果。

下一项先复核保存状态与账本同步边界，再推进已授权的最小平台接口与来源闭合。R5 仍按实测口径列出缺项，完整目标保持 INCOMPLETE。

统计推断：本轮为具名确定性接口对照，统计假设检验及 11 类统计谬误扫描均为 N/A。权限组合、OS 环境和单次观测范围已明确，未外推通用峰值松弛或全部故障轨迹。
