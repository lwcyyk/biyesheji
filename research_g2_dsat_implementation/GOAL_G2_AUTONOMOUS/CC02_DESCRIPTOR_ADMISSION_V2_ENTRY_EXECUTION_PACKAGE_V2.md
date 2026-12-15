# CC02 描述符取证的修复后 BindOnly 单次执行票

**新票待表决。** 原 V1 唯一尝试已消耗，真实退出码 2，四份具名回证均未出现。同一普通终端内的只读隔离复现表明，原版在回证创建前调用的 `WindowsPrincipal.IsInRole` 在仅有 `TOKEN_QUERY` 的主令牌句柄上返回 `System.Security.SecurityException`。同一主体以 `TOKEN_QUERY | TOKEN_DUPLICATE` 执行原检查，正确得到非管理员。五个源与目录只读 pin 均通过。V1 没有捕获原异常正文，依据为隔离复现和原源码顺序。 [原始回证及对照](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_BINDONLY_FAILURE_AND_R62_LOADER_DIAGNOSTICS_V1.json)

## 冻结输入和改动

| 对象 | 字节 | SHA-256 |
|---|---:|---|
| [Coordinator V2](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_DESCRIPTOR_ADMISSION_V2_ENTRY_HOST_V2.ps1) | 35753 | `bbdbd886d89534c04be89ce608e4b32b368bee619c6a2b1f0626851d2d463dc1` |
| [Supervisor V3](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_SUPERVISOR_V3.ps1) | 21847 | `335f3ea203b591069a9c7c94a6fe0f78e25c81dd148477be6a04cbc7114926a6` |
| [Runner V5](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_RUNNER_V5.ps1) | 79104 | `162d515aaa1294a3ca9ff5b03afef5cc83bb79bf2ba067f5cf7cd10d3a6567fc` |

Coordinator V2 为主令牌角色检查请求必要的 0x000A，范围不含授予、调整或模拟其他身份。前置失败额外写入协调者独立 stderr，只包含固定阶段和 HRESULT。Supervisor V3 修复相同 API 的令牌句柄权限，BindOnly 分支只核其来源。两个子宿主在停止帧处结束，未调用 Supervisor 的取证分支和 Runner。旧入口及旧监督器保留原字节。两份后继稿已通过 PowerShell AST、内嵌 C# 和拒绝门差异检查。V2 的实际普通主令牌绑定以只读调用确认通过，实际跨完整 UAC 启动、相互可见性和收尾留待单次资格验证。

本地 PowerShell 映像 SHA-256 为 `2a6769a3330dc1084d0154bfde7d164ab750ca7f700f313f9d417c1be78b2233`，仍使用原目录、同一普通账户和既有受保护 Probe V3。不发布新内容到保护目录。原 [BindOnly V1 执行票](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_DESCRIPTOR_ADMISSION_V2_ENTRY_EXECUTION_PACKAGE_V1.md) 的两路、真终态、持有者和失败停止要求沿用，其命令、次数和 ID 仅对旧尝试有效。

## 唯一执行和证据边界

入口控制台已现场观察为会话 1，普通账户，未提升，输入和输出均未重定向。一次 Coordinator 启动，最多一次正常 Windows UAC 请求创建提升 worker、最多一次创建普通 Supervisor。UAC 由实际管理员在本机处理。最多创建下列四份本地回证，使用固定新 ID `4532e6ed303544efa3f172811f00533f`，同名、异常或所有权不明即停。

```text
CC02_DESCRIPTOR_ADMISSION_V2_4532e6ed303544efa3f172811f00533f.binding.json
CC02_DESCRIPTOR_ADMISSION_V2_4532e6ed303544efa3f172811f00533f.stdout.bin
CC02_DESCRIPTOR_ADMISSION_V2_4532e6ed303544efa3f172811f00533f.stderr.bin
CC02_DESCRIPTOR_ADMISSION_V2_4532e6ed303544efa3f172811f00533f.final.json
```

在已核工作目录下，执行以下命令一次。保留占位符 `<本票SHA256>` 到真实审签，以本票完整原文摘要替换。

```powershell
Set-Location -LiteralPath 'D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS'
& 'C:\Program Files\WindowsApps\OpenAI.CodexPrimaryRuntime.v26-1116-1210-0_26.1116.1210.0_x64__3k8sg7r9htsxt\dependencies\native\powershell\pwsh.exe' -NoLogo -NoProfile -NonInteractive -File 'D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\CC02_DESCRIPTOR_ADMISSION_V2_ENTRY_HOST_V2.ps1' -Coordinator -BindOnly -EvidenceId 4532e6ed303544efa3f172811f00533f -EntrySha256 bbdbd886d89534c04be89ce608e4b32b368bee619c6a2b1f0626851d2d463dc1 -LaunchScopeSha256 <本票SHA256>
```

本票登录额度与四阶段运行额度均为零。协调者源码层新增一个可达收尾调用，上界由 61 增至 62，仍低于原 64 硬限。其硬限、另外两端硬限与描述符模式原总上界 612 正常、127 收尾均保持。原二进制留存文件仍受 41,776 字节总上界。直接协调者失败诊断由调度者保存实际标准流，不作为 Supervisor 负载。到达启动命令即消费本票，失败或部分到达均保全实际前缀。成功须有匹配的原进程身份、两路 EOF 与退出、`BOUND_ONLY`、零登录和独立字节校验。

```text
SHA-256=<本票完整原文 SHA-256>
CC02_DESCRIPTOR_ADMISSION_V2_BIND_ONLY_V2_START=APPROVE
```

描述符正式取证、Probe V5 发布、四阶段验证、正式两案、Native Job 与定向回归仍按其各自资格、执行票和签发时序推进。历史 LogonUserW 保持 UNKNOWN（0–1），旧额度为零。
