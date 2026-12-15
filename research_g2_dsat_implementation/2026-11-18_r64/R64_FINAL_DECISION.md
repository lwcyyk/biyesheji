# R64 CC02 Bootstrap 审签裁决

**已识别首选本地主体，Grant 暂不可签。** 当前阻塞为 PROTECTED_ROOT_AND_GRANT_AUTHORITY_UNVERIFIED。首选为当前实际 Windows 账户 小豆子\a1887，SID 为 S-1-5-21-3999791725-3004789629-844009965-1001。当前令牌、已启用的本机账户记录和主机名相符，PrincipalSource 为 MicrosoftAccount。本轮 PowerShell 映像及 SHA 已记录。未来保管进程、独立启动交接方及其实际权限仍待核。[身份与权限证据](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r64/R64_PROTECTED_STORAGE_MAPPING.json)

现有 D 盘为固定 NTFS 卷。研究根、R59 见证目录及 R63 交付目录均由该 SID 持有，DACL 保护标志均为 false，并继承了 Authenticated Users 的写入相关访问条目。三处目录均缺支持 CC02 排他封存的证据。所有者字段、Administrators 的通用 ACE 与当前命令可用性也无法证明谁可以独立授予本次用途。如果 P、Worker 与保管主体共用可写 SID，角色名无法在该 ACL 上形成写权限隔离。当前合格保护根、目录 File ID、授权人和实际运行输入对象均留空。

下表为候选合同权限矩阵。CONDITIONAL 表示后续明确批准、对象和身份核定后才适用，DENY 表示该角色的合同禁止。现有保护根未定，对应的运行期 OS 有效权限全部登记为 UNVERIFIED。

| 主体 | Policy 读取 | Approval 读取 | 原件写入 | Commit | Handoff | 原件恢复 | 删除 |
|---|---|---|---|---|---|---|---|
| 首选保管主体 | CONDITIONAL | CONDITIONAL | CONDITIONAL | CONDITIONAL | CONDITIONAL | CONDITIONAL | DENY |
| 独立启动交接方 | DENY | DENY | DENY | DENY | CONDITIONAL | DENY | DENY |
| P／已授权消费者 | CONDITIONAL | CONDITIONAL | DENY | DENY | CONDITIONAL | DENY | DENY |
| 研究审批人 | DENY | DENY | DENY | DENY | DENY | DENY | DENY |
| 核定恢复审计主体 | DENY | DENY | DENY | DENY | DENY | CONDITIONAL | DENY |
| 核定留存管理主体 | DENY | DENY | DENY | DENY | DENY | DENY | CONDITIONAL |

Approval 继续使用 R62 的原阶段门。Policy 读取、S 前置、JSON、资源及 bootstrap 额度门和执行声明均通过，且 Approval 参数具备后，仍须核验该 Attempt 的独立授权范围、来源和物理身份，才可读取 Approval 原件。早期 Policy 拒绝时保持 UNREAD。实际运行期 Approval 正文在本轮未读取。预 Writer 恢复责任仍由未来经核定的指定保管或恢复主体承担，只有实际可恢复的已提交引用才能取回原始字节。

复用 R63 的 Manifest、Commit、Handoff 及 Attempt 绑定合同。R64 草案绑定 R62 源和 CC01 Profile，当前 Attempt 与实际原件映射待核。草案和只读 ACL 快照属于研究交付，运行期增加的 M 为零。既有候选单份 Grant 的 1,066 字节已包含在 **3,969 字节**元数据界内，余量 **127 字节**。若再持久化一份同长运行期 Grant，M 达到 5,035 字节，超限 939 字节。依原候选布局，逻辑共存 **652,034 字节**仍在 **655,360 字节**规划包络内。实际授权书、身份映射或签章成为运行期元数据时须计入 M。全局 2 MiB 和 B—H 容量仍待证。[待核审签草案](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r64/R64_CC02_BOOTSTRAP_GRANT_DRAFT.md)

| 问题 | 裁决 |
|---|---|
| Q1 主体及身份 | 首选为已核本地账户 小豆子\a1887。保管角色与执行映像绑定尚待确认。 |
| Q2 谁可授予权限 | 研究者批准用途，目录的实际权限管理方提供授权依据与有效权限证明。当前管理方身份未绑定。 |
| Q3 实际保护根 | 尚无符合条件的已确认目录。已观察三处保留为历史或研究用途。 |
| Q4 Policy 读取权源 | 必须来自独立 Bootstrap 授权，且绑定确切对象和原来源门。当前无实际签发。 |
| Q5 Approval 读取时点 | 现有 P 前置门通过并核验同一 Attempt 的独立 Approval 读取权限、实际来源和身份之后。 |
| Q6 源码、Profile 与 Attempt | 前两项摘要已冻结。实际 Attempt、Run ID 和原件对象待绑定。 |
| Q7 预 Writer 恢复责任 | 未来已核定保管或恢复主体验证已提交绑定再恢复。当前无运行期可恢复引用。 |
| Q8 M 和 A 包络 | 现有候选布局满足局部边界，新增运行元数据为零，实际 Grant 落地字节仍待核。 |
| Q9 两种批准 | 研究者批准冻结值域及用途。实际权限管理方独立确认能授予的目录、主体与精确读写边界。 |
| Q10 批准后工程动作 | 正式批准及 OS 权限确认后，另行申请一次 R63 本地封存、提交与只读交接的最小接入和静态验收。当前未生成实施申请。 |

**当前唯一动作**是取得实际权限管理方确认的一个证据包，包含一个现有专用根的规范路径、卷和目录 File ID、可授予权限及 Worker 隔离证据，以及单一 Policy 对象和分阶段 Approval 映射。材料齐备后才开放冻结 Grant 的表决。目前决定为 UNDECIDED，审批事件数为零。[唯一后续请求](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r64/R64_NEXT_AUTHORIZATION_REQUEST.json)

已核对 3,128 项历史保护记录，包含 64 份历史最终锁和 5 项既有缺失状态。R62 驱动原字节保持。源码、ACL、保管根、归档和执行状态均保持冻结，19 项既有矩阵仍为 NOT_RUN，八类额度均为 null。
