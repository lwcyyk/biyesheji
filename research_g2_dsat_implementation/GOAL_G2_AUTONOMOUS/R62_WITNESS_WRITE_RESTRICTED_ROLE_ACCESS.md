# R62 Witness 的普通写者与写受限子角色权限对照

在本机 Windows 的纯内存 `AccessCheck` 中，找到了一个具名的访问分离。对同一用户 SID 派生出普通和写受限两种被检查令牌，使用含受控 `OWNER RIGHTS` 的保护描述符，普通令牌获得完整读写访问；写受限令牌被拒绝写正文、追加、删除、父目录删除子项及修改 DACL。两者均允许 `FILE_READ_DATA`。该结果可以为 Witness 写隔离提供候选证据，Approval 的阶段读权限仍需独立保护。 [机器回证与复现文本](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_R62_PROPOSED_WITNESS_ROLE_ACCESS.json) · [此前默认继承对照](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_DEFAULT_INHERITED_WITNESS_ACCESS.md)

## 实际模型与作用范围

从当前非提升进程取得真实主令牌，派生采用 `DISABLE_MAX_PRIVILEGE | WRITE_RESTRICTED`，即 0x9，并通过 `GetTokenInformation` 核同一真实用户 SID 和唯一限制 SID `S-1-5-12`。两种用于比较的模拟令牌只传给 `AccessCheck`。没有把任何替身令牌安装到线程、授予其他进程、创建账户、生成 ACL 文件或启动子进程。所有内存描述符及句柄释放。 [微软 CreateRestrictedToken](https://learn.microsoft.com/en-us/windows/win32/api/securitybaseapi/nf-securitybaseapi-createrestrictedtoken)

三个描述符均为保护 DACL。在同一当前用户为 owner 的内存模型中，以 SYSTEM 完全访问为控制条款，并给该普通用户 `0x0012019f`，即文件通用读写的合并具体位宽。没有给它显式的 `WRITE_DAC`、`WRITE_OWNER` 或 `DELETE`。比较如下：

1. 不添加任何 `OWNER RIGHTS` ACE，用于观察默认的隐含所有者权利。
2. 添加 `OWNER RIGHTS`，只授予 `READ_CONTROL`。官方规则说明，该 SID 所在 ACE 适用时，所有者隐含的 `READ_CONTROL / WRITE_DAC` 会被忽略。本候选仍通过显式读取授权保留 `READ_CONTROL`。
3. 在第 2 组上只增加一个对限制 SID 的通用文件写允许 ACE，用于查验写隔离依赖的前提。

这些 DACL 都只用于内存里的对象和权限位测试，没有当作已签发的最终 ACL 或已部署 NTFS 对象。 [微软 Owner Rights SID](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-security-identifiers) · [微软受限令牌和限制组](https://learn.microsoft.com/en-us/windows/win32/secauthz/restricted-tokens)

## Windows AccessCheck 的实际结果

| 要核对的能力 | 原隐含 owner 案例，普通／写受限 | OWNER RIGHTS 仅允许读控制，普通／写受限 | 再给限制 SID 通用写，普通／写受限 |
|---|---|---|---|
| `FILE_READ_DATA` | 允许／允许 | 允许／允许 | 允许／允许 |
| `FILE_WRITE_DATA` 或目录上的 `FILE_ADD_FILE` | 允许／拒绝 | 允许／拒绝 | 允许／允许 |
| `FILE_APPEND_DATA` 或目录上的 `FILE_ADD_SUBDIRECTORY` | 允许／拒绝 | 允许／拒绝 | 允许／允许 |
| `FILE_GENERIC_WRITE` | 允许／拒绝 | 允许／拒绝 | 允许／允许 |
| `WRITE_DAC` | 允许／拒绝 | 拒绝／拒绝 | 拒绝／拒绝 |
| `DELETE / FILE_DELETE_CHILD / WRITE_OWNER` | 均拒绝 | 均拒绝 | 均拒绝 |

两种上下文均有 `READ_CONTROL`。第 2 组普通令牌获得完整 `0x0012019f`，故以该模板审批真实文件时，仍有为原 `GENERIC_WRITE` 同步合同取证的权限形状。第 3 组清楚表明，若在同一对象上也向限制 SID 授写，写受限角色这个区分就会消失。第 2 组普通 P 自己也无法凭 owner 身份修改这份 DACL。这要求在真实实施时有独立、明确授权的安全描述符设置者和失败清理方。不能从表中假定当前普通操作员拥有 SYSTEM 的资格。 [此前的同步前置](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_WITNESS_APPEND_ONLY_AND_SYNC_CONTRACT.md)

## 正式路径仍须核的影响

- **唯一写入责任。** 同普通用户、无写限制的其他进程，在上述描述符中仍可能获得与 P 相同的访问。正式 Witness 保全还要用真实保护根或独立写身份、内核分享围栏与已核端点，排除这部分额外写者。首次建立、父链删除、所有者改权、已有映射和从进程取得可写别名也必须分别核。内存 DACL 的通过不证明生成了这一实际对象。
- **真正子角色的主令牌。** 冻结 `CreateProcessW` 并不分别选择 H_s/L_s/W_s 的另一个主令牌。正式要使用上述写受限角色，须经已有源和实际权限决定，验证每个角色出生所用主令牌、加载、Job、控制管道、文件读和尾部。当前旧写受限初始化仍有 `0xc0000142` 的独立候选证据，普通加载诊断尚待真实决定。不能因此把三个正式角色登记为已有隔离。 [冻结创建与句柄列表](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:803) · [已冻结、未运行的普通加载诊断](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_ORDINARY_LOADER_DIAGNOSTIC_REQUEST_V1.json)
- **分阶段 Approval。** 上面两个令牌均能读模板。其用途限于 Witness，不能套给 Policy、Approval 或含 Approval 原文 Hex 的其它文件。它们仍须以独立受控访问、真实读句柄和阶段门绑定到相应 Attempt。测试所有对象均为内存安全描述符，实际输入字节与真实权限保持原样。 [真实阶段边界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FORMAL_INPUT_AND_STAGE_BOUNDARY.md)

`R62_WITNESS_WRITE_RESTRICTED_PROTECTED_DACL_MODEL_SEPARATES_WRITE_ONLY`。本轮取得一个可复核的候选权限分配及其错误配置对照。下一项是按现有审签确定实际 P 写者和角色令牌，先验证已冻结的普通加载条件，再决定是否采纳同一描述符形状到有实际创建与保护证据的独立输出根。本轮未改工程或正式 ACL、未打开正式原件、未执行任何目标。 [当前授权范围](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/HUMAN_APPROVAL_BUNDLE_CURRENT_V1.json)
