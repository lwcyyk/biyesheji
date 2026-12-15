# CC02 单次合成运行前的源码申请 V1

**实际准备通过。当前申请只涉及编写和静态检查，运行与发布继续待审。** 环境准备已按 V2 完成。新账户 SID 为 `S-1-5-21-3999791725-3004789629-844009965-1008`，已启用，无额外本地组成员且无用户 profile。根内仅有五个获批空子目录。八个路径的同柄 File ID 和 NTFS 权限回证已留存。六个新目录的保护 DACL 均与计划一致，普通关联令牌的重复有效访问检查均已记录。Secondary Logon 实际为 Running/Manual，本轮重新启动次数为零。实际合成账户的主令牌及登录策略还未测试。 [实际准备回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_ADMIN_PREPARE_ACTUAL_RESULT_V2.json) · [服务回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SECONDARY_LOGON_ACTUAL_RESULT_V1.json)

准备工具 V2 使用同一 SID、受限提升类型且非管理员的实际关联 Identification 令牌，只将它传给 `AccessCheck`。V1 拒绝该令牌的实际回证仍留存。V2 提升准备仅运行一次，实际退出 0。正式验证稿及其保护副本在本轮保持原状态。 [V1 停止回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_ADMIN_PREPARE_ACTUAL_RESULT_V1.json) · [准备工具 V2](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_ADMIN_PREPARE_SYNTHETIC_SLOT_V2.ps1) · [AccessCheck 接口](https://learn.microsoft.com/en-us/windows/win32/api/securitybaseapi/nf-securitybaseapi-accesscheck)

## 一、具体阻塞

已创建的 staging DACL 没有普通 a1887 的子文件正文读取 ACE，published 下预期交付的合成叶必须允许该角色读。现有冻结验证稿在写暂存前、移动后立即回读、后续两个恢复阶段均核同一个 `publishedSd`。对固定 SID 和同一普通令牌，一个相同的叶权限描述符给出的正文读结果相同。若同卷移动保留源描述符，则发布后普通读无法满足。若描述符发生变化，则 Writer 的同一 SHA 检查失败。放宽 staging 正文权限会改变已批合同。因此需要显式、可回证的单叶发布权限转换。 [实际 DACL](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_ADMIN_PREPARE_ACTUAL_RESULT_V2.json) · [Writer 权限检查](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_QUALIFICATION_PROBE_V1.ps1:600) · [恢复读取](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_QUALIFICATION_PROBE_V1.ps1:680) · [Microsoft 的 NTFS 权限说明](https://learn.microsoft.com/en-us/troubleshoot/windows-client/windows-security/permissions-on-copying-moving-files)

另一个独立前置是实际启动监督器。现有验证稿列出了同一 Windows 启动实例的四阶段、证据格式、所有权和计费要求。准备工具不启动这四个阶段。源阶段需要将选定的无 profile 入口与独立封存接上。 [已选入口及资源复算](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_PREPARE_AND_LAUNCH_READINESS_V2.md)

## 二、可一次审批的静态范围

仅在研究目录新增以下两份源，旧准备工具、验证稿和历史记录保留原字节。

| 拟新增文件 | 允许的职责 |
|---|---|
| `D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\CC02_SYNTHETIC_SLOT_QUALIFICATION_PROBE_V2.ps1` | 从锁定的 V1 验证稿派生，仅改 `SYN_A.raw` 的暂存、移动回读和恢复权限证据绑定。分别核暂存描述符和发布描述符，Writer 同卷无覆盖移动后先核原暂存访问边界、File ID、内容哈希并记录成功退出所需内容。恢复阶段接收受信发布回证，核转换前后描述符和同一 File ID。保留四阶段、两个竞争创建、一次重复创建验证、三种状态及失败保全。 |
| `D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\CC02_SYNTHETIC_SLOT_RUNNER_V1.ps1` | 只接线既定四阶段和现有合成对象。普通角色使用真实非提升 a1887，保管角色使用 `CreateProcessWithLogonW` 的 `dwLogonFlags=0`。绑定实际 PowerShell、非秘密 argv、通过本机安全提示处理口令、原进程句柄、双 EOF 与真实退出。以管理员受信入口封存现有具名回执，不增加根下具名文件数。实现外层计费及期限，遇未知保留前缀并停止。 |

发布步骤的后续运行合同限定为：Writer 已真实退出且两路 EOF 已确认。管理员持预先核准的唯一叶 `C:\ProgramData\G2-CC02-SlotQualification-V1\published\SYN_A.raw` 的原始身份与安全描述符回证，读取同物并核固定 7 字节摘要。由管理员在同一物理句柄上对该叶最多应用一次明确的保护 DACL，只向普通账户及保管账户授予正文只读，保留 SYSTEM／Administrators 的管理权并限制所有者隐含改权。验证 File ID、卷号、内容哈希及新旧描述符，确认普通读与修改拒绝后才封存 restart 记录并准入 Recovery。当前申请仅允许编写和静态检查该实现。目录 ACL 或任何其他实物变更仍在各自授权之外。

## 三、静态验收与剩余执行责任

- 新源实际哈希和长度在编写后登记。静态检查使用 AST 及源码差异，构建时编译校验可仅验证无副作用的接口形状。四个实际阶段、命名对象及十个路径的上限保留。源码中没有重跑、系统重启或正式原件路径。
- 拒绝签发 Recovery 的条件包括无同句柄状态、任一路流不完整、真实退出或目录同步不明、发布 ACL 变更确认不明、出现非预期的新名字。UNKNOWN 保留既有证据，不释放可能已消费的案槽。
- 外层重新计入安全描述符查询、唯一 DACL 设置、读回、观察和失败收尾。既有量化表是旧验证稿的上界，需按两份新源的实际 UTF-8 长度和调用明细更新。R2 的 4 MiB／1,024 次与尾部 512 KiB／128 次保持，R1 与其他资源上限保持。资源闭合前无运行资格。
- 正式运行前须核固定保护副本的物理身份和源码摘要、合成账户现有的本地登录权、实际标准主令牌、既有启动环境与两条管道。配置变更、保护副本发布、合成验证执行、重启和真实原件各待独立批准。服务启动额度已用，不纳入后续运行。

下一项可只批准上述源码工作。回复引用本文件完整 SHA-256。

~~~text
SHA-256=<本申请完整 SHA-256>
CC02_SYNTHETIC_RUN_SOURCE_SCOPE=APPROVE | REJECT | REQUEST_REVISION
~~~

自动调度仍为 paused。本轮创建的是授权的账户和六目录。未发布副本、执行验证稿、修改原验证稿、重启系统或重跑 V3。
