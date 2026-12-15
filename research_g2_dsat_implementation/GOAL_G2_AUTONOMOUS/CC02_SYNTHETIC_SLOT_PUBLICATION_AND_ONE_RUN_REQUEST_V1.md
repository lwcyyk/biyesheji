# CC02 保护副本发布与单次合成运行申请 V1

**源码显式 R2 账静态闭合。发布与运行当前均未执行。** 发布可作为独立决定。单次运行申请需将实际发布回证、真实普通宿主、文件描述符参数和外层监督入口绑定后再生效。原验证稿 V2 和监督器 V1 保持原字节。调度保持 paused。

| 源码 | 字节 | 冻结 SHA-256 |
|---|---:|---|
| [验证稿 V3](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_QUALIFICATION_PROBE_V3.ps1) | 43764 | `0a9793fb51d2c548135be7313abf4ed20ccd75f2ff569378dbc452bd107c4968` |
| [监督器 V2](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_RUNNER_V2.ps1) | 49414 | `58d31505af2483dda531aca33e4c849a7769aae4b4be56011d1b976770fde02a` |

两份新源的 PowerShell 语法、范围和顺序检查通过。监督器的互操作声明仅在内存中编译作类型检查。模式、命令和实际原生调用均未运行。沿用已准备目录和服务回证。 [目录准备](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_ADMIN_PREPARE_ACTUAL_RESULT_V2.json) · [服务回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SECONDARY_LOGON_ACTUAL_RESULT_V1.json)

## 一、R2 差额与失败路径

| 项目 | 实际减少或显式补计 | 差额 |
|---|---|---:|
| 四阶段的解释器和保护稿 | 每阶段解释器读 31 次降到 8 次，稿件读 3 次降到 1 次。保留每阶段的同柄完整散列 | −100 |
| 验证稿的同描述符、同角色权限组 | 11 份管理记录，每份 5 次降至 1 次。四次 verifier 权限核查，每次 6 次降至 1 次。两个普通阶段的目录检查，每次 38 次降至 7 次。两份发布／案槽叶权限组，每份 5 次降至 1 次 | −134 |
| 验证稿补全显式资源 | 四次身份读取和 15 次竞态生命周期操作 | +19 |
| 监督器普通令牌 | 保留核验过的原主令牌，省去一次复制和三次复核调用 | −4 |
| 监督器的同一叶 ACL 回证 | 两种令牌合并权限检查 16→2。转换前后的同柄 File ID、长度、DACL 与内容摘要照核，省去同柄的路径和重解析属性复查 | −16 |
| 三目录同步 | 用已固定的三个原句柄复核 File ID 和 DACL 后同步。免三次重新打开、三次句柄关闭，以及六次路径与属性复查 | 正常 −9，关闭 −3 |
| 监督器补全显式资源 | 启动前 3 次。每阶段为短读、任务和等待比旧最低计数多预留 9 次。成功路径 43 次例行关闭列入正常段 | +82 |

