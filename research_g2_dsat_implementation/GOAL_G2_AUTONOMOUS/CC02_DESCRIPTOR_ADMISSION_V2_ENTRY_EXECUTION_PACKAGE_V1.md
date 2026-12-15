# CC02 描述符取证 V2 入口执行包 V1

**可表决项仅为一次启动与活体绑定，使用 `-BindOnly`。** 本轮未执行此包。当前观测会话是普通令牌且输入已重定向，因此交互驻留和登录票保持待审。静态源码批准 SHA-256 为 `a8590f686767567fc6032f4cc3833d9a797be019a0eb8b831acab4ba82272b87`。历史登录仍为 UNKNOWN（0–1），可补发额度为零。

## 已冻结来源

| 对象 | 字节 | SHA-256 |
|---|---:|---|
| [入口 V1](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_DESCRIPTOR_ADMISSION_V2_ENTRY_HOST_V1.ps1) | 35020 | `8b8fd92abc00dcd6398993f79e465385f49e6984b124bffdd440df0605b28def` |
| [Supervisor V2](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_SUPERVISOR_V2.ps1) | 21630 | `424c6056d2f15a173b8a53e7fdca3bc6c8b7cac8c969d77b9d27d2db67f502cd` |
| [Runner V5](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_RUNNER_V5.ps1) | 79104 | `162d515aaa1294a3ca9ff5b03afef5cc83bb79bf2ba067f5cf7cd10d3a6567fc` |
| [现有保护副本 Probe V3](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_DESCRIPTOR_ADMISSION_V2_PREBIND_RESULT_V1.json) | 43764 | `0a9793fb51d2c548135be7313abf4ed20ccd75f2ff569378dbc452bd107c4968` |
| 本机 PowerShell 7.6.9.500 映像文件，路径见下方 argv | 301360 | `2a6769a3330dc1084d0154bfde7d164ab750ca7f700f313f9d417c1be78b2233` |

协调者在启动子进程前固定工作目录、入口和三份脚本、解释器的只读固定句柄。Probe 启动前重新核实际卷号与 File ID 合并值 `b15eeaec8deaec5ee28d0500000053030000000000000000`，以及保护描述符摘要 `1bb4931a8c75733b4ac5bf2c1de6a2c62710e494bbe250af7443aa05356ec571`。

## 决定一　启动并绑定一次

实际主体为本机普通 `小豆子\a1887`，SID `S-1-5-21-3999791725-3004789629-844009965-1001`。以该账户的非提升令牌启动协调者一次。协调者经本机正常 UAC 请求启动同账户提升 worker 一次，并启动普通 Supervisor 宿主一次。UAC 须由本机管理员按实际 Windows 流程确认。现有会话若无法向实际管理员呈现 UAC，则停在启动前。进程和原句柄均固定到同一次命令和本包唯一 ID。

下列 `<本包SHA256>` 只替换为表决时本文件的完整 SHA-256。它是本包的保留占位符。工作目录为 `D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS`。本票只允许保留 `-BindOnly` 的精确 argv。

```powershell
& 'C:\Program Files\WindowsApps\OpenAI.CodexPrimaryRuntime.v26-1116-1210-0_26.1116.1210.0_x64__3k8sg7r9htsxt\dependencies\native\powershell\pwsh.exe' -NoLogo -NoProfile -NonInteractive -File 'D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\CC02_DESCRIPTOR_ADMISSION_V2_ENTRY_HOST_V1.ps1' -Coordinator -BindOnly -EvidenceId 326dac2b162d4a4187697722ba52dd0c -EntrySha256 8b8fd92abc00dcd6398993f79e465385f49e6984b124bffdd440df0605b28def -LaunchScopeSha256 <本包SHA256>
```

实际两个子进程均使用以上映像和入口的绝对路径。worker 使用 Windows `runas` 及 `-NoLogo -NoProfile -File <入口路径> -Child Worker -EvidenceId 326dac2b162d4a4187697722ba52dd0c -OwnerPid <协调者PID> -OwnerCreated <协调者FILETIME>`。普通监督者使用 `-NoLogo -NoProfile -NonInteractive -File <入口路径> -Child Supervisor -EvidenceId 326dac2b162d4a4187697722ba52dd0c -OwnerPid <协调者PID> -OwnerCreated <协调者FILETIME>`，父进程重定向两条标准输出。由实际原进程句柄取 PID、十进制创建 FILETIME、映像、主令牌 SID、提升状态及 worker 的 SeImpersonatePrivilege。两条入口管道均用实际端点 PID 互认。普通宿主还核继承的 stdout 和 stderr 确为同步管道后才发 READY。

绑定后发送停止帧，两臂在 Supervisor V2 与 Runner V5 的取证入口前退出。额度为 0 次 LogonUserW，0 次四阶段子进程。原 PID 仅作本次实柄回证，关闭后不能用于登录。UAC 等待最多 30 秒，双管道接入用同一个 12 秒等待窗口，入口确认帧各最多 2.5 秒。同步 OS 操作迟返按 UNKNOWN 记，UAC 结果不明仅消耗原一次请求。传输失败保留已收到前缀，收尾不杀进程、不重发。由两路收集任务排空后再用原句柄观察实际退出，缺 EOF 时只做零等待。

唯一授权的新证据是以下四个 `CREATE_NEW` 文件，位于上述工作目录。已有同名路径或写入效果不明时保留本次前缀并停止。

