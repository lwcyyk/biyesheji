# CC02 环境准备交接与单次启动入口 V2

**环境准备范围已批准，等待实际 Windows 管理方实施。** 本轮只读查询确认当前令牌为 `小豆子\a1887`、未提升，专用账户及隔离根均不存在。消息中的 WINDOWS_ADMIN 仍是填写提示。自动调度为 `paused`，本轮按普通消息推进。准备仍使用原 V2 批准，无需重新表决。

沿用已锁定的 40,427 字节验证稿及其静态验收。前一版准备说明有四处路径文字缺少分隔符，本版给出可直接使用的绝对路径。前一版保持原字节，其第五节单次服务启动申请继续适用。 [现有 V2 准备批准范围](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_WINDOWS_HOST_QUALIFICATION_DECISION_BUNDLE_V2.md) · [旧准备记录与服务启动申请](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_PREPARE_AND_LAUNCH_READINESS_V1.md)

## 一、管理员一次办理

由实际管理方在一次提升的本地管理会话内按下列顺序办理。依照现有准备批准，只创建一个标准账户和六个空目录。

1. **确认会话和目标。** 登记执行人的姓名或账户、管理角色、主机和时间。确认当前令牌的管理员组确实启用。只读核 `C:\` 和 `C:\ProgramData` 的现有卷、File ID、DACL 及普通 a1887 的有效权限。检查 `G2CC02SlotV1` 和 `C:\ProgramData\G2-CC02-SlotQualification-V1` 均未占用。现有事实显示 ProgramData 允许普通账户创建同名子目录。因此检查只能作为前置，随后创建 API 仍须报告本次独占新建。已有同名、源身份变化、重解析或父链权限冲突均停止。 [原父链回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_PREPARE_AND_LAUNCH_READINESS_V1.md)
2. **创建账户一次。** 在 Windows 本地账户管理入口或已获准的 `New-LocalUser` 中只创建 `G2CC02SlotV1`。管理方在本机受信入口处理凭据。取回新 SID、启用状态和组成员。若现有登录策略或组边界不满足标准账户条件，登记差异并保留现场。此步无需登录新账户或加载 profile。
3. **创建时设置 ACL，按表创建六个目录。** 使用管理员既有工具的 `CreateDirectoryW(路径, SECURITY_ATTRIBUTES)` 或等效的排他新建操作。为每个目录在创建时提供保护 DACL，管理主体为 SYSTEM 或 Administrators，两个普通主体按表获取最小权限。先创建根，再依次创建五个直接子目录。每次创建后持同一只读句柄核路径、实际 File ID、所有者和 DACL。返回 `ERROR_ALREADY_EXISTS` 即停止，保全已成功对象。若工具只能先按默认 ACL 建立，再接管并改 ACL，则先换用支持原子新建的现有管理入口。 [CreateDirectoryW](https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-createdirectoryw)

| 唯一路径 | 独立账户 | 普通 a1887 |
|---|---|---|
| `C:\ProgramData\G2-CC02-SlotQualification-V1` | 穿越、读属性、READ_CONTROL。 | 同左。 |
| `C:\ProgramData\G2-CC02-SlotQualification-V1\tool` | 穿越和元数据读取。未来保护稿只读。 | 同左。 |
| `C:\ProgramData\G2-CC02-SlotQualification-V1\staging` | 穿越、元数据读取及本区合成暂存新建和必要改名权。父删权只限本目录，禁止继承到发布或案槽。 | 穿越、读属性、READ_CONTROL。 |
| `C:\ProgramData\G2-CC02-SlotQualification-V1\published` | 穿越、元数据读取及合成发布所需的目标新增文件权。 | 具名合成发布物只读，目录可查询和穿越。 |
| `C:\ProgramData\G2-CC02-SlotQualification-V1\authority` | 穿越、元数据读取及合成案槽的排他新建和回读。 | 具名案槽只读，目录可查询和穿越。 |
| `C:\ProgramData\G2-CC02-SlotQualification-V1\verifier` | 穿越、元数据和后续已审证据只读。 | 同左。管理员保有独立写入权。 |

4. **在同一会话汇总回证。** 用下表回传非秘密字段。现有父链只读检查，不改 ACL。用实际普通 a1887 令牌核准许读取、穿越，以及六个新目录拒绝新增文件、子目录、DELETE、FILE_DELETE_CHILD、WRITE_DAC、WRITE_OWNER。核管者对 verifier 的这些写权限也须拒绝。可先用新账户 SID 做案前访问推演，标明证据类型。实际标准主令牌仍由后续获准启动确认。最后确认六目录为空。若任何阶段只完成一部分，回传实际 SID、File ID、原错误码及完成前缀，保留现场，不按名称删除或补跑。 [FileIdInfo](https://learn.microsoft.com/en-us/windows/win32/api/winbase/ns-winbase-file_id_info) · [AccessCheck](https://learn.microsoft.com/en-us/windows/win32/api/securitybaseapi/nf-securitybaseapi-accesscheck)

### 最小回证

| 条目 | 回传字段 |
|---|---|
| 管理方 | WINDOWS_ADMIN、角色、主机、时点、提升检查结果。 |
| 新账户 | 账户名、实际 SID、启用、现有组及登录策略结论。无 profile。区分按 SID 推演与实际令牌观测。 |
| 八个目录对象 | `C:\`、`C:\ProgramData` 及上述六目录，逐个给实际路径、同柄卷号原 8 字节、128 位 File ID、无重解析、所有者和保护状态。提供 OWNER/GROUP/DACL 自相对描述符 SHA-256，附可复核的 SDDL 或原描述符的有界表达。六目录均标明本次新建结果与空目录复核。 |
| 有效访问 | 普通 a1887 的实际身份及父链和六目录各具名准许与拒绝结果。独立账户对 verifier 的拒绝及各路径所需权限，先推演则注明启动后待实证。 |
| 结清 | `seclogon` 实际状态、零保护副本和正文文件、未执行验证稿。若为部分完成，列尚缺对象、结果码及保全状态。 |

## 二、选定入口及职责

**选定保管阶段使用原生 `CreateProcessWithLogonW` 入口。** 实际管理方在已获权的本地启动入口提供账户身份。其本次仍未确认，入口未试跑。

- **ObserverBefore 与 ObserverAfter。** 获准普通宿主在原 a1887 非提升主令牌下直接创建目标进程，留原进程句柄。通过获准通道向管理员核验方转交原始输出和同一真实进程的出口证据。
- **Writer 与 Recovery。** 通过 `CreateProcessWithLogonW` 固定本地专用账户和绝对应用名 `C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe`。`dwLogonFlags=0`，提供受控的 Unicode 环境块与本地工作目录。现有桌面和登录权限须先具备。在每次获批的实际 argv 中使用 `-NoLogo -NoProfile -NonInteractive -File` 及固定的保护稿 `C:\ProgramData\G2-CC02-SlotQualification-V1\tool\CC02_SYNTHETIC_SLOT_QUALIFICATION_PROBE_V1.ps1`。`-NoProfile` 跳过 PowerShell 启动脚本，Windows 用户 profile 由登录标志和环境的实际回证另证。可信本地入口处理凭据，argv、回证和外传信息排除凭据。 [CreateProcessWithLogonW 合同](https://learn.microsoft.com/en-us/windows/win32/api/winbase/nf-winbase-createprocesswithlogonw)
- **原进程与流。** 创建者持有 `PROCESS_INFORMATION.hProcess`、核对 PID、创建时刻、映像来源和实际标准令牌。如启动形态使用挂起，先核准所需令牌及管道再恢复一次。为 stdout 和 stderr 各分配有界独立读端，确认传给目标的标准柄及父端写副本关闭，双路各等真实 EOF。以同一原句柄完成等待、真实退出码和终止时点读取。保存完整拥有关系和清理结果。独立监督者按同一 Windows 启动实例和单调窗负责截止及不确定状态。外层 `runas` 进程的退出码不能替代目标的原句柄终态。
- **独立封存。** 实际管理方先封存 `initial.json`。ObserverBefore 真实结束后封存原 stdout，Writer 真实结束及同物回读、实际目录同步后，封存原 stdout 及 `restart.json`。对两路 EOF、接收边界及所有权逐项取证，保护两份末阶段原始诊断及终结记录。当前只审同一次 Windows 启动下的新进程恢复。阶段扩展、系统重启和发布均待相应独立决定。始终保留 UNKNOWN 的已见前缀，禁止继续发起或重跑。

此入口依赖 Secondary Logon。该机仍为 Manual/Stopped。沿用原服务申请的唯一动作，实际管理方确认窗口与原状态后，最多执行一次 `Start-Service -Name seclogon` 并记录 Running 回证。启动类型、ACL、登录策略、桌面权限及停止服务均不在该独立决定内。 [Windows Internals 第 3 章进程创建](https://www.oreilly.com/library/view/windows-internals-part/9780133986471/ch03.html) · [Microsoft Run As 服务条件](https://learn.microsoft.com/en-us/troubleshoot/windows-server/shell-experience/use-run-as-feature)

## 三、R2 合账与最小调整

在受信外层保留解释器的只读固定句柄，首次读完并核 SHA 后以同一受保护对象的物理身份承担后续外层验源。验证稿的工程正本只读一次，该字节流同时计算锁定摘要和发布副本的输入。真正发布后另付一次对保护副本的同物独立正文回读。这三项分别是 495,616、40,427、40,427 字节。保留原稿内四角色各自的验源读取，并保留独立证据收件和原诊断读取。来自历史文件的旧摘要只能作比对，实际区间的源保护仍需独立确认。

已知外层请求为 **576,470 字节**。旧表只包含前两项的差额是 11,755 字节，补入真实保护副本回读后，合并同一责任的重复读取，**相对原 512 KiB 外层正常片仍至少差 52,182 字节**。这是其余外层元数据、启动、见证、管道费用前的实数。 [40,427 字节冻结验证稿](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_QUALIFICATION_PROBE_V1.ps1)

| 角色 | 正常片脚本明示读取计费上界 | 正常片脚本明示调用上界 |
|---|---:|---:|
| ObserverBefore | 644,019 | 146 |
| Writer | 644,358 | 155 |
| Recovery | 677,290 | 171 |
| ObserverAfter | 732,646 | 234 |
| 合计 | **2,698,313** | **706** |

公共前置每阶段上界为 605,107 字节、106 次。计入自身时间和映像元数据、固定解释器读取、八目录、initial 正本与 verifier 权限检查及 40,427 字节保护稿。每条额外管理记录最多 18,488 字节、12 次，包括 8,192 字节正文、句柄元数据、安全描述符及五项有效权限。普通目录访问另计 38 次和 38,912 字节。两个合成正文固定上界为 7 和 52 字节。其他项按脚本顺序计入打开、身份取证、ACL 检查、已发失败读取、两次竞争认领和一次复核认领。失败正常前缀不超过对应角色的上界，关闭及失败收尾仍在原预留单列。该表只覆盖冻结脚本中 `Use-Budget` 的显式账，未假定外层和系统隐式操作已计完。 [脚本的显式计量与上下文](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_QUALIFICATION_PROBE_V1.ps1:167)

**最小调整只重分配正常片。** 维持整套上限 4 MiB / 1,024 次，以及尾部 512 KiB / 128 次，保持验证稿原字节。由外层冻结共同账时，按上表把四阶段的正常请求合计压到其源码上界，原单脚本守卫仍保留。外层正常片可用 **971,703 字节 / 190 次**。支付 576,470 字节的固定读取后，最多还有 **395,233 字节** 给其余外层正常动作。若其余动作经证费用为 X 字节，外层含固定读取的正常调用为 N 次，则对原外层正常片的最小调拨为 `52,182 + X` 字节及 `max(0, N - 80)` 次。X 不得超过 395,233，N 不得超过 190。依照实际启动入口补完整明细后才可冻结，超出则按实际数报告，不增加原总限。正常片尚未用了的量不能填报成已支出。

## 四、现有服务决定及运行申请前置

提交已有独立服务决定时使用原申请摘要，只覆盖一次既定启动：

~~~text
SHA-256=ce672dc9d74c68d2944cd545b9a81aebc77d3f2d5d72568d84ca1e344fa684e9
CC02_SECONDARY_LOGON_START=APPROVE | REJECT | REQUEST_REVISION | UNDECIDED
WINDOWS_ADMIN=<实际管理方及角色，不填凭据>
~~~

执行还需管理方在实际窗口核对应状态，且其权限能完成该动作。准备批准不能代替这项服务决定。

单次运行申请仍缺实际准备回证、具名启动器及非秘密 argv、受到保护的验证稿副本及身份，以及外层计费与超时收尾闭合。收齐后，下一份可表决申请将绑定 `D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\CC02_SYNTHETIC_SLOT_QUALIFICATION_PROBE_V1.ps1` 的已有摘要、实际保护副本、四阶段命令、单次额度和失败保全。本轮仅交付说明，无账户、目录、ACL 或服务变更，未发布保护副本、运行验证稿、重启 Windows 或重跑 V3。
