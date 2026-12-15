# CC02 合成槽环境准备清单与启动入口审查 V1

**V2 环境准备获批，待实际 Windows 管理方执行。单次合成运行尚未具备申请条件。** 本轮按普通消息完成核对，自动调度为 `paused`。新账户、准备目录和保护副本均无实物。本轮没有环境写入或验证稿执行。

## 一、决定与静态记录更正

| 对象 | 核对结果 |
|---|---|
| 环境准备 | `CC02_SYNTHETIC_SLOT_PREPARE=APPROVE`，绑定 V2 SHA-256 `9bf340bd918b94e316280e1cc7f1b2af5a6c2c613d45120b728c1222ed9c7d6e`。本会话用户消息 `01a1fc38-563e-77d0-8fd0-2c9a6ccf052b`，轮次 `01a1fc38-5399-7361-9c17-ee53885834bc`。`WINDOWS_ADMIN` 当前为填写提示，实际实施人的姓名或账户及角色尚未登记。 |
| 验证稿 | 实际 **40,427 字节**，SHA-256 `0df8f486483a4282617b94300f50ad1a016f52114739711da8cff8fd498936cf`，与旁路复核及上一轮解析器原始输出一致。上一轮答复写成 40,463，差 36 字节，属于记录笔误。此次只更正报告，源码原字节保留。 |
| 静态验收 | Windows PowerShell 5.1.26100.9818 与 PowerShell 7.6.9 仅使用 `Parser.ParseFile`，均为 0 语法错误。验证稿仍为 NOT_RUN。V1/V2 摘要、P/S/R62 与四份 V3 原锁均匹配。 |
| 当前操作人 | `小豆子a1887`，SID `S-1-5-21-3999791725-3004789629-844009965-1001`，当前令牌 Administrator 角色检查为 false，非 SYSTEM，无模拟。此令牌停在只读核对。 |

[V2 授权范围](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_WINDOWS_HOST_QUALIFICATION_DECISION_BUNDLE_V2.md) · [验证稿原文件](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_QUALIFICATION_PROBE_V1.ps1) · [历史源码锁](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_TWO_FILE_IMPLEMENTATION_V1_STATIC_ACCEPTANCE.json)

## 二、实际只读回证

C 盘为固定 NTFS。以当前普通令牌和只读对象句柄取得 `FileIdInfo`、OWNER/GROUP/DACL 的自相对原字节及 `AccessCheck`。卷号按句柄返回的原字节顺序记成 16 位十六进制，File ID 为完整 128 位。两个对象均为非重解析目录。下列数据只覆盖当前主机和当前普通令牌，实际准备时重新取证。