```text
CC02_DESCRIPTOR_ADMISSION_V2_326dac2b162d4a4187697722ba52dd0c.binding.json
CC02_DESCRIPTOR_ADMISSION_V2_326dac2b162d4a4187697722ba52dd0c.stdout.bin
CC02_DESCRIPTOR_ADMISSION_V2_326dac2b162d4a4187697722ba52dd0c.stderr.bin
CC02_DESCRIPTOR_ADMISSION_V2_326dac2b162d4a4187697722ba52dd0c.final.json
```

```text
SHA-256=<本执行包实际 SHA-256>
CC02_DESCRIPTOR_ADMISSION_V2_BIND_ONLY_START=APPROVE
```

## 决定二　描述符取证，保持待审

需先有可操作的本机非重定向普通控制台，批准驻留启动，并提供同一次驻留中仍在场的两个实际进程。当前工具会话的输入重定向，无法承担人工启动门。只读观测支持候选账户和安装映像，缺实际驻留的 PID／FILETIME、令牌和就绪回证。决定一的已退出进程和其它历史 PID 均不进入本次登录执行票。

下列两组内部命令的静态参数已冻结。动态量来自同一活动的 `binding.json`，`<binding-sha256>` 指该精确文件字节的摘要。实际票登记绑定摘要及当时的两组 argv。协调者只有在原普通控制台收到绑定该摘要的独立批准后才发送一次激活帧。Supervisor 收到对端信息后才开始它的 120 秒控制窗口；worker 在两条数据管道就绪后返还 READY，收到单次激活帧后才调 Runner。双向身份由脚本已有两端真实 PID 校验和原生登录前独立 ACK 完成，管道就绪查询本身只证明存在。

```powershell
& 'D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\CC02_SYNTHETIC_SLOT_SUPERVISOR_V2.ps1' -Mode Admission -EvidenceId <同一次ID> -WorkerPid <提升worker PID> -WorkerCreated <worker十进制FILETIME> -WorkerImage 'C:\Program Files\WindowsApps\OpenAI.CodexPrimaryRuntime.v26-1116-1210-0_26.1116.1210.0_x64__3k8sg7r9htsxt\dependencies\native\powershell\pwsh.exe'
& 'D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\CC02_SYNTHETIC_SLOT_RUNNER_V5.ps1' -DescribeAdmission -ProbeSha256 0a9793fb51d2c548135be7313abf4ed20ccd75f2ff569378dbc452bd107c4968 -ProbeLength 43764 -OrdinaryHostPid <Supervisor PID> -OrdinaryHostCreated <Supervisor十进制FILETIME> -OrdinaryHostImage 'C:\Program Files\WindowsApps\OpenAI.CodexPrimaryRuntime.v26-1116-1210-0_26.1116.1210.0_x64__3k8sg7r9htsxt\dependencies\native\powershell\pwsh.exe' -EvidenceId <同一次ID> -AdmissionApprovalSha256 <binding-sha256>
```

待审执行范围最多调用一次本机 `G2CC02SlotV1` 的 `LogonUserW`。Runner 的安全提示仅在提升本机交互终端出现。实际执行票生效后才允许输入批准内容，口令仍只通过 Runner 自身安全提示输入。取证结果最高为三个候选描述符 `CANDIDATE_ONLY`。实际释放发出后缺完备回证时保持 UNKNOWN（0–1），本次即停止。正式 Commit 后的独立启动顺序、占槽、ACL 变化、发布和四阶段执行均留原授权边界。以下决定项待具名新执行票签发。

```text
SHA-256=<实际活体绑定后的取证执行票摘要>
CC02_SYNTHETIC_SLOT_DESCRIPTOR_ADMISSION_V2=APPROVE
```

## 入口和收集器增量账

| 源码责任 | 正常调用守卫 | 收尾调用守卫 | 正常请求读 | 收尾请求读 |
|---|---:|---:|---:|---:|
| 协调者、双路收集、封存 | 160 | 64 | 1,048,576 | 420,000 |
| 提升 worker 接线 | 200 | 6 | 8,192 | 0 |
| 普通监督者接线 | 60 | 6 | 8,192 | 0 |
| 新增小计 | 420 | 76 | 1,064,960 | 420,000 |
| 合并现有描述符脚本后 | **612／896** | **127／128** | **1,200,128／3,670,016** | **520,048／524,288** |

协调者逐路径上界为正常 158 次、收尾 61 次。五个固定源共 32 次有界读取。收尾计入每流最多 16 次读及 EOF 请求、两个入口关闭、等待任务及取消、两份真实退出最多六次、最后写与同步、源句柄和证据文件关闭。stderr 上界 8,192 字节，stdout 17,200 字节，两路各另留一字节越界观测。读请求含碎读最坏 406,304 字节，尚计同柄退出元数据 72 字节。收集区显式数组 25,394 字节；四份耐久回证共至多 41,776 字节。写入效果未知时不覆盖已发出的前缀。Runtime 与 OS 隐式句柄、工作集及实际取消完成仍由现场回证确认。

本表为描述符取证的计费上界。当前可决的只读绑定模式由语法和帧顺序排除两份旧取证脚本，实际登录相关子预算为零。四阶段运行另行核算，其原收尾上界 128 次无余量。守卫内的时间、次数和来源检查均通过静态核验，尚无新入口运行回证。
