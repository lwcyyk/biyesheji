# CC02 WinCred V5 本机持久化修正与单次取证范围

**待独立批准。** V4 已经消耗。该次实际提升 worker 的确切读取返回持久范围 `3 / CRED_PERSIST_ENTERPRISE`，按冻结的 1 或 2 规则拒绝。独立帧表和 EOF 表明未发送登录提交帧，实际登录未到达。原六件与原 UNKNOWN 状态均保留。持久范围代码 3 描述配置，当前资料不足以证明是否已发生实际漫游。 [V4 终态](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_DESCRIPTOR_ADMISSION_V2_aced7346990f48fda49384ea3f68c1a5.final.json) · [Windows 持久范围定义](https://learn.microsoft.com/en-us/windows/win32/api/wincred/ns-wincred-credentialw)

## 本票新增的唯一元数据修改

新执行 ID 固定为 `7629af77436e45e0a9abb85209b9970a`。单次批准包括以下两个串行阶段。

1. 以冻结的本机普通 Windows 主体，对唯一固定普通凭据目标 `G2/CC02/Descriptor/G2CC02SlotV1` 做一次可审计的持久范围修正。先核目标、类型、`计算机名\G2CC02SlotV1`、范围以及已冻结的元数据条件。若实际值已经为 2，仅留存读回。若仍为 3，只准一次 `CredWriteW`，把 `Persist` 写为 2，同时传 `CRED_PRESERVE_CREDENTIAL_BLOB` 以及空 blob 指针和零 blob 大小。Windows 保留原口令正文。准备和迁移器只解析元数据，既有口令不出本机 WinCred 路径。
2. 复读并确认同一目标、类型、账户和本机范围 2 后，才允许一次新的既定 WinCred 描述符取证。固定用途为本机合成账号，最多一次应用级 CredReadW、最多一次 `LogonUserW`，同一实际绑定完成后仅放行一次。沿用 V4 的 Runner V8、Coordinator V5、Supervisor V3、原保护副本及读写和身份守卫。若迁移回读或绑定不通过则保留证据并止步。 [Windows 保留 blob 的写入契约](https://learn.microsoft.com/en-us/windows/win32/api/wincred/nf-wincred-credwritew) · [现有取证前置和版本](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_DESCRIPTOR_ADMISSION_V2_WINCRED_EXECUTION_SCOPE_V4.md)

CREDENTIALW 在 Win64 下的 byte layout 和合成修改夹具已验证。六条编排替身包含既有本机范围、完成修正、API 拒绝、错误回读、后继启动停止和活体绑定拒绝。实际迁移器尚未对该条目调用读取或写入。Windows 若拒绝变更该字段，本票立即停止，原生状态保留。

## 冻结来源

| 对象 | 字节 | SHA-256 |
|---|---:|---|
| [单字段迁移器](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_WINCRED_LOCAL_PERSISTENCE_MIGRATION_V1.ps1) | 9376 | `10ac192cf6b2ae0a9bf50067db9eca4a3845d04e7ded6535bf52cf7bc0e16acd` |
| [活体验真器](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_WINCRED_V5_GATE_READBACK_V1.ps1) | 8353 | `76c0ac6dcf4096872eb778d54705014379699f7d63d2ab5d8eb6958accccd281` |
| [一次调度器](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_WINCRED_V5_ORCHESTRATOR_V1.js) | 8115 | `1eac1284cd130e11669c698de01bca4eebce2f5b621d72b421148f8471e1f569` |

调度器以本文件实哈希和用户决策启动，保留三份外层 CREATE_NEW 小文件（批准、迁移、公开释放），合计至多 12,288 字节。准备期仅固定目标的至多两次元数据读取、至多一次保留 blob 的写入及两次原块释放。凭据读取调用的合并上限是 3，其中至多 2 次只用于迁移元数据核验；读取返回的 OS 分配仅原句柄释放。整个执行过程的 LogonUserW 上限为 1。

迁移确认后只在普通、未提升的非重定向本机控制台发起一次，启用 Windows 正常 UAC 流程。沿用 V4 的 90 秒放行窗口、严格同一活体绑定、一次公开释放、程序 R2 工作／尾部守卫和 41,776 字节原始文件范围。外部阶段增加这份迁移器及其回证复核，明示读取预留 320 KiB。OS 及 CLR 隐式工作集仍须实际记录。取证候选只有实际 worker 在本轮再观察到范围 2 才能作为本机修正后的完整证据。

本票不授权凭据删除、口令更改、额外账户或条目、其他凭据访问，或不明效果回退。已发送操作或失去实况后原样保全，禁止自动补作。正式 CC02 两案、保护副本发布、Native Job、四阶段与回归保留原独立流程。

```text
SHA-256=<本文件完整 SHA-256>
CC02_DESCRIPTOR_ADMISSION_V2_WINCRED_RUN_V5=APPROVE
```
