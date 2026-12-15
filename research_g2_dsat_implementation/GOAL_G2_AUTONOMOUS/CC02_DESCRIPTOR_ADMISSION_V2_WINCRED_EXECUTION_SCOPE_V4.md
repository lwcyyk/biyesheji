# CC02 WinCred 描述符取证 V4 单次执行范围

**待独立批准。** V3 已真实完成握手及公开放行。监督者留存控制帧顺序 1、10、12、15、40 和完整短报告；凭据阶段合并报告 `UNAVAILABLE_OR_MISMATCH`，故障为受控类型 5。原终态仍记 UNKNOWN（0–1）。独立帧表中没有允许进入实际登录的 13 号提交帧，本轮真实登录未到达。只能确认凭据阶段拒绝，原数据无法区分具体检查。V3 单次启动额度已消耗。 [原终态](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_DESCRIPTOR_ADMISSION_V2_f18d5007df624ff59f0b5d4838d867da.final.json) · [V3 原范围](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_DESCRIPTOR_ADMISSION_V2_WINCRED_EXECUTION_SCOPE_V3.md)

## 新绑定和诊断

新 ID 为 `aced7346990f48fda49384ea3f68c1a5`。原目标 `G2/CC02/Descriptor/G2CC02SlotV1`、本机合成账户 SID、普通／提升 Windows 身份、原 UAC、同一真实活体窗口、凭据读取前的原批准及后续 `LogonUserW` 限制均固定。新增在同一已验真提升 worker 中接受会话级或本机级持久范围，即实际返回的 `CRED_PERSIST_SESSION` 或 `CRED_PERSIST_LOCAL_MACHINE`。本轮对该条目的一次精确查找须由 Windows 在当次 worker 上实际成功；会话条目的读取资格限于本次 worker 所联接的真实会话。会话结束后本次批准失效。企业、漫游和未知持久范围在读取检查中止。没有放松普通凭据类型、精确目标、账户、元数据和编码检查。

报告单列安全的拒绝类别，包括提供端读取错误、普通凭据类型、持久范围、扩展元数据、目标、用户名和编码。回证仅增加固定类别、Win32 数字状态及实际返回的持久范围数字。秘密正文、摘要和长度都不进入输出。新 `credentialPersistencePolicy` 被写入实际绑定由独立验真器核对，候选结果还须提供匹配的策略及持久范围 1 或 2。正式 CC02 两案及用户正式 Commit 后授权的原门保持。

| 来源 | 字节 | SHA-256 |
|---|---:|---|
| [Runner V8](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_RUNNER_V8.ps1) | 87195 | `fc84de6919a81dcf81bc16d549c8f422d4259101b19d1d5206b1868c1f95910f` |
| [协调者 V5](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_DESCRIPTOR_ADMISSION_V2_ENTRY_HOST_V5.ps1) | 36623 | `a1827b11bd12817b8908b8e9128cbea58f6353eb661f58347887df856e0cf558` |
| [活体验真器](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_WINCRED_V4_GATE_READBACK_V1.ps1) | 7231 | `10c8cadb5a4465f840965f847e24c60a30b836e5e85d5bf81fad751f82305120` |
| [预组装单次调度器](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_WINCRED_V4_ORCHESTRATOR_V1.js) | 6470 | `d9efde4f06da0a68715c59f49d379fc77e808b992360ba6f1015a5341fd46609` |
| [公开元数据回归](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_WINCRED_PUBLIC_METADATA_REGRESSION_V1.ps1) | 3282 | `c8bff163e48d34753b05baa1d13c45b330e753d307ee66e7bd7088457efd695b` |

## 复核和一次执行边界

八组公开数据回归实际通过，包括会话、本机、企业、未知持久范围，以及类型、扩展、目标和账户不符。原秘密拷贝、控制帧、真实 LogonUserW 与四阶段路径比对不变。协调者和验真器 AST、嵌入 C#、七种公开调度替身均通过。未在准备阶段访问任何真实密钥。

沿用原 90 秒放行，不扩时间或预算。一次调度器在同一工具调用中对三个真实原柄复核身份、发行和绑定后才放行。本票专用的两个外部只追加回证和四份原始协调者文件按 V2／V3 上界保存。R2 候选固有硬限仍正常 613、收尾 128；工作控制容量仍五帧 240 字节，普通写预算保持 0。已返回的决定属性增量仍在现有报告上界。文件读取分块数量和外部预算不变，R3/R5 的实际结果继续留档。 [守卫与管道前置](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_DESCRIPTOR_ADMISSION_V2_WINCRED_EXECUTION_SCOPE_V3.md)

本轮最多创建一次普通外部调度和对应的一对角色。固定目标 CredReadW 最多一次，合成 Windows 登录最多一次。消费不明、失败或终态确定后保持原日志，禁止自动补作。历史 UNKNOWN（0–1）和正式 G2 未验收状态保持。

```text
SHA-256=<本文件完整 SHA-256>
CC02_DESCRIPTOR_ADMISSION_V2_WINCRED_RUN_V4=APPROVE
```
