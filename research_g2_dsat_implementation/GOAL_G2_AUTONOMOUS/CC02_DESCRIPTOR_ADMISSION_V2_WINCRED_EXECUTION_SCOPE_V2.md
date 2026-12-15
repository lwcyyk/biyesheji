# CC02 WinCred 描述符取证第二次单次范围

**待独立批准。** 已批准的 V1 已发起一次，取得普通监督者及提升 worker 的真实绑定，随后在独立决定等待阶段超过 90 秒。该次公开放行、应用凭据读取和 LogonUserW 均为 0。两端真实终态及两路 EOF 已保留。新范围以新 ID `5dc139638f9f46b8a46948ce8104bf06` 工作，旧 ID 和旧票据保留原字节。 [V1 的真实终态](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_DESCRIPTOR_ADMISSION_V2_7fc651d31eb743d28d9b52cfa74990ec.final.json)

## 当前范围的单次改动

源 Runner V6、Coordinator V3、Supervisor V3、固定 WinCred 目标与应用登录条件均沿用 V1。改动只在外部调度。批准、启动、独立验真、先写公开放行回证和向同一控制台送信均预排在一次工具调用内。Binding 形成后不插入模型编写校验脚本阶段，原 90 秒时间窗保持。 [原源码和凭据范围](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_DESCRIPTOR_ADMISSION_V2_WINCRED_EXECUTION_SCOPE_V1.md)

| 新的外部来源 | 字节 | SHA-256 |
|---|---:|---|
| [活体验真器](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_WINCRED_V2_GATE_READBACK_V1.ps1) | 7076 | `5c81ebf735748ff443eff807d4dc179ac4ca8ca8c6fb1cdfc29326898e335347` |
| [一次调度器](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_WINCRED_V2_ORCHESTRATOR_V1.js) | 6398 | `7d19150e6ca520d0b28857e066b89f1256e0b99dece2c1bc3f11a5e26e90dcf0` |

调度器是 `functions.exec` 的函数正文，先验证源码原字节和本文件摘要，再以真实用户决定触发。调度器使用本票中唯一 ID，通过固定 PowerShell 映像和旧批准参数形状调用 Coordinator V3。一次调度器上界为一个 Coordinator、普通 Supervisor 与提升 worker 各最多一次。使用本机普通、非重定向控制台以及正常 Windows UAC。只准向当前核对通过的原控制台发送一次公开的 `APPROVE <binding-sha256>`。

绑定证据产生后，验真器核真实 PID、同次创建 FILETIME、主令牌和权限、映像、目标、argv、预算、scope SHA、binding SHA 和原控制台标识。达到 65 秒时停止初始验真，完整校验须在 70 秒前，一次公开放行回证须在 72 秒前写完。超时、持有者不明、hash 不符或送信状态不明即停。采用已通过公开测试的终端 CR 传输，明文口令始终由现有应用的 WinCred 路径处理。

## 资源和回证

- 候选程序的原 R2 硬界保持为正常 613、收尾 128 次，原 Runner 缓冲和守卫不变。新的外部查验是释放前独立前置。三个进程的 Native 验真使用 70 次正常调用、8,192 字节读取守卫。外层明示文件读取请求另留 288 KiB，计入工作期，包括本票、验证源、绑定和小型批准件。OS/CLR 隐式代价继续单列，尚无本轮实际工作集证据。
- 外层至多两个新增留存文件 `CC02_WINCRED_V2_5dc139638f9f46b8a46948ce8104bf06.approval.json` 和 `CC02_WINCRED_V2_5dc139638f9f46b8a46948ce8104bf06.release.json`，独立合计至多 8,192 字节，均用 CREATE_NEW。保留原四证据文件 41,776 字节上界。本机账户既有口令、凭据、系统配置和 ACL 保持原样。
- 向已批准实际绑定送入的公开释放最多一次。应用只准读取 `G2/CC02/Descriptor/G2CC02SlotV1` 一次、对已绑定的合成账户调用 LogonUserW 最多一次。持久范围及来源由实际提升 worker 读取时验证，任何不符保留前缀并停。实际回证包含真实响应、进程与两路 EOF、原始字节和实账。
- 开始后没有自动重试。结果不明按 UNKNOWN 保存。历史的 LogonUserW UNKNOWN（0–1）仍保留。只允许取得合成候选描述符，正式批准、两案、发布、四阶段和回归沿用独立范围。

当前已通过 PowerShell AST 和确切源码 SHA、六种公开数据调度替身以及真实 PTY 的公开确认字节测试，未消耗本新票。实际提升访问、WinCred 持久范围和真实早终态继续以本轮证据为准。

```text
SHA-256=<本文件完整 SHA-256>
CC02_DESCRIPTOR_ADMISSION_V2_WINCRED_RUN_V2=APPROVE
```