| 路径 | 卷号原字节与 File ID | 描述符 SHA-256 | 普通有效访问 |
|---|---|---|---|
| `C:\` | `b15eeaec8deaec5e` / `05000000000005000000000000000000` | `9883229953ef0673df9d964decd6f2363795c46090c20a397a006c4ff7a8c6ea` | 穿越及新增子目录允许，新增文件拒绝。`FILE_DELETE_CHILD`、`DELETE`、`WRITE_DAC`、`WRITE_OWNER` 均拒绝。 |
| `C:ProgramData` | `b15eeaec8deaec5e` / `da010000000001000000000000000000` | `c0811643edc9703aa06642dfe053b7a0c3062cbaba03b6b169bde6962248f6a6` | 穿越及新增文件和子目录允许。`FILE_DELETE_CHILD`、`DELETE`、`WRITE_DAC`、`WRITE_OWNER` 均拒绝。 |

ProgramData 允许普通账户预占新目录名。准备须依赖创建 API 的实际「新建」结果和首次生效的受保护 DACL，不能通过先检查路径不存在，再接管同名目录来验收。当前本地账户表无 `G2CC02SlotV1`，候选根 `C:ProgramDataG2-CC02-SlotQualification-V1` 仍不存在。新账户 SID、实际标准主令牌及六个新目录的回证均为 **UNKNOWN**。

## 三、管理员可执行的最小准备清单

1. **登记执行人和前置。** 由实际 Windows 管理方记录姓名或账户、管理角色、主机及本地时间，使用其已授权的提升会话。核验 V2 摘要、C 盘及父链，使用 `Get-LocalUser` 及字面路径检查同名占用。核父链的真实卷、File ID、DACL 和有效访问。身份、同名、父链变化或重解析结果不符时停在第一次写动作之前。
2. **只创建一个本机标准账户。** 管理方在既有 Windows 受信账户管理入口，使用本地用户管理或 `New-LocalUser` 创建 `G2CC02SlotV1`，按实际机器密码策略在本地处理其凭据。回读新 SID、启用状态、直接与间接组成员关系和既有登录策略。管理员、远程访问组及已有共享组策略均不在本票的修改范围。若实际环境要求附加组、权限或登录策略改动，先登记缺项。此步不借登录或启动获取令牌。实际主令牌仍由以后获批的启动入口回证。
3. **按字面路径新建六个空目录。** 依次使用 `CreateDirectoryW` 或已核等效管理工具，传入在创建时即生效的自相对保护 DACL。只创建下表所列六个目录，每个目录限一次新建。API 返回已存在时停止并保全现场。管理方核定所有者为 SYSTEM 或 Administrators，保护 DACL 禁止继承任何宽的 ProgramData ACE。每个目标最多一份获批保护 DACL，父链 ACL 仅回读。不得在准备阶段创建正文文件或保护脚本副本。 [CreateDirectoryW 的新建与权限语义](https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-createdirectoryw)

| 固定对象 | 保管账户 `G2CC02SlotV1` 的所需权限 | 普通 a1887 的所需权限 |
|---|---|---|
| `C:ProgramDataG2-CC02-SlotQualification-V1` | 穿越、读属性及 READ_CONTROL。 | 穿越、读属性及 READ_CONTROL。 |
| `tool` | 穿越、读属性及 READ_CONTROL。以后已审脚本副本须只读。 | 同左。 |
| `staging` | 穿越、读属性及 READ_CONTROL。限定的合成新建与暂存收尾权，仅作用于本目录及相应合成暂存。 | 穿越、读属性及 READ_CONTROL，不加正文写权。 |
| `published` | 同物发布所需的目标新建、穿越及只读回证权。 | 具名合成发布物只读，目录具备查询与穿越权。 |
| `authority` | 排他新建本案合成槽和读回所需的权利。 | 具名合成案槽只读，目录具备查询与穿越权。 |
| `verifier` | 穿越和只读，管理员负责后继证据。 | 穿越和只读，管理员负责后继证据。 |

SYSTEM 和 Administrators 保管上述目录。普通 SID 在新根六目录上的新增文件、子目录、删除、父删、改 DACL 和改所有者均须拒绝，合成账户对 verifier 的同类修改也须拒绝。核验实际父链授权、所有者隐含权利和有效组。暂存如需父目录删除子项的能力来完成同卷改名，权利仅及暂存目录，禁止继承到发布或案槽。正式获批运行前还须核新叶的创建访问、实际继承及同卷移动后的描述符。验证稿要求搬移前和搬移后描述符匹配同一 `publishedSd`，不得把放宽现有权限作为隐含补救。

4. **提交非秘密准备回证。** 记录管理方身份、账户 SID 和组核对。对 `C:\`、`C:ProgramData` 和六目录，同一只读句柄采集卷号、128 位 File ID、对象种类与无重解析证据、所有者和 DACL 原始摘要，对应保留 SDDL 或自相对描述符的可复核表示。使用 `GetFileInformationByHandleEx(FileIdInfo)` 与 `GetKernelObjectSecurity`，再核有效访问矩阵。可先按 SID 做案前权限推演，标明证据级别。a1887 的现有实际普通令牌可复核其权限。设备上尚未使用的合成账户实际主令牌须在独立获准的真实启动中补验。回证同时记六目录为空、无新 profile、无保护副本及服务状态。若只完成一部分，保留实际新 SID 和 File ID，不按名称删除或自动重试。 [FileIdInfo](https://learn.microsoft.com/en-us/windows/win32/api/winbase/ns-winbase-file_id_info) · [AccessCheck](https://learn.microsoft.com/en-us/windows/win32/api/securitybaseapi/nf-securitybaseapi-accesscheck)

## 四、启动入口如何核定

| 项目 | 可用的接口与必须取得的实际证据 |
|---|---|
| 普通阶段 | 由获准的现有普通执行入口，以 a1887 原 SID 的非提升主令牌进行一次 ObserverBefore 和一次 ObserverAfter。直接创建固定解释器并取得该阶段原进程句柄。实际执行人、会话、标准输入输出权源及向独立核验方交付证据的通道待登记。 |
| 保管阶段 | 候选为受托管理入口调用 `CreateProcessWithLogonW`，两次各一次，取得 Writer 和 Recovery 的 `PROCESS_INFORMATION`。`dwLogonFlags=0`，显式合成受限 Unicode 环境块及本地工作目录，不调用 LoadUserProfile。PowerShell 单独加 `-NoProfile -NoLogo -NonInteractive -File`。命令必须绑定固定系统解释器和以后单独批准的 `tool` 副本。账户凭据仅走实际管理方已有的受信本地输入，验收记录只保留 SID、启动主体、方法、非秘密参数和结果。实际登录权、目标桌面访问、标准流跨令牌有效性及不生成用户 profile 的回证仍待证。 |
| 进程和字节 | 从创建返回保留原进程句柄，查同一对象的 PID、创建时间、映像和实际主令牌。若选挂起创建，真实准入后只恢复一次，线程句柄计费后关闭。独占收集 stdout、stderr 原字节及各自 EOF。原句柄 wait 实际成功后查真实退出码和时间，直到独立回证封存才关闭。简单的 `runas /noprofile` 命令可提供无用户 profile 启动候选，外层 runas 的 PID 或句柄无法承担目标进程观测。 |
| 独立封存 | 受托管理员在实际确认前一阶段退出、原输出、文件身份、同物读回和真实目录同步后，以受保护唯一记录封存 `ordinary-before.json`、`writer.json`、`restart.json`。`initial.json` 绑定准备回证、脚本 SHA 和受信同一启动实例。`after.json` 保留 Recovery 和 ObserverAfter 的原始 stdout、stderr 字节及各自终结回证。恢复仍在本次 Windows 启动中，原退出、同步或证据不明时记 UNKNOWN，并禁止发起后续阶段或重复请求。 |
| 无 Secondary Logon 的备选 | 已有合格管理入口若可使用已受信的本地主令牌，可另审 `CreateProcessAsUserW`。须实际核验原令牌出处、现有赋权能力和桌面操作，禁止新增用户权利以补齐。当前无这条入口的实际边界或可用证据。 |

参考微软对不同 API 的 profile、句柄与会话合同，以及已存同柄观测。此次只核文档和现机的静态路径，未测试启动。 [CreateProcessWithLogonW](https://learn.microsoft.com/en-us/windows/win32/api/winbase/nf-winbase-createprocesswithlogonw) · [CreateProcessAsUserW](https://learn.microsoft.com/en-us/windows/win32/api/processthreadsapi/nf-processthreadsapi-createprocessasuserw) · [Runas](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2012-r2-and-2012/cc771525(v=ws.11)) · [原进程句柄归属](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_PROCESS_REFERENCE_TRANSFER_AND_JOB_CLOSE.md)

### 外层计费仍需闭合

计入保护源的读取、复制和回读、目标角色的启动与句柄、授权入口、四角色证据、管道同步、独立核证、实际关闭和截断前缀。冻结前逐角色按 R1–R8 分账，所有未决发起同样保留费用。每案候选四角色及最多两次系统启动器、4 MiB/1,024 次明示调用、512 KiB 累计写入与共存证据、两段 60 秒及 30 秒结算均沿用 V2。验证稿在 R2 给外层正常段留 512 KiB/80 次，尾部留 128 KiB/32 次。单计外层一次解释器全文 495,616 字节与一次验证稿全文 40,427 字节已需 **536,043 字节**，超出外层正常段 **11,755 字节**。这项差额以两次全文都独立计入同一外层正常段为条件，尚未计启动、回读或证据。冻结时须核准来源连续性、已付合法复用或重新证明额度分摊。隐式 OS 工作与阻塞原生调用的最迟终点也须明示。 [验证稿候选预算](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_QUALIFICATION_PROBE_V1.ps1:63)

## 五、Secondary Logon 独立待审动作

现机 `seclogon` 为 **Manual/Stopped**，已列服务依赖及依赖它的服务均为零。若最终采用依赖 Secondary Logon 的入口，实际管理方在窗口开始前回读状态，然后在独立批准下最多执行一次 `Start-Service -Name seclogon`，确认 Running 与 Manual，记录实际动作、时间及结果。基线或依赖发生变化时停止审签执行。该决定只覆盖这一次服务启动，不包括启动类型变更、账号改变、权限配置或停服务。服务停止或变更须另审。实际窗口站、桌面、用户登录权或执行策略若需系统变更，当前目标和最小差异尚未确定，须列出确切对象、前后状态及影响后另审。 [微软 Secondary Logon 依赖说明](https://learn.microsoft.com/en-us/troubleshoot/windows-server/shell-experience/use-run-as-feature)

此项保持 UNDECIDED。实际入口、管理人和变更窗口确认后，可单独按本清单完整 SHA-256 回复：

~~~text
SHA-256=<本清单完整 SHA-256>
CC02_SECONDARY_LOGON_START=APPROVE | REJECT | REQUEST_REVISION | UNDECIDED
WINDOWS_ADMIN=<实际管理方及角色，不填凭据>
~~~

## 六、单次运行申请的尚缺项

实际管理方先完成第三节并交付回证。实际启动入口须交付主体及标准主令牌、已授权启动器源码或工具版本、非秘密 argv、保护副本长度及 SHA-256 与物理身份、各具名阶段、原句柄和 EOF 收尾、实际保全和完整预算。上述材料齐备后形成一份带 SHA-256 的单次申请。现阶段只有环境准备批准，尚无保护副本发布、服务启动、验证执行或系统重启的授权。本轮的账户创建、目录创建、ACL 变更、服务启动、验证执行、正式原件读取和 V3 重跑均为零。
