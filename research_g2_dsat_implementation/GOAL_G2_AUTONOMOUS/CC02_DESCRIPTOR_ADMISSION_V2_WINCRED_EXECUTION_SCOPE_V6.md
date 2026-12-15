# CC02 WinCred V6 目录表修复与单次取证范围

**待独立批准。** V5 已消耗。Windows 已保留原凭据正文并把固定条目的持久范围从 3 改为 2，回读完成。同次提升 worker 的独立回证再次记录范围 2、`credentialState=READY`。原随后在 stage 4 以 `0x80131508` 退出。帧表为 1、10、11、15、40，未发实际登录提交帧，独立证据确认该次没有进入 LogonUserW。两路 EOF 和所有原始文件保留，上层原 UNKNOWN 字段保持。 [修改回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_WINCRED_V5_7629af77436e45e0a9abb85209b9970a.migration.json) · [终态回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_DESCRIPTOR_ADMISSION_V2_7629af77436e45e0a9abb85209b9970a.final.json)

## 单一修复与已通过的实际只读回归

原 V8 声明中的 PowerShell 表达式 `@($root+'\tool',...)` 产生一个元素。五个含有路径拼接的表项皆同。代码取第二项时抛出 `IndexOutOfRangeException`。以原 V8 实际 AST 单独求值声明已复现。V9 仅在这五个路径拼接式外加括号，保持路径、物理文件标识、DACL 摘要、SID、预算、凭据来源、实际身份和其它分支原样。协调者 V6 只换了新 pin 和同版名称。

只读回归从冻结 V9 真实 AST 提取并求值 `$root`、`$names`、`$folders`，按实际消费顺序确认并打开所有八个目录三元组，核同一 Probe 文件的真实身份、长度 43,764 字节和 SHA-256。已逐个关闭。实际共计工作调用 46 次、明示请求读取 86,060 字节、尾部操作 9 次。对照现行凭据已成功的 V5 阶段，未启动任何真实目标、未读取凭据或调用登录。该回归证明旧测试曾绕过原声明的问题已被覆盖，真实登录之后的候选证据仍待本轮。

| 来源 | 字节 | SHA-256 |
|---|---:|---|
| [Runner V9](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_RUNNER_V9.ps1) | 87273 | `5c0594d00ca0459b6089fe0477f456939710101715b6c0118a47050a9c55c83b` |
| [协调者 V6](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_DESCRIPTOR_ADMISSION_V2_ENTRY_HOST_V6.ps1) | 36607 | `725b062218051f8286f36ac0492b12063bd4a97855f396dbaff11d51e1f1f7be` |
| [同一活体独立验真器](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_WINCRED_V6_GATE_READBACK_V1.ps1) | 7231 | `0bcc420295b7f4cf60ee0740117c0971c4af7ab2e09b2d2e2b9688f7547c2ad6` |
| [一次调度器](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_WINCRED_V6_ORCHESTRATOR_V1.js) | 6470 | `8b31e710ca16a6c38173381343b0f8bc60bbd1696778284be57dea7d2c4bbe6b` |
| [真实表定义只读回归](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_WINCRED_FOLDER_INITIALIZER_READONLY_REGRESSION_V1.ps1) | 2893 | `45804aeeeed6dc1b8a05399c86d4ad0d740afd34e7746f237d7a1c0553cf5632` |

协调者嵌入 C#、PowerShell AST、七种调度替身与新版本 pin 已确认。Supervisor V3、已保护 Probe V3、同次活体、UAC、受信主体、实际来源和一次公开放行条件与 V4 相同。 [原握手和守卫](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_DESCRIPTOR_ADMISSION_V2_WINCRED_EXECUTION_SCOPE_V4.md)

## 新的一次执行边界

新 ID 为 `e8f79fe7e5c14e968fd6831225cb3eea`。本票只授权一个协调者、普通 Supervisor 和提升 worker 各最多一次，同一工具内验真并一次公开放行。凭据已经由 V5 真实确认本机级，本轮不包含迁移器、凭据写、密码更改或重新配置。固定原目标最多读取一次，最多调用一次本机合成账户 LogonUserW，实际成功只保存候选描述符和原实账。实际 worker 的授权持久范围仍为同 worker 会话或本机模式，接受候选仍以实际读回证明。

R2 调度工具、正常候选 613 和尾部 128 的调用守卫、五个 48 字节控制帧、普通写入零上限、原读取上限和 90 秒窗口保持。八目录与 Probe 已预检，其真实句柄、文件标识和实际资源仍在正式执行中各自复核。原四件进程回证和两个外层只追加回证按前票界限留存。出现任何不明或失败时原样保全，禁止自动重跑。历史 UNKNOWN 和旧票均保留。正式两案、保护副本发布、Native Job、四阶段及回归保持独立批准。

```text
SHA-256=<本文件完整 SHA-256>
CC02_DESCRIPTOR_ADMISSION_V2_WINCRED_RUN_V6=APPROVE
```
