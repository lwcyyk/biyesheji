# CC02 WinCred 描述符取证首帧预算修复与单次执行范围

**待独立批准。** V2 票已消耗。V2 在新绑定形成约 7.8 秒时核验并送出一次公开放行。监督者确认两条内管道来自绑定 worker，随后到达双路 EOF。独立二进制回证的阶段为 1、已收帧数为 0、payload 长度为 0，原终态和两端退出码 2 均留存。未出现授予凭据阶段的入口 ACK。原版工作写入上限为零，入口要求的首个 48 字节帧触发 OUTER_WORK_BUDGET。公开合成调用在 V6 上重现该错误。原上层 `UNKNOWN_0_TO_1` 字段保留，独立协议前缀证明该次执行无法到达凭据读取或登录。 [V2 真实终态](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_DESCRIPTOR_ADMISSION_V2_5dc139638f9f46b8a46948ce8104bf06.final.json)

## 变更与冻结来源

新版只把正常阶段的固定短控制帧从普通写预算中分开。描述符模式允许最多五个 48 字节控制帧，合计 240 字节。原普通工作写入上限仍为零。原尾部报告预算、操作计数、真实凭据读取代码、LogonUserW 实现和原四阶段分支均保持。Supervisor V3、受保护 Probe V3、WinCred 专用目标与物理来源沿用上个票。协调者和外层验真器只重基线源版本和新执行 ID。

| 来源 | 字节 | SHA-256 |
|---|---:|---|
| [Runner V7](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_RUNNER_V7.ps1) | 85294 | `a4627e3414fd865398450a452dfc31e0c05fb5b44f265f207c102928421288be` |
| [协调者 V4](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_DESCRIPTOR_ADMISSION_V2_ENTRY_HOST_V4.ps1) | 36325 | `3daed68785c9a93aa2f426f41b9c78d974d950440c823c5011f375ebc63b263c` |
| [活体验真器](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_WINCRED_V3_GATE_READBACK_V1.ps1) | 7076 | `ac80a67722d359d10a0a1ce6fafacbcce340724ba2d2cbbaad0d8a1637150b15` |
| [一次调度器](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_WINCRED_V3_ORCHESTRATOR_V1.js) | 6398 | `6e1bb6e4dd7b6ea1bd9295349c8a9f7032af0c08aa1b79ea13ffef599bfd8e57` |
| [公开管道回归夹具](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_WINCRED_PUBLIC_PIPE_REGRESSION_V1.ps1) | 5126 | `ba8c9d5c56524c3517a9240249e2a539c004f46b73e094357361162a6d36201e` |

公开管道回归在同一普通进程内用真正的两条命名管道发送和回应固定帧。成功弧验证五个工作控制帧、最终报告与双路协议，失败弧验证失败、故障帧和尾部报告。还验证第六帧拒绝、普通写拒绝、只读操作在控制帧后继续、原四阶段共用计数，以及原合成报告尾部 16,480 字节上界。八个冻结目录在普通只读预检均通过。当前源码未发起真实 V3 驻留或登录。PowerShell AST、内嵌 C#、源差异和六种调度替身均已验证。

## 实际单次边界

新 ID 固定为 `f18d5007df624ff59f0b5d4838d867da`。收到本文件的实际授权并核源后，外层一次调度器在本机普通、非重定向控制台启动，用现有正常 Windows UAC 建立身份。范围只有一个协调者、普通 Supervisor 与提升 worker 各最多一次。同一工具调用内完成活体原柄验真、独立预存公开放行回证和一次公开放行。90 秒时间窗及外部 65／70／72 秒验真截止点、两份小型外部回证及其预算沿用 V2。 [原调度与额度](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_DESCRIPTOR_ADMISSION_V2_WINCRED_EXECUTION_SCOPE_V2.md)

工作写预算只容许固定的 240 字节控制链。应用的正常调用合账上界仍为 613，收尾仍为 128，读取、尾部和归档守卫保持。独立工具的 70 次 Native 验真 guard 和 288 KiB 外部明示读取预留保持，OS/CLR 隐式工作集待实际记录。任何异常、边界不符、消费或已发操作不明时保全原回证。所有实际前缀先按证据分类，无自动补作。

仅允许一次读取固定目标 `G2/CC02/Descriptor/G2CC02SlotV1`，最多一次本机合成账户 LogonUserW；执行中仍核真实来源、持久范围、主体及后继候选描述符。任何失败均不升级为正式 G2 验收。未建立实际成功后续动作的权限。原历史 UNKNOWN 以及旧执行额度保留。

```text
SHA-256=<本文件完整 SHA-256>
CC02_DESCRIPTOR_ADMISSION_V2_WINCRED_RUN_V3=APPROVE
```