同一权限组只在非空、非回调且全为允许 ACE 的 DACL 中使用 `MAXIMUM_ALLOWED`，随后核请求的各单一具体位。其他 DACL 停止。显示原路径消失、跨阶段同物与独立令牌观测保持。四阶段探针正常上界为 82、133、126、150，合计 491。外层分别是前置 84、四阶段及回执 124、后续封存 9、单叶 ACL 18、目录同步 9、正常关闭 43，合计 287。正常段上界 **778／896**，余 **118 次**。 [AccessCheck 接口](https://learn.microsoft.com/en-us/windows/win32/api/securitybaseapi/nf-securitybaseapi-accesscheck)

四阶段探针收尾上界为 19、28、25、25，合计 97。每阶段计实际句柄结构下的失败额外关闭、身份释放及最终标准输出四次。Writer 另计两份等待句柄、两份工作管道对象、运行空间池和屏障的六次释放。外层收尾为已持对象最多 14、当前未结束操作的关闭最多 9、日志句柄关闭 1、最后日志写与同步 2、最终标准输出 4，合计最多 30。证明上界 **127／128**，外层硬守卫 31 保留一格。失败路径在第一次不能证实时停止向下一阶段发起。已发调用确实计入，异常清理最多进入一次。已经发出的写入无自动重放。

stdout 每阶段最多四次读取，stderr 每阶段最多五次。原生 `ERROR_BROKEN_PIPE` 且没有返回字节才登记 EOF。零字节成功、碎片超限或晚返回保留已观察前缀并停止。通过阶段的 stderr 正文为空，所以最坏仅最后的首失败阶段用足 stderr 的五次。正常显式读上界为探针 **2,576,493 字节**、外层 **812,666 字节**，总 **3,389,159／3,670,016**。512 KiB 收尾读量继续保留，4 MiB／1,024 次总限保持。上述证明涵盖明示文件、元数据和进程操作。OS 与 CLR 隐式工作依原 V2 单列，不能据此登记为已实测。 [原 V2 计量口径](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_WINDOWS_HOST_QUALIFICATION_DECISION_BUNDLE_V2.md)

## 二、独立发布决定

实际 Windows 管理方只可将上述 V3 原字节以 `CREATE_NEW` 发布至 `C:\ProgramData\G2-CC02-SlotQualification-V1\tool\CC02_SYNTHETIC_SLOT_QUALIFICATION_PROBE_V3.ps1`，最多一次尝试。发布前核固定目录身份和保护 DACL，禁止接管同名文件或重解析路径。以原稿一次正文读承担来源核验和写入。保持权限合格，包括 SYSTEM／Administrators 的管理权和普通 a1887／保管账号的只读权。收尾按实际同一物理对象回读字节与 SHA、卷和 File ID、无重解析、DACL 及有效只读权限后关闭。只提交实际非秘密证据。此项不创建案槽、首封存或启动监督器。涉及历史 V1/V2 的路径保持原样。

若同一记账范围合并发布与成功运行，发布候选分得现有余量中的最多 64 次正常调用、128 KiB 明示读取，含两个 43,764 字节全文读及元数据。有成功回证的发布关闭计正常段。普通预算合计最多 842 次／3,520,231 字节。发布失败分支只允许已见前缀和最多 8 次／32 KiB 的收尾，并无后续运行。使用发布工具的实际计费须在动作前证成此界。

## 三、单次运行的冻结项

- 固定实际工具副本、Runner V2 来源、普通 a1887 原主令牌的进程 ID、创建时刻和映像路径，明确现有 Windows 权限能提供该普通入口。保留同一实际进程句柄与标准句柄白名单。保管角色使用 `CreateProcessWithLogonW` 的 `dwLogonFlags=0`，环境显式提供，不加载用户 profile。凭据只走本机安全提示。
- 非秘密参数冻结 `ProbeSha256`、`ProbeLength`、`StagingSd`、`PublishedSd`、`ClaimSd`、`OrdinaryHostPid`、`OrdinaryHostCreated`、`OrdinaryHostImage`。执行票 SHA 由经认证的真实审批提供，命令中的字符串本身没有授予权。两组工作窗及外层 30 秒截止分别核定。需要实际能保有原进程句柄和保全未知 IO 的独立监督者。
- 一套四阶段，零重跑。Writer 真实退出及双 EOF 是唯一单叶 DACL 转换的前提。转换仅作用于同一个 `published\SYN_A.raw`，在同一物理句柄上封存前后 DACL、卷、File ID 和内容摘要。确认目录同步及独立 restart 封存后才可发起 Recovery。其余目录、ACL、系统配置、服务启动类型与历史文件保持原状。
- 失败只保留已有确切前缀。若未完成原生调用或句柄交回不能判定，停止启动，记录 UNKNOWN，保留现场且不重复发起。此范围只验证同一 Windows 启动实例下的进程重建。正式原件、系统重启和原 V3 历史实验均在范围外。

运行仍需填入实际发布与入口证据，当前不接受空值作可执行参数。两项可独立表决，运行项须绑定补齐后的实际命令及附件。

~~~text
SHA-256=<本申请完整 SHA-256>
CC02_SYNTHETIC_SLOT_PROTECTED_COPY_PUBLISH=APPROVE
~~~

~~~text
SHA-256=<本申请及冻结的运行附件完整摘要>
CC02_SYNTHETIC_SLOT_ONE_RUN=APPROVE
~~~

本轮只写修订源码与本申请，未读取口令、执行源、启动合成进程、发布副本、转换 ACL 或重跑 V3。
