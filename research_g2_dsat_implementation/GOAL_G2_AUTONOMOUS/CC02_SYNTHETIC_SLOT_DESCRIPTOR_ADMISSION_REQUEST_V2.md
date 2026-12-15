# CC02 描述符取证 V2 合并申请

**静态源码和具名缓冲账已冻结。首项可表决，仅用于现有活体宿主与入口的只读绑定。** 实际登录票须在入口回证和完整命令均已封存后绑定同一批进程。两项权限独立。

## 固定对象

| 对象 | 文件与源码锁 |
|---|---|
| 提升取证 Runner | [Runner V5](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_RUNNER_V5.ps1) |
| 非提升监督者 | [Supervisor V2](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_SUPERVISOR_V2.ps1) |
| 本次取证的既有保护副本 | `C:\ProgramData\G2-CC02-SlotQualification-V1\tool\CC02_SYNTHETIC_SLOT_QUALIFICATION_PROBE_V3.ps1`，43,764 字节，SHA-256 `0a9793fb51d2c548135be7313abf4ed20ccd75f2ff569378dbc452bd107c4968`，卷与 File ID 合并值 `b15eeaec8deaec5ee28d0500000053030000000000000000` |
| 后续四阶段所需的保护副本 | [Probe V5 源稿](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_QUALIFICATION_PROBE_V5.ps1)。发布和实际物理 File ID 待独立审签。 |
| 实际角色候选 | 普通和提升账户均为 `小豆子\a1887`，SID `S-1-5-21-3999791725-3004789629-844009965-1001`。解释器候选为 `C:\Program Files\WindowsApps\OpenAI.CodexPrimaryRuntime.v26-1116-1210-0_26.1116.1210.0_x64__3k8sg7r9htsxt\dependencies\native\powershell\pwsh.exe`。 |

Runner、Supervisor 与 Probe 的精确字节数、SHA-256 和新组合账见来源锁。旧令牌回证只支持候选映像、同 SID 拆分令牌和原权限组合，历史 PID 无当前启动权源。已发布 V3 只作来源见证，V5 的发布和执行另签。 [来源锁](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/SOURCE_LOCK.json) · [原主令牌证据](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_LAUNCH_TOKEN_READBACK_V1.json) · [V3 实际发布](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_PROTECTED_COPY_ACTUAL_V1.json)

## 事项一　只读绑定实际入口

由 Windows 管理方与实际普通监督者提供同一个新鲜绑定回证。仅从已经存在的指定进程和对象读取下列字段。若尚无满足条件的活体进程或可封存入口，记录缺件并停在登录前。

1. 普通 Supervisor 和提升 worker 的实际 PID、十进制创建 FILETIME、活体状态、最终映像路径与映像来源。分别以实柄核主令牌类型、SID、提升状态和实际权限。普通侧须非提升且具备从实际提升侧可打开的普通主令牌。提升侧须确认 `SeImpersonatePrivilege` 仍启用。两端生命期和源码身份要连续绑定到调度，避免 PID 复用和源码替换。
2. 核 Runner V5、Supervisor V2 及现有保护稿 V3 的固定来源。回读保护稿所在工具目录的物理身份、保护 DACL、原文 SHA-256 和精确长度，并确认承载进程会从被核入的同一路径加载。范围限既有文件和既有两个目标进程。
3. 封存实际外层调度与收集入口的来源、启动 argv、顺序、对象所有权和增量费用。普通侧须提供一条按字节读取的独立回证路径，监督者继承同步 stdout 管道。外层按同一进程句柄验真实退出，异步排空 stdout 和 stderr，再独立持久化实际前缀、EOF、退出码及账本。入口须能在提升 worker 连接前就绪，并满足 Runner 的两秒连接和 ACK 窗口。两侧仅允许一个共享随机的 32 位小写十六进制 rendezvous ID。
4. 将双向对端 PID、入口 ACK、提示 ACK、调用前承诺 ACK、原生返回和有界异常逐个对应到既有回证布局。先验固定头 816 字节，描述符正文至多 16,384 字节，Supervisor stdout 总计至多 17,200 字节。保存 LF 原文或二进制原文及哈希，不经 PowerShell 文本重编码。保留收包截断和最终退出失败的 UNKNOWN。独立收集入口的实际调用、字节、缓冲和关闭先入账，当前该入口无合格的冻结回证。

该票只允许针对指定现有对象提交一次只读绑定回证。接入源码编写、启动进程、占槽、独立回证运行、登录、发布和 ACL 操作均保留原边界。

```text
SHA-256=<本申请实际 SHA-256>
CC02_DESCRIPTOR_ADMISSION_V2_PREBIND=APPROVE
```

## 事项二　一次描述符取证待生效范围

事项一通过后，由同一实际宿主和管理方冻结下列两组 argv 的实际替换值、独立启动与收集器命令及其 SHA-256。进程新建或退出、源码变动、保护副本漂移、任一端超额或独立回证失效，令该次执行票待审。空白字段维持待定。

```text
<已绑定的 pwsh.exe> -NoLogo -NoProfile -NonInteractive -File "<Supervisor V2 绝对路径>" -Mode Admission -EvidenceId <本次 ID> -WorkerPid <提升 worker PID> -WorkerCreated <提升 worker 十进制 FILETIME> -WorkerImage "<提升 worker 已绑定的映像>"
```

在同一经绑定的提升交互宿主内调用 Runner。交互终端必需，口令使用本地 `Read-Host -AsSecureString`，口令及其长度均不得进入 argv、控制帧、日志或回证。

```text
& "<Runner V5 绝对路径>" -DescribeAdmission -AdmissionApprovalSha256 <实际执行票摘要> -ProbeSha256 0a9793fb51d2c548135be7313abf4ed20ccd75f2ff569378dbc452bd107c4968 -ProbeLength 43764 -OrdinaryHostPid <监督者 PID> -OrdinaryHostCreated <监督者十进制 FILETIME> -OrdinaryHostImage "<监督者已绑定的映像>" -EvidenceId <同一 ID>
```

| 描述符单次取证的源码硬上限 | Runner | Supervisor |
|---|---:|---:|
| 正常调用、明示请求读取 | 110 次、131,072 字节 | 82 次、4,096 字节 |
| 收尾调用、明示请求读取 | 31 次、48 字节 | 20 次、100,000 字节 |
| 收尾写入请求 | 16,480 字节 | 100,032 字节 |
| 交互和期限 | 30 秒工作、45 秒绝对截止 | 150 秒绝对截止、含 30 秒收尾 |

这些是两份脚本的源码守卫。签署实际执行票前须另计启动器和封存器。实际 `LogonUserW` 最多 1 次、目标仅为本机 `G2CC02SlotV1`。独立 ACK 后才允许进入唯一调用点。缺原生返回时为 UNKNOWN，历史 UNKNOWN（0–1）保留且可补发额度为零。新的取证只生成 STAGING、PUBLISHED 和 CLAIM 的 `CANDIDATE_ONLY` 值。真实叶子、ACL、角色启动、发布和验证继续分别审批。

下面的决定只在实际入口、完整命令和额度已形成执行票后使用。

```text
SHA-256=<实际入口及单次执行票的完整摘要>
CC02_SYNTHETIC_SLOT_DESCRIPTOR_ADMISSION_V2=APPROVE
```
