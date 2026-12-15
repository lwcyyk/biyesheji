# CC02 发布回证与启动入口修订申请 V1

**保护副本发布通过。单次合成运行入口尚未齐备。** G2 自动调度已恢复为 `active`。本轮未启动四阶段验证。

## 实际发布

由已确认的 Windows 管理方 `小豆子\a1887` 对 `C:\ProgramData\G2-CC02-SlotQualification-V1\tool\CC02_SYNTHETIC_SLOT_QUALIFICATION_PROBE_V3.ps1` 发出一次 `CREATE_NEW`。写入并同步 43,764 字节，在同一句柄上回读并核字节长度、摘要与 File ID。目标卷号原字节为 `b15eeaec8deaec5e`，128 位 File ID 为 `e28d0500000053030000000000000000`。SHA-256 为 `0a9793fb51d2c548135be7313abf4ed20ccd75f2ff569378dbc452bd107c4968`。保护 DACL 的 SHA-256 为 `1bb4931a8c75733b4ac5bf2c1de6a2c62710e494bbe250af7443aa05356ec571`。

SYSTEM 和 Administrators 持有管理权。实际 a1887 的未提升关联令牌经 `AccessCheck` 证实只读。`G2CC02SlotV1` 的目标 ACE 仅给读权，且已准备账号无额外本地组成员。其实际登录主令牌仍待核。发布回证 SHA-256 为 `0ec7196cef586762c1c631de51d5c90c5b7adfa3863429e60d877659d4724952`。 [实际发布回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_PROTECTED_COPY_ACTUAL_V1.json)

发布工具记录了 41 次明示调用、7 次文件或查询句柄关闭、116,488 字节读取请求与 43,764 字节写入请求。原稿正文的来源验核和写入共用同一缓冲区。发布工具外的票据预检另读了原稿 43,764 字节和申请 7,843 字节。这些预检不作实际发布计数的减记。即使合并已知明示读取和旧监督器的纸面运行上界，总额仍低于正常段 3.5 MiB，改用新入口后须核其实际明细。 [独立发布票与原预算](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_PUBLICATION_AND_ONE_RUN_REQUEST_V1.md)

## 启动入口与描述符

| 前置 | 已核与剩余 |
|---|---|
| 实际普通主令牌 | 本机普通 a1887 进程 PID 38896 的实际主令牌可按 QUERY／DUPLICATE／ASSIGN_PRIMARY 打开，非提升、无管理员角色，且该进程出生时点和绝对映像已取证。它是本轮只读宿主，已随本轮命令退出。后续实际启动须重新绑定当场存活的、同账户的普通宿主，禁止复用旧 PID。 |
| 提升入口 | 当前提权 a1887 的令牌中，`SeAssignPrimaryTokenPrivilege` 缺失，`SeIncreaseQuotaPrivilege` 已配置但未启用，`SeImpersonatePrivilege` 已启用。冻结 Runner V2 的普通角色使用 `CreateProcessAsUserW`。既未实测实际创建，也未取得可免分配权限的证明，故该入口当前 UNKNOWN。 |
| 三个描述符 | `StagingSd` 与 `ClaimSd` 取决于真实保管令牌与新文件的继承结果，`PublishedSd` 绑定同一叶的受保护发布权限。现有工具副本 DACL 只证明该文件的权限。三者的实际运行参数未冻结，不能把副本摘要填入三项。 |
| 外层执行和命令 | 已知源码 SHA、发布内容、卷和 File ID。实际普通入口、三个参数来源及独立监督仍待验证。四阶段的真实命令和审批摘要保持待填，当前没有有效的 `CC02_SYNTHETIC_SLOT_ONE_RUN` 执行票。 |

[令牌只读回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_LAUNCH_TOKEN_READBACK_V1.json) · [CreateProcessAsUserW 权限要求](https://learn.microsoft.com/en-us/windows/win32/api/processthreadsapi/nf-processthreadsapi-createprocessasuserw)

## 最小下一项决定

建议只允许新增 `D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\CC02_SYNTHETIC_SLOT_RUNNER_V3.ps1` 做源码编写和静态验收。已发布的探针 V3 原样保留。

1. 为两次普通角色改用 `CreateProcessWithTokenW`，保留已经选定且重新核验的真实非提升同 SID 主令牌、`dwLogonFlags=0`、原进程句柄、stdout/stderr 独立 EOF、真实退出和不确定停止。现有入口实读到 `SeImpersonatePrivilege=ENABLED`。不调整用户权利。会话、已传句柄和实际创建仍需后续资格证据。Writer 与 Recovery 继续沿用已审的无 profile 入口。 [CreateProcessWithTokenW](https://learn.microsoft.com/en-us/windows/win32/api/winbase/nf-winbase-createprocesswithtokenw)
2. 在同一修订源码中定义独立的准入取证分支，只编写和静态检查。后续另行批准后，才可在本机安全口令交互下取得实际保管令牌，用其所有者、主组和现有准备目录的继承合同，在内存中生成并审计三个候选描述符。该分支不启动四阶段、不创建任何文件、不改实物 ACL。候选值在单次执行票中固定。实际验证仍须从各既定物理句柄严格核字节摘要。若内存模型不足以取得可审候选值，停在运行批准前。
3. 核差异、语法和预算。运行行为、4 MiB／1,024 次总限、512 KiB／128 次收尾保留、公开回执边界与固定文件上限沿用。发布动作已耗用其一次额度。两份历史修订源与工具保护副本原字节保留。本决定不授权执行准入取证、命令、重发副本或转换 ACL。

~~~text
SHA-256=<本申请完整 SHA-256>
CC02_SYNTHETIC_SLOT_LAUNCH_ENTRY_SOURCE=APPROVE
~~~

准入证据和实际命令齐备后，再冻结一份 `CC02_SYNTHETIC_SLOT_ONE_RUN` 附件。正式宿主、CC02 两案、Native Job 和定向回归均沿既有阶段和分别授权，合成结果只登记在合成层。本轮未重跑 V3、读取正式原件、修改系统策略或启动合成角色。
