# CC02 描述符取证 V2 新活体驻留及单次释放范围

本范围用于准备一对新的普通监督者与提升 worker。BindOnly V2 已通过，原 PID 22612 与 57172 的原句柄均已确认退出 0，两路 EOF 和零登录均有原记录。新票只可绑定本次驻留的实际身份。当前本机安全输入准备、活体绑定和绑定后决定均为待验证的前置。 [BindOnly 真实终态](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_DESCRIPTOR_ADMISSION_V2_4532e6ed303544efa3f172811f00533f.final.json)

## 冻结对象和命令

| 对象 | SHA-256 |
|---|---|
| Coordinator V2 | `bbdbd886d89534c04be89ce608e4b32b368bee619c6a2b1f0626851d2d463dc1` |
| Supervisor V3 | `335f3ea203b591069a9c7c94a6fe0f78e25c81dd148477be6a04cbc7114926a6` |
| Runner V5 | `162d515aaa1294a3ca9ff5b03afef5cc83bb79bf2ba067f5cf7cd10d3a6567fc` |
| 现有受保护 Probe V3 | `0a9793fb51d2c548135be7313abf4ed20ccd75f2ff569378dbc452bd107c4968` |
| PowerShell 映像 | `2a6769a3330dc1084d0154bfde7d164ab750ca7f700f313f9d417c1be78b2233` |

只从本机普通、非重定向控制台发起一次。运行时将唯一占位符替换成本文的完整 SHA-256。正常 Windows UAC 由本机用户处理。新的身份索引为 `403761a135bb4b50adae574d6d651c11`，四份证据文件按入口冻结样式以该 ID 排他创建。 [真实入口](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_DESCRIPTOR_ADMISSION_V2_ENTRY_HOST_V2.ps1)

```powershell
Set-Location -LiteralPath 'D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS'
& 'C:\Program Files\WindowsApps\OpenAI.CodexPrimaryRuntime.v26-1116-1210-0_26.1116.1210.0_x64__3k8sg7r9htsxt\dependencies\native\powershell\pwsh.exe' -NoLogo -NoProfile -NonInteractive -File 'D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\CC02_DESCRIPTOR_ADMISSION_V2_ENTRY_HOST_V2.ps1' -Coordinator -EvidenceId 403761a135bb4b50adae574d6d651c11 -EntrySha256 bbdbd886d89534c04be89ce608e4b32b368bee619c6a2b1f0626851d2d463dc1 -LaunchScopeSha256 <本范围SHA256>
```

## 绑定与独立释放

1. 驻留预绑定只有启动与真实身份确认责任。保持原始句柄、主令牌、SID、实际提升状态、映像、创建 FILETIME、两路管道身份和独立回证。只在最终回证可排他保存且旧 ID 无任何接替时启动。退出的 BindOnly 对象保留为先前资格事实。
2. 收到 `CC02 BOUND`，验证新 `binding.json` 原字节和 SHA-256，核同次 ID、角色实际 PID、创建 FILETIME、原生安全上下文、将执行的 argv 及本文预算。绑定姿态须为 `bindOnly=false` 和一次登录上界。
3. 在当前驻留保持活体且已有与本次 binding SHA-256 相绑定的真实决定时，向协调者输入 `APPROVE <binding-sha256>` 一次。协调者最多等待 90 秒，worker 入口总门限 120 秒，释放消息仅在相同进程和原管道有效时接收。超时、进程离开或决定缺项保持不明前缀，不重启补作。这个令牌仅是对实际执行绑定的公开确认。
4. Runner 的私密输入仅由用户在本机提升窗口的 `Read-Host -AsSecureString` 完成。口令不得写入聊天、命令、文件或调度者标准流。真正的取证只调用一次面向本机合成账户 `G2CC02SlotV1` 的 `LogonUserW`，成功输出只作为三组描述符的候选值。历史 LogonUserW UNKNOWN（0–1）保留，旧额度为零。
5. 接收端保存原始 stdout 与 stderr、文件摘要、两路实际 EOF、原句柄终态、真实退出码和工作／收尾请求。一次实际调用后按原回证判定。失败、消费或终态不明不自动补发。

## 固定资源与正式范围

一次 Coordinator，普通 Supervisor 和提升 worker 各最多一次。R2 硬守卫沿用正常 612 次、收尾 127 次，明示请求读取上界为正常 1,200,128 字节、尾部 520,048 字节。四份持久回证在原 41,776 字节上界内，实际调用、独立采集及退出分别记账。等待真实审批、回收和原生调用迟到按原入口界限处理，源守卫构成上界而非实际成本。未取得活体绑定时，该范围只有写明的准备作用。 [原执行器与量化账](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_DESCRIPTOR_ADMISSION_V2_ENTRY_EXECUTION_PACKAGE_V1.md:63) · [后继绑定修复](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_DESCRIPTOR_ADMISSION_V2_ENTRY_EXECUTION_PACKAGE_V2.md)

正式两案需各自有效 Grant、物理原件和 Attempt。只有真实 Commit 完成后才能取得该案独立启动批准。保护副本发布、四阶段验证、正式 Native Job 与定向回归继续各按冻结范围和证据判据执行。
