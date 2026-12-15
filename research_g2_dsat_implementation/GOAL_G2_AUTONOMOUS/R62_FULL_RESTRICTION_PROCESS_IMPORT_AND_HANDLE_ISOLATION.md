# R62 全限制角色的进程句柄表与冻结导入边界

**全限制令牌通过 C 盘文件权限检查后，仍不能直接复用冻结的进程导入路径。** 在本机由候选令牌推演的默认进程 DACL 上，该令牌既被拒绝 `PROCESS_DUP_HANDLE`，也不能通过冻结的 `0x101040` 导入请求。已实测的内存窄观察描述符则允许查询和等待，同时拒绝复制。若把复制位也授给同等受限角色，任何满足同一已核令牌条件的对等角色都会得到该位。此轮没有创建正式子进程、打开其他进程或复制真实句柄。 [原始回证与复现](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_R62_PROCESS_DEFAULT_HANDLE_TABLE_ACCESS.json) · [既有 C 盘候选](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_LIMITING_GROUP_STOCK_C_AND_APPROVAL_BOUNDARY.md)

## 实际对象、模型和访问范围

- 对当前普通诊断进程的**自行返回伪柄**调用 `GetSecurityInfo`，只读取得 owner、group、DACL。该对象提供一个实际 Windows 进程描述符对照，未向系统为它申请任何新的实际打开权限。
- 使用当前非提升普通主令牌，以及同一用户派生的全限制 `0x1 / S-1-5-32-544`、旧写受限 `0x9 / S-1-5-12` 两个令牌。限制列表真实回读且同一 TokenUser 校验通过。各令牌都只用作内存 `AccessCheck`，没有安装到运行线程。
- 使用 `CreatePrivateObjectSecurityEx`，不提供显式创建描述符或父对象，分别以三类主令牌推演新进程默认安全描述符。再加上两组显式的保护描述符，分别只允 `0x101000`、允 `0x101040`。被测 ACE 不含通用读／写／执行映射，测试中的通用映射只用于已定义的 `PROCESS_ALL_ACCESS`。证据涉及 DACL、所测权限及 owner，未据此认证真实进程的完整性级别、系统回调、权限升降、默认安全描述符的运行时合成或实际内核打开结果。 [微软默认进程描述符来自创建者主令牌](https://learn.microsoft.com/en-us/windows/win32/api/processthreadsapi/nf-processthreadsapi-createprocessw) · [微软进程对象权限](https://learn.microsoft.com/en-us/windows/win32/procthread/process-security-and-access-rights)

`0x101000` 为 `SYNCHRONIZE | PROCESS_QUERY_LIMITED_INFORMATION`。`0x101040` 在其上再加 `PROCESS_DUP_HANDLE`。原 R62 为 L_s 和 W_s 的 `import_process` 都硬编码后者，O/I 查询副本的实际复制源分别是 H_s 与 L_s。W_s 在冻结路径中未作为该复制源。 [原导入掩码](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:961) · [原观察范围和实际句柄](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_OBSERVER_HANDLE_RIGHTS_BOUNDARY.md)

## 结果与具名冲突

三个 `CreatePrivateObjectSecurityEx` 推演的默认 DACL 给出相同的检查结果。在实际当前诊断进程的只读对照上，下表列出的掩码结果也相同。

| 受检描述符 | 调用者 | 复制进程句柄表 `0x40` | 读对方内存 `0x10` | 窄观察 `0x101000` | 冻结导入 `0x101040` |
|---|---|---|---|---|---|
| 默认描述符模型 | 普通 | 允许 | 允许 | 允许 | 允许 |
| 默认描述符模型 | 全限制候选 | 拒绝 | 拒绝 | 拒绝 | 拒绝 |
| 默认描述符模型 | 旧写受限 | 允许 | 允许 | 允许 | 允许 |
| 显式窄观察模型 | 三种令牌各自 | 拒绝 | 拒绝 | 允许 | 拒绝 |
| 显式冻结导入模型 | 三种令牌各自 | 允许 | 拒绝 | 允许 | 允许 |

默认描述符模型中的普通令牌还允许 `WRITE_DAC`。全限制候选和旧写受限令牌在该位被拒绝。显式两组用只读控制的 OWNER RIGHTS 项，并分别给普通当前用户与候选限制 SID 所列的观察掩码。两组三类受检令牌的 `WRITE_DAC` 均拒绝。模型同时验证了额外的进程写内存、创建线程等位，完整布尔与实际授权值在原始回证里。

结论具有两个独立方向：

1. **默认路径的冻结导入不闭合。** 若未来 P 自身采用同一全限制候选，且由 `CreateProcessW` 在与推演相同的默认安全描述符下创建后继，旧以 PID 申请 `0x101040` 的导入没有相应描述符授权。这项冲突独立于固定 C 运行时权限检查，也不影响真实创建者返回的原生拥有句柄可能具有不同访问能力。后者的句柄权源与登录进程的外部按名权限分别验收。
2. **阶段前的文件封闭还需要进程级能力隔离。** 旧写受限令牌在这组默认描述符上对 `PROCESS_DUP_HANDLE` 的请求允许。即使另有对私有 Approval 路径的拒绝，也必须同时排除向已持有读能力的监督者、可信 P 或任何先过门角色取得不适当的进程句柄。全限制候选的默认模型在这一点有拒绝证据，但显式给相同主体 `0x101040` 以兼容旧导入，会重新开放被测能力。此次不以模型允许断言任何真实句柄已复制。 [微软 DuplicateHandle 的实际端点权限](https://learn.microsoft.com/en-us/windows/win32/api/handleapi/nf-handleapi-duplicatehandle)

正式接线需按实际方向处理。W_s 正常观察可以继续评审仅查询和等待的窄权；H_s、L_s 的 Job 查询复制须由可独立识别的实际拥有者和获准的父链完成。保留从真实创建返回的参考并按可信关系交付观察柄，比让所有同等角色都能按 PID 取得复制权更符合当前已核职责。任何运行时改变仍须经真实源审批，并对实际产生的过程描述符、所有权、前置读门和故障终止分开验收。 [原创建者向 P 提供可核观察的条件](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_W_CREATOR_TO_P_OBSERVATION_CONTRACT.md)

`R62_FULL_RESTRICTION_DEFAULT_PROCESS_IMPORT_DENIED_IN_MODEL`。新普通加载申请的任务仍只是检验固定单一普通子命令并核真实初次启动；该独立申请没有包含 R62 的后续进程导入或句柄表授权。本轮未改实际 ACL、源码、审批及原件。 [现有待决定的单次申请](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_FULL_RESTRICTION_LOADER_DIAGNOSTIC_REQUEST_V1.json)
