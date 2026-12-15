# CC02 运行包实际 ACL 与跨阶段保护裁决

**现有 ACL 无法在同一普通账户范围内证明盘点后的版本连续性。** 用当前实际令牌的同权副本做 Windows `AccessCheck`，184 个运行包文件均允许写正文、追加、删除及 `WRITE_DAC`，10 个运行包目录均允许创建、删除子项及 `WRITE_DAC`。本轮检查了实际安全描述符，访问检查不调用实际写打开，也不判定分享行为或已有映射。 [逐物原始回证与复现命令](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SOURCE_PACKAGE_AUTHORIZATION_READBACK.json) · [AccessCheck 合同](https://learn.microsoft.com/en-us/windows/win32/api/securitybaseapi/nf-securitybaseapi-accesscheck)

| 检查对象 | 实际描述符结果 | 对一次盘点的作用 |
|---|---|---|
| 184 个包文件 | 全部允许写正文、追加、删除、修改 DACL、修改所有者。 | 即使初次盘点通过，仍需连续保护与实际加载证明。 |
| 10 个包目录 | 全部允许创建文件及目录、删除子项、删除自身、修改 DACL 与所有者。 | 名字与对象的权限和版本要共同保护。 |
| 5 个祖先 | 包的直接父目录也允许 `FILE_DELETE_CHILD`；其余 4 个祖先在该位被拒。5 个祖先的描述符均授予 `DELETE`，其中 4 个授予 `WRITE_DAC`。 | Windows 的删除、改名可由对象的 `DELETE` 或父目录 `FILE_DELETE_CHILD` 授予。仅改运行包根 ACL 仍留直接父目录权限。卷根等特殊对象另有真实文件系统约束。 |

实际取得 199 个对象的安全描述符，共做 2,204 项位级判断。对象由冻结准备清单和 5 个已核祖先给定。逐物读取不构成全树原子快照。本轮的父子权限结论有官方规则及旧受控 NTFS 对照支持。 [Windows 删除及改名规则](https://learn.microsoft.com/en-us/windows/win32/api/winbase/nf-winbase-movefileexw) · [既有父目录试验](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_CC02_NTFS_RETENTION_ACCESS_BOUNDARY.json)

## 只读发布权限的对照

两份只在内存中建立的描述符均给 SYSTEM 完全控制，给当前普通所有者显式读取／执行。二者只有第二份包含 `OWNER RIGHTS` 的 `READ_CONTROL` ACE。用同一当前令牌副本共做 24 项判断。

| 内存候选 | 读和遍历 | 写入、删除、父项删除 | 改 DACL | 改所有者 |
|---|---|---|---|---|
| 普通所有者显式只读／执行 | 允许 | 拒绝 | **允许** | 拒绝 |
| 增加 `OWNER RIGHTS` 读控制 | 允许 | 拒绝 | **拒绝** | 拒绝 |

当前实际文件给普通所有者的是显式 FullControl。增加 `OWNER RIGHTS` 只限制隐含所有者权限，不能撤回现有显式许可。逐件收窄现存受保护对象的 DACL 时，需分别变更 194 个对象，独立回读验收另需至少 194 次对象检查。祖先、已有写句柄及映射、仍在执行的写入、实际两个子进程的读权限另计。当前两个内存模板未设置到任何对象。 [Owner Rights SID 规则](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-security-identifiers) · [原独立包复用的费用下界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SAME_ATTEMPT_CENSUS_REUSE_FRONTIER.md)

## 正式范围

目录级复用应先绑定独立受信发布者、实际根及祖先、旧可写能力的真实终结，然后保护盘点版本到两次真实加载结束。运行包的只读边界与仍需提交原文的 custody 目录分别设置责任。若研究合同把普通所有者所有实际可写进程纳入受信发布范围，须明确该信任假设并核其边界。若要求区分同账户的其他实例，目录职责确认仍需配合可复核的保护条件。实际保管端与 P 的读取／执行、源码载入证据和费用仍按各自阶段验证。 [S 与两阶段启动候选](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_EARLY_SUPERVISOR_AND_TWO_FILE_APPLICATION.md:27)

下一项按已有审签落定受信发布者和保护范围，再冻结可授权的只读版本根及两次真实加载。此次只读描述符、核内存模板。没有读取 Policy、Approval 或运行包正文，也没有创建派生源、修改 ACL、启动正式 P、Native Job 或回归。 [角色审签](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FORMAL_ROLE_BINDING_REQUEST_V1.md)
