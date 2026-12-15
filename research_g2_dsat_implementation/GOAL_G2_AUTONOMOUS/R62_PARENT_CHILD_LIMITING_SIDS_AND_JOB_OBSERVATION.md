# R62 父子角色的限制 SID 差异与 Job 观察权限

本机 Windows 的内存权限对照显示，**同一非提升用户可给 P 与子角色不同的限制列表，从而在同一受保护的 H_s／L_s 进程描述符模型上区分查询等待与句柄复制。** 保留两项限制 SID 的 P 候选通过原 `0x101040` 导入条件，只有一项的子角色通过 `0x101000` 窄观察，复制被拒。该子角色再次以两项为输入派生，实际仍只返回一项，复制仍拒绝。冻结的 `CreateProcessW` 当前不会建立这样的不同主令牌。 [原始回证与复现](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_R62_ROLE_LIMITING_SET_DERIVATION.json) · [旧默认及同等令牌进程权限](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_FULL_RESTRICTION_PROCESS_IMPORT_AND_HANDLE_ISOLATION.md)

## 所测令牌

使用当前非提升的真实普通用户，`CreateRestrictedToken(0x1)` 仅生成内存比较令牌。通过 `GetTokenInformation` 逐次核回限制列表、同一用户 SID 与普通管理组的仅拒绝属性 `0x10`。没有提升、安装模拟身份或启动进程。

| 内存上下文 | 请求的限制列表 | 实际核回的限制列表 |
|---|---|---|
| 普通当前用户 | 无 | 无 |
| P 候选 | `S-1-5-32-544` 与 `S-1-5-12` | 两项均有 |
| 从 P 派生的子角色 | 只要 `S-1-5-32-544` | 只有该项 |
| 该子角色再次派生，输入原来的两项 | `S-1-5-32-544` 与 `S-1-5-12` | 仍只有 `S-1-5-32-544` |

这一组非空重派生符合微软关于已有限制列表取交集的文档。结论范围是所测派生关系，它不证明任何阶段获取其他令牌或实际受信进程柄的路径已被封闭。所有描述符、SID 指针和句柄在测试结束后释放。 [微软 CreateRestrictedToken](https://learn.microsoft.com/en-us/windows/win32/api/securitybaseapi/nf-securitybaseapi-createrestrictedtoken)

## 过程授权的具名对照

H_s／L_s 模型采用保护 DACL，既有普通用户拥有原导入的具体位宽、SYSTEM 负责其外层职责。管理组限制项仅给 `0x101000`；另一限制项 `S-1-5-12` 单独批准 `PROCESS_DUP_HANDLE=0x40`，二者均在 P 候选列表时可以满足该具名条件。所有者控制由模型中的 `OWNER RIGHTS` 限制。W_s 对照只有查询和等待，未包含复制。测试只对内存 SD 运行 `AccessCheck`。没有把描述符设置到已经存在的进程，也没有调用 Win32 句柄复制或取正式 Job。

| 受检操作 | 普通用户 | P 两项限制 SID | 子角色单项限制 SID | 子角色再请求两项 |
|---|---|---|---|---|
| H/L 模型的窄观察 `0x101000` | 允许 | 允许 | 允许 | 允许 |
| H/L 模型的复制 `0x40` | 允许 | 允许 | 拒绝 | 拒绝 |
| H/L 模型的原导入 `0x101040` | 允许 | 允许 | 拒绝 | 拒绝 |
| W 模型的窄观察 `0x101000` | 允许 | 允许 | 允许 | 允许 |
| W 模型的 `0x40` 和 `0x101040` | 拒绝 | 拒绝 | 拒绝 | 拒绝 |
| 私有 Approval 形状的 `FILE_READ_DATA` | 允许 | 拒绝 | 拒绝 | 拒绝 |

两类进程模型同时拒绝各受测令牌的 `WRITE_DAC / PROCESS_VM_READ`。对 H/L 的复制授权仍保留给普通同等用户在此描述符模型中的实际许可，不能从该表宣布只有唯一真实 P 可以按 PID 获取复制权。真正的外层可信身份、排除不适当的普通令牌及已有开柄、在途读取和权限收回仍须独立。旧写受限令牌也不能自动列为已隔离主体。 [Windows 进程权限](https://learn.microsoft.com/en-us/windows/win32/procthread/process-security-and-access-rights) · [冻结运行时导入和复制](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:961)

## 实际来源与预备输入的描述符兼容性

| 已核范围 | P 候选 | 从 P 派生的子角色 |
|---|---|---|
| 现有 C 盘普通加载清单，`FILE_READ_DATA / FILE_GENERIC_READ` | 144/144 | 144/144 |
| 清单里具名的映像，`FILE_EXECUTE / FILE_GENERIC_EXECUTE` | 33/33 | 33/33 |
| 现有清单的目录祖先，属性和遍历 | 26/26 | 26/26 |
| 固定驱动、实施准入及 R61 CC01 记录，正文权限位 | 3/3 | 3/3 |
| 两份已封存事前种子，正文权限位 | 0/2 | 0/2 |

目录及叶文件为真实 DACL 的只读检查。前后 `lstat` 元数据核对一致。未读 144 个目标正文、实施准入正文、历史批准内容或任一种子。该表只核描述符兼容，未正式加载、运行解释器或证明全过程闭包。固定读端现在仍需实际审批后绑定到对象和阶段。已有未执行的普通启动请求只覆盖单项限制 SID 的一名普通子进程，不能给两项 P 表示、嵌套出生或实际读能力交付自动发放作用域。 [先前具名 C 盘访问对照](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_LIMITING_GROUP_STOCK_C_AND_APPROVAL_BOUNDARY.md) · [现有独立普通加载请求](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_FULL_RESTRICTION_LOADER_DIAGNOSTIC_REQUEST_V1.json)

## 与冻结正式流程的差异

冻结 `CreateProcessW` 按调用进程而非线程模拟令牌启动子进程。若仍保持这条边而让 P 使用两项，不能从上述对照推断子角色只剩一项。正式采用前需在受审的创建、实际令牌和独立进程 ACL 上验证对应关系。H/L 的必要 Job 查询用到复制位，W 的原观测入口却同样请求了 `0x101040`，在本窄 W 描述符下拒绝。应把 W 的窄观察和 H/L 的向上交付当作不同源与角色责任审查。 [微软 CreateProcessW 的安全上下文](https://learn.microsoft.com/en-us/windows/win32/api/processthreadsapi/nf-processthreadsapi-createprocessw) · [原实际导入差异](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_OBSERVER_HANDLE_RIGHTS_BOUNDARY.md)

`R62_PARENT_CHILD_LIMITING_SET_HANDLE_DIRECTION_CANDIDATE`。内存证据给出一个可具体核验的方向分离。下一步依现有独立审批实测普通启动；正式嵌套仍须确定实际父子令牌、W 观察掩码、H/L 的 Job 能力及受保护 Approval 交付。当前工程源码、权限和批准记录保持原样，未运行目标或读取原件。
