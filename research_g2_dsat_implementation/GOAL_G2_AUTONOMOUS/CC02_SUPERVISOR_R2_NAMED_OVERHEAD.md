# CC02 运行包盘点、控制读写与四流时槽的 R2 合账

此前的 3,094 次是 V3 一次运行包盘点的具名下界。补计安全描述符管理和同版 CPython 的目录枚举，完整成功盘点在本文列定的接口层为 **3,889–3,909 次**。再计十份前置控制读取和三帧回执的原格式写入与回读，列定小计为 **3,948–3,968 次**。在两阶段工作各 30 秒、同案最多一次 10 秒补收的 60 毫秒时槽预算中，只余 **185–205 次**给其余动作。 [原 3,094 次口径及 60 毫秒预留](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_INDEPENDENT_TERMINAL_AND_R2_ALLOCATION.md)

该合账假设同一次正式 Attempt 对所列 Win32 API、显式文件元数据操作及读写方法各计一次，目录枚举按底层 Find 接口计，不重复计一笔高层 `os.scandir`。涉及分配释放和 SID 的 API 也在此候选口径内逐次计。下面保留每个组成项，正式 R2 批准可据其实际分类重算。无缓冲 Python 文件方法与实际 CRT、内核或物理 I/O 的一对一关系仍待来源证明。当前没有给历史 V3 重新设置费用。 [R59 具名所有者和接口单位](D:/毕业设计/research_g2_dsat_implementation/2026-11-17_r59/R59_EIGHT_RESOURCE_COST_AND_APPROVAL.json:40)

## 盘点的剩余动作

1. **基本对象核验。** 现有准备记录包含 184 个运行包文件、10 个运行包目录、每物 4 条 ACE。前账中的 3,094 覆盖每物的 `lstat`、打开、关闭、四次身份和最终路径核验，以及 `GetSecurityInfo`、`GetSecurityDescriptorControl`、两次 ACL 计数、四次取 ACE；每文件另含一次正文读取。解释器文件关闭延至最终结清，在本文全案成功分支仍计一次。 [上轮逐项下界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_INDEPENDENT_TERMINAL_AND_R2_ALLOCATION.md) · [旧完整盘点](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RETAINED_PROFILE_SCOPED_WRITER_V3_EXECUTION_SOURCE.py.txt:314) · [准备对象实数](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_EARLY_PREPARATION_RESULT.json)
2. **SID 与释放。** 成功盘点的每物 `same_acl` 要求真实所有者 SID。它走一次 `ConvertSidToStringSidW`，一次释放返回字符串的 `LocalFree`，还在 `finally` 释放描述符一次。共增加 `3×194=582` 次。第一项与该项合计 **3,676**。代码中的获取、失败检查和释放成对纳入以下计费。 [原安全描述符核验](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RETAINED_PROFILE_SCOPED_WRITER_V3_EXECUTION_SOURCE.py.txt:220) · [原 SID 辅助源](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/QUALIFY_CC02_ISOLATION.py:126)
3. **目录枚举。** 10 个目录的预计直接子项数，按升序为 `1,1,2,2,2,4,5,8,46,122`，总计 193。对指定目录成功核得恰有 `n` 个非点号条目，CPython 3.12.14 的 Windows 实现用 `FindFirstFileW` 获得第一条，迭代器复用它，再按需调用 `FindNextFileW`，最多过滤 `.`、`..` 各一次。匹配的旧检查使用 `zip(range(n+1),entries)`，因此还会观察一次没有更多条目的返回，最后释放 Find 柄。接口调用为 `n+2` 至 `n+4`。若存在额外一个非点号条目，旧循环取到该项即验证失败，最迟在第 `n+1` 个非点号条目退出，仍受 `n+4` 上界约束。十次枚举的通过分支共 **213–233 次**。此处使用固定版本上游 C 源说明接口路径，尚未实证正式解释器二进制的同版来源及实际内核调用。 [初始 FindFirst](https://github.com/python/cpython/blob/v3.12.14/Modules/posixmodule.c#L14465) · [迭代及 FindClose](https://github.com/python/cpython/blob/v3.12.14/Modules/posixmodule.c#L14217) · [FindNext 的终结返回](https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-findnextfilew)

## 控制前缀及既有回执

| 计费项 | 列定次数 | 形状与边界 |
|---|---:|---|
| 一次完整包盘点 | 3,889–3,909 | 3,676 加 213–233 次目录枚举。 |
| 十项前置控制读 | 40 | 每项一次 `lstat`、打开、无缓冲读取、离开上下文关闭。其他真实权源不在这十项。 |
| 一份 V3 形状三帧回执 | 15 | 检查路径一次、文件打开和关闭各一次，每帧 `tell`、写入、`flush`、`fsync` 各一次。 |
| 回执独立全文读回 | 4 | 再付一个完整检查、打开、读取、关闭序列。 |
| 合计 | **3,948–3,968** | 成功记录的分项和。外侧包装空轮询、目录权限、进程、时钟、同步、失败和两个实际角色的其余来源仍单列。 |

V3 原三帧真正分别为意图、清理前结果及最终结果。本文的 15 次只覆盖这份文件的显式提交接口。正式 CC02 的 Grant、Commit、消耗、原文、读回和完整失败回证尚须进入实际账。旧读控制全文的字节数与上表调用次数分别收费。 [有界读取和帧写入](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RETAINED_PROFILE_SCOPED_WRITER_V3_EXECUTION_SOURCE.py.txt:48) · [十项控制来源与字节账](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SOURCE_CONTROL_READ_BUDGET.md) · [三帧源码和独立回读](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RETAINED_PROFILE_SCOPED_WRITER_V3_EXECUTION_SOURCE.py.txt:727)

## 时槽预算的具体裁决

| 时槽间隔 | 给其余动作的额度 | 加入 3,948–3,968 次后净余 |
|---:|---:|---:|
| 50 ms | 2,988 | 超 960–980 |
| 51 ms | 3,113 | 超 835–855 |
| 60 ms | 4,153 | 185–205 |
| 75 ms | 5,318 | 1,350–1,370 |
| 100 ms | 6,488 | 2,520–2,540 |

60 毫秒若还为独立的外层包装预留 V3 具名样本的 **332 次**逐字节请求，前述剩余范围即变为 **超 127–147 次**。本项针对外层包装读执行器回执，和 S 内四路读取是不同通道。332 是历史实数及候选保留量，未来执行器输出和正式收费位置另须冻结。另若同一 Attempt 的两阶段各复制一次旧完整运行包盘点，光该项至少 **7,778 次**，即使采用原表最宽的 100 毫秒样例，这个独立预留也至少超 **1,290 次**。两项均为对公开算式和指定预算保留的排除，尚未判实际正式运行必然超额。 [旧外层实际请求 331+1](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RETAINED_PROFILE_SCOPED_WRITER_V3_HOST_EXECUTION.json) · [原时槽公式](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_INDEPENDENT_TERMINAL_AND_R2_ALLOCATION.md)

下一项应在既有单一外层、两阶段串行的正式草案中，冻结运行包盘点是否只做一次、派生来源到两个阶段的连续保护，以及执行器回执是否需要独立外层轮询。随后用实际来源与失败责任核算总 R2。试验时槽节奏仍须同时满足批准的读取和 R8 终点要求。本轮只读取冻结源码、已有准备记录和公开接口，未创建派生源、发放 Grant 或执行正式两案。 [原两文件实施申请](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_EARLY_SUPERVISOR_AND_TWO_FILE_APPLICATION.md)
