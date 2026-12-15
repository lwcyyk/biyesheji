# CC02 描述符取证的 Windows 专用凭据执行范围

状态为 **已冻结，待专用凭据配置及实际运行资格**。本轮保管授权覆盖接线和重新冻结。原交互执行范围的 SHA-256 及一次额度继续保留。本票使用新的驻留 ID `7fc651d31eb743d28d9b52cfa74990ec`。当前普通用户上下文仅查询固定目标的 Credential Manager 元数据，返回空条目。尚无已验证的提升 worker 凭据读取结果。 [旧执行范围](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_DESCRIPTOR_ADMISSION_V2_CONDITIONAL_EXECUTION_SCOPE_V2.md)

## 固定来源

| 对象 | 字节 | SHA-256 |
|---|---:|---|
| [协调者 V3](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_DESCRIPTOR_ADMISSION_V2_ENTRY_HOST_V3.ps1) | 36328 | `c6a5a2cb8af79a0191ace94fab51edd82dd8bc347e4363802a1ca4c580bd2bcd` |
| [Runner V6](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_RUNNER_V6.ps1) | 84568 | `0a8667228880a170245331c03f111c2c768e639042cd2e3c8d99e891a5c5cc0a` |
| [Supervisor V3](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_SUPERVISOR_V3.ps1) | 21847 | `335f3ea203b591069a9c7c94a6fe0f78e25c81dd148477be6a04cbc7114926a6` |
| 保护副本 Probe V3 | 43764 | `0a9793fb51d2c548135be7313abf4ed20ccd75f2ff569378dbc452bd107c4968` |
| 固定 PowerShell 映像 | 301360 | `2a6769a3330dc1084d0154bfde7d164ab750ca7f700f313f9d417c1be78b2233` |

正式原件、路径保护和既有执行版本继续沿用许可。新接线只作用于描述符取证。Runner 的原四阶段入口、真实 LogonUserW 的目标和返回判据保持。两份新源码仅通过 PowerShell AST、内嵌 C# 与合成 UTF-16 编码检查，未分派运行。

## 唯一凭据来源及一次性配置

- 固定目标是 `G2/CC02/Descriptor/G2CC02SlotV1`。类型是 `CRED_TYPE_GENERIC`，持久范围是 `CRED_PERSIST_LOCAL_MACHINE`。以本机计算机名限定 `计算机名\G2CC02SlotV1`。实际登录返回后仍校验冻结的合成账户 SID。
- 获授权且已持有口令的保管者在本机 Windows 凭据管理器配置上述专用普通凭据。存储采用 OS 的默认受保护方式，数据契约为 UTF-16LE，可包含单个末尾空字符。Worker 按精确目标、类型、持久范围、账户和简单元数据验真。受信主体的同账户进程是本合成资格范围的一部分。若要隔离同 SID 的其它进程，需另选独立保管主体。
- 只有实际身份、审批、活体绑定、管道及取得凭据的 ACK 均在场时才读一次。Bound evidence 中同时固定凭据模式和目标。取证结果限于三份候选描述符。内存只保留短期 SecureString 和既有 `LogonUserW` UTF-16 调用缓冲，调用完清理持有副本。CredRead 返回的有界原 blob 清理后调用 CredFree，缺项或尺寸、编码、身份异常即止。回证只含目标、取得状态、计数和受控故障状态。
- 全程无人操作还需当前实际 worker 可用的提升授权与登录上下文。UAC 与普通权限划分沿用 Windows 正常流程。已有 BindOnly V2 实测支持该启动形状，当次实际值仍需就地核对。仅看到普通侧元数据不会升级为提升上下文资格。 [既有 BindOnly 实测](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_DESCRIPTOR_ADMISSION_V2_4532e6ed303544efa3f172811f00533f.final.json)

## 执行预算

一次新的 Coordinator，普通 Supervisor 和提升 worker 各最多一次。新增一次精确目标 CredReadW 和一次预留的 CredFree，R2 合账硬上界为正常 613 次、收尾 128 次，收尾用满原总额度。CredReadW 在现有读取守卫内预充 4 KiB。协调者 pin 变大的 Runner 增加一次 16 KiB 分块读取，仍在现有 160 次协调者正常调用硬限。原总请求读取守卫不变。CredentialBlob 在应用读取前核 `<=1024` 字节，合法口令最多 511 个 UTF-16 单元，保留既有 1 KiB 调用缓冲上限。从 WinCred 直接转换成 SecureString，避免新增明文字符串或字节数组。WinCred 自有分配、CLR 临时对象和工作集仍须在实际主机上单列，当前 R3/R5 全局上界仅为条件账。四份持久回证按原 41,776 字节硬限。 [原量化账](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_DESCRIPTOR_ADMISSION_V2_ENTRY_EXECUTION_PACKAGE_V1.md:63)

新轮的允许动作是一份新 ID、一次正常启动、一次经真实绑定的公开释放、一次固定目标读取、最多一次本机合成账户 LogonUserW。失败、超时、绑定不明或消费不明时保留原始前缀，禁止自动补作。旧 LogonUserW 的 UNKNOWN（0–1）和旧额度均保持。正式两案独立批准、保护副本发布及四阶段验证继续各按原门。

## 待资格化的固定启动命令

命令带保留占位符，后续实际执行前用本文完整原文 SHA-256 替换。操作前须取得本文件对应的新一次执行决定、明确当前提升宿主和凭据来源资格，按绑定后唯一公开放行流程推进。

```powershell
Set-Location -LiteralPath 'D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS'
& 'C:\Program Files\WindowsApps\OpenAI.CodexPrimaryRuntime.v26-1116-1210-0_26.1116.1210.0_x64__3k8sg7r9htsxt\dependencies\native\powershell\pwsh.exe' -NoLogo -NoProfile -NonInteractive -File 'D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\CC02_DESCRIPTOR_ADMISSION_V2_ENTRY_HOST_V3.ps1' -Coordinator -EvidenceId 7fc651d31eb743d28d9b52cfa74990ec -EntrySha256 c6a5a2cb8af79a0191ace94fab51edd82dd8bc347e4363802a1ca4c580bd2bcd -LaunchScopeSha256 <本文件SHA256>
```

执行后收取同 ID 的 `.binding.json`、`.stdout.bin`、`.stderr.bin` 和 `.final.json`。从原件核 PID 与创建 FILETIME、相同绑定 SHA、凭据目标和来源值、两路 EOF、原柄退出、安全调用真实响应、三候选描述符和实账。
