# CC02 排他 Commit 的普通令牌与受限身份边界

**从当前账户派生受限令牌，可以收窄 Worker 的权限，无法单凭增加限制 SID 给派生提交者取得普通基线没有的 Commit 创建权。** 在同一个对象、安全描述符与普通 SID 授权组件下，Windows 的两次访问检查都要允许请求。AppContainer 官方合同也将其包／能力 SID 与传统用户／组 SID 的许可取交集。这个结论约束的是同账户、同授权组件、仅靠 DACL 和限制 SID 的方案。不同基础身份、独立写入能力和已经存在的真实句柄需要分别按照其权源核定。 [Windows 受限令牌规则](https://learn.microsoft.com/en-us/windows/win32/secauthz/restricted-tokens) · [AppContainer 双主体权限](https://learn.microsoft.com/en-us/windows/win32/secauthz/implementing-an-appcontainer)

## 现场与四组内存判定

在当前实际普通进程中复制同权限的查询令牌，并从相同主令牌派生一份只有一个限制 SID `S-1-5-12` 的普通受限令牌。它仅用于内存 `AccessCheck`，没有安装到任何进程或线程。对真实 Archive/authority 以两种令牌分别核 12 个访问位。它的卷及 File ID 前后与旧角色审签一致。

- 当前普通令牌 **12/12 允许**，包括 `FILE_ADD_FILE`、`FILE_DELETE_CHILD` 和 `WRITE_DAC`。
- 本次派生令牌 **0/12 允许**，包括新增文件和读属性在内均被拒。它与历史已启动的 AppContainer 是不同的实际访问进程。本次没有新的 AppContainer 运行。历史受限角色对相同目录的实际拒绝仍由既有证据单独支撑。 [实际同物描述符和令牌](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_COMMIT_TOKEN_BOUNDARY_READBACK.json) · [历史 AppContainer 拒绝](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_ONE_SHOT_SLOT_CUSTODY_AFTER_RESTART.md)

在四个仅内存构造、保留相同所有者和读控制的描述符中，分别改变普通 SID 和限制 SID 是否有 `FILE_ADD_FILE`。每个描述符按两个真实令牌核 12 个位，分支共 96 项，加上实际目录两次判定合计 **120 项**。

| 普通基线授予新建 | 限制 SID 授予新建 | 普通令牌 | 派生受限令牌 |
|---|---|---|---|
| 否 | 否 | 拒绝 | 拒绝 |
| 否 | 是 | 拒绝 | 拒绝 |
| 是 | 否 | 允许 | 拒绝 |
| 是 | 是 | 允许 | 允许 |

由交集条件，期望的「普通基线拒绝，派生提交者允许」在这个授权模型中无解。给拟议提交者和 Worker 分配不同限制 SID 可以在受限角色之间分权；普通基线仍能行使其第一轮已有的权利。该权限结论并不依赖对象是否是现有 `authority`，只依赖上述同一基础授权组件和两轮规则。 [CreateRestrictedToken 规则](https://learn.microsoft.com/en-us/windows/win32/api/securitybaseapi/nf-securitybaseapi-createrestrictedtoken) · [完整四组原件](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_COMMIT_TOKEN_BOUNDARY_READBACK.json)

## 对真实 Commit 路线的影响

前一轮的充分条件要求，经过实际见证的合格提交者拥有排他写入有效 Commit 的权源，并且只能在实际发布、对象回读和持久化确认之后提交。原 `CREATE_NEW` 可排除在同一个名称上覆盖既有槽，当前 ACL 仍可以允许不同进程竞争首次创建。只看槽的存在、文件名、相同摘要或派生角色 SID 无法区分真实创建主体。若排他权限需要排除同普通账户的其他进程，单独派生上述受限身份无法提供所需的唯一权源。 [原发布者不可区分反例与既有 Commit 条件](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_PUBLICATION_WITNESS_COMMIT_BINDING.md)

后继正式合同需明确下列两条中实际采用的责任，保留其他安全要求。

1. 若普通所有者的全部实际写入主体都在明确批准的受信发布范围内，要核真实进程来源、访问能力及其与不受信 Worker 的有效分离。然后再验证只有合格操作流程能提交有效 C。
2. 若相同普通账户可有未获准的写入进程，须取得能独立核验的提交能力或主体，例如额外独立身份控制下的真正排他槽，或正式采纳的独立认证边界。身份字符串、相同账户级存储权限和无来源的摘要均不能承担这项保证。改用认证边界还须单独核来源、完整性、防回滚、可用性和 4,096 字节的实际费用。

**下一项**仍是通过已有审签绑定真实目录角色，并明确正式威胁模型中的普通所有者写入主体。受限 AppContainer 的历史证据可用于 Worker 隔离，正式提交者的真实认证及跨重启槽保护还需同案验证。本轮未创建、不写入 Commit、未开正文或写权限、未改变任何 ACL、未发放 Grant 或运行工程目标。 [实际角色审签](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FORMAL_ROLE_BINDING_REQUEST_V1.md)
