# CC02 V2 单次复测实际裁决

## 结果

两项真实决定分别为“批准一次修正复测”和“确认本次复测目录职责”。它们绑定同一审签摘要 `a37bbd053d0a018270d24abd2db5144860ed5ace34e0c38167b97bc8e8a7ad3f` 的不同问题项。原冻结审批文书作为输入保持原字节。授权及实际用量在执行绑定源、内层意图和外层回证中登记。本次单次额度已消费。 [外层授权与实际启动](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RETAINED_PROFILE_SCOPED_WRITER_V2_HOST_EXECUTION.json) · [内层意图和终态](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RETAINED_PROFILE_SCOPED_WRITER_V2_RESULT.jsonl)

| 项目 | 实际结果 |
|---|---|
| 启动 | 外侧执行器启动一次，PID 43396。唯一 AppContainer 子进程 PID 34824，创建时刻 `134395260929516931`，恢复一次。 |
| 创建时 DACL 和受限访问 | 挂起态实际读回受保护 DACL、3 个 ACE、所有者及主组，与预期相合。实际受限令牌对该挂起子进程的六项请求均返回 Win32 5，含 `PROCESS_DUP_HANDLE`。验证线程已恢复原令牌并结束。 |
| 管道和退出 | 内层两路 EOF 均实际确认，退出 37。峰值 16 个明示宿主句柄，所有权关闭确认。外层独立确认执行器两路 EOF，外层错误为空，执行器因资格拒绝退出 1。 |
| 精确停止点 | 子进程已观察终止后，`collect` 依冻结程序再次调用 `process_fingerprint`，`QueryFullProcessImageNameW` 返回 Win32 31。实际状态 `CC02_SCOPED_WRITER_STOPPED`。 |
| 物理留存 | V2 新对象留在 staging。当前只读元数据核对卷和 File ID 与初建一致，现长 7 字节。published 不存在，实际样本正文读取、移动、删除均为零。V1 原 File ID 和零长度保持。 |
| 正式操作 | 正式 Grant、Attempt、Authority 对象、Policy/Approval 读取、目标 Job 和回归均无新增。 |

子 stdout 中的 `OWNED_FIXTURE_WRITE_COMPLETED_AND_CLOSED`、PID、7 字节长度和 SHA 字段，与批准的合成范围相符。该回证的核对和暂存对象元数据已完成。冻结程序在独立文件正文读回前止步，样本继续留证，未进一步读取、发布、删除或复测。 [真实退出后的读回门](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RETAINED_PROFILE_SCOPED_WRITER_V2_EXECUTION_SOURCE.py.txt:562)

## 原额度内的费用

按原批准列出的直接 I/O，内层控制读含活动锁 540,196、八份冻结正文 867,436、实际执行源 43,649、最终内层日志 5,368 及 11 个哨兵，合计 **1,456,660 字节**。加 runtime 10,234,341、内层管道实际请求 159，内层已列请求合计 **11,691,160**。暂存正文读取为零。使用原外侧读上界 **3,007,290**，包括本次实际外层流请求 326，得到保守上界 **14,698,450 字节**，低于批准的 15,571,124。源绑定、日志及外层回证实写分别为 43,649、5,368、1,613。计入最大 7 字节样本时，原合同直接载荷及证据写入为 **50,637 字节**，低于 196,615。全 Windows 自动加载、卷层和严格时间维持原证书边界。 [原冻结预算](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/HUMAN_APPROVAL_BUNDLE.json)

## 下一项终点身份责任

在挂起活体句柄上已取得真实映像和创建时刻，随后连续保管实际 `self.pi.process`。终止与退出码来自该柄，且两根管道已到 EOF。旧 `collect` 再次要求完整映像及时刻元组。helper 在调用 GetProcessTimes 之前就要求重新查询映像，因此此次到 Win32 31 后仍未观察同一时点的 GetProcessTimes 是否可用。这一次观察也不构成所有退出后映像查询均失败的结论。 [出生时真实身份](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RETAINED_PROFILE_SCOPED_WRITER_V2_SOURCE_DRAFT.py.txt:437) · [helper 真实调用顺序](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_EARLY_ARCHIVE_NAMESPACE_SOURCE_DRAFT.py.txt:261)

**同对象身份的充分条件。** 记一次真实 `CreateProcessW` 返回的进程对象柄为 (h)，冻结活体身份为 (I=(pid, creationTicks, imagePath))。若在首次通过活体核定后到末态观察为止，专用持有者始终保持 (h) 的所有权，无替换、无提前关闭或重新打开，而且真实 `WaitForSingleObject` 与 `GetExitCodeProcess` 都在该 (h) 上，则得到的终止归属于当时的同一个进程对象。此论证依赖 Windows 进程柄在关闭前始终指向原对象、包括对象已终止后的有效区间。数值 PID 自身不够。冻结 V2 将 `self.pi.process` 登记真实所有权，活体验证和退出查询都使用该柄，`finish` 的最后清理才关闭所有权项。当前证据满足对已完成的退出事实作同对象归属。 [实际拥有与活体核对](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RETAINED_PROFILE_SCOPED_WRITER_V2_SOURCE_DRAFT.py.txt:443) · [实际终止及最终关闭](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RETAINED_PROFILE_SCOPED_WRITER_V2_SOURCE_DRAFT.py.txt:633) · [Windows 进程句柄存续](https://learn.microsoft.com/en-us/windows/win32/procthread/process-handles-and-identifiers)

在未来待审合同中，同一 (h) 上取得成功的末态 `GetProcessTimes`、相同创建时刻和有效退出时刻，可作为保管证据的独立补强，观察与末态码按各 API 真实结果分别记。真正失败、无连续持有或存在句柄替换时，止于未知。首次验证过的映像路径仍保留为活体观察事实。该蕴涵只证明终态对象身份，无法替代全运行时装入 PE 证明；若合同要求真在退出后取得映像 API 的成功返回，这一条件也未被替代。不可据此回改本次 STOPPED。 [GetProcessTimes](https://learn.microsoft.com/en-us/windows/win32/api/processthreadsapi/nf-processthreadsapi-getprocesstimes)

下一项沿已核同对象条件构造精确待审终点规格，确定是否独立要求末态时间读取以及其真实拒绝和失败保留责任。新的规格、任何冻结代码修改、再次执行和对当前留存样本的额外操作分开控制。总体 G2 验收继续开放。
