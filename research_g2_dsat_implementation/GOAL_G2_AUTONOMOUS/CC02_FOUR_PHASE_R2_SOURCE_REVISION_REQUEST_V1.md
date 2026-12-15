# CC02 四阶段 R2 定长查询源码修订申请

**待研究者批准源码范围。** 本票以既有 Windows 信息查询替换两个原固定读取形状。允许的派生目标只有 `CC02_SYNTHETIC_SLOT_QUALIFICATION_PROBE_V6.ps1` 和 `CC02_SYNTHETIC_SLOT_RUNNER_V10.ps1`，均在本目录。当前保护目录的 Probe V5、旧 Runner V9、Supervisor V3 及历史证据原样保留。申请不授予实际执行、凭据读取、运行票、保护副本发布、ACL、权限或机器配置变更。 [前轮原生对照](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_R2_DESCRIPTOR_READ_QUALIFICATION_V1.md)

## 只读证据和可证伪对照

对两份真实核心文件，用同一原始只读柄以 384 字节查询 `NtQueryInformationFile(FileAllInformation)`。Windows PowerShell 5.1 返回 210 字节，已发布 Probe V5 返回 286 字节，两份的属性和全部标准信息均等于原分项结果。原 `FileIdInfo` 另取，分别为 `b15eeaec8deaec5e325c2200000001000000000000000000`、`b15eeaec8deaec5e167b23000000e0000000000000000000`。将同次只读容量限制为 100，各返回 `0xc0000004`、零有效返回字节，不能据此取部分身份。诊断关闭两柄。尝试把目录当额外对照时，`verifier` 的通用读打开返回 Win32 5，未得到目录句柄。拟议合并仅用于普通文件，目录原有精确请求与三项元数据观察均保持。固定核心的十二个候选路径上，按 `100 + 2×卷相对路径UTF-16单元数` 算得最大 286，尚留 98 字节给 384 上界。合成叶本次未创建。 [原 Handle-Facts](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_QUALIFICATION_PROBE_V5.ps1:367) · [Microsoft FileAllInformation](https://learn.microsoft.com/en-us/windows-hardware/drivers/ddi/ntifs/ns-ntifs-_file_all_information)

输入族限定现有固定本地 NTFS 普通文件，需要完整取得属性、标准信息的大小、链接数和删除挂起，并照常独立取得完整 File ID 与真正规范路径。度量按单个成功对象的具名调用和读取请求。对上述两个实测实例，旧通用 Win32 分项形状必须分别请求 tag 和 standard，再独立读 ID 和规范路径，共四次。改用现有可用的 Windows 聚合查询后为三次，按 384 容量增加 352 字节。另一成熟常规选择是 `GetFileInformationByHandle`，它能给属性、长度与链接数，缺少删除挂起，保留该证据时仍要另查。可直接使用同一个 `FileAllInformation` 接口的最强成熟通用解达到相同三次，本票只申请工程复用该通用方法，无新候选算法或研究优越性主张。原语对照可用固定输入复核，出现路径、字段或非成功状态差异即使得该替代失效。 [Win32 完整结构字段](https://learn.microsoft.com/en-us/windows/win32/api/fileapi/ns-fileapi-by_handle_file_information)

## 唯一源码范围和拒绝条件

| 新目标 | 允许的修改 |
|---|---|
| `CC02_SYNTHETIC_SLOT_QUALIFICATION_PROBE_V6.ps1` | 仅修改现有只读原生声明、`Handle-Facts` 的普通文件分支，以及固定目录和预绑定叶的 `Get-Descriptor` 调用宽度选择；最小调整新稿文件名和明示预算。继续核原 `FileIdInfo`、独立 `GetFinalPathNameByHandleW`、UTF-16 全长路径、无重解析、链接和删除挂起。 |
| `CC02_SYNTHETIC_SLOT_RUNNER_V10.ps1` | 对 Run 模式中的普通文件 `Facts` 分支及固定目录／叶描述符作同样的只读调整。`VerifyNameAndType=false` 的发布后同柄分支继续单独取标准信息和 File ID。仅更新 Run 的 V6 预绑定路径及请求计费。原描述符 Admission 模式和 V3 的历史路径保持其原形。 |

安全描述符的 56 个固定请求幅度改为 320 字节。八目录的真实描述符最大 268 已核 SHA 和 File ID。三种候选叶是 184、220、220，正式案需在同柄上核完整字节、原冻结 SHA 和原 DACL/effective access 判据。原 11 项管理记录描述符继续 4,096，避免把模板尺寸当作当前文件证明。描述符超出边界时拒绝，保留原返回与所需长度或 UNKNOWN，禁止大缓冲补发。聚合元数据需真正完整成功、长度窗口足够及字段关系吻合。保持原保护目录、角色、手工提示／凭据逻辑、进程创建、DACL 转换、四阶段状态机及原输出证据。联合入口待验收，实际运行独立审签。 [冻结描述符实测与候选来源](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_R2_DESCRIPTOR_READ_QUALIFICATION_V1.md) · [Runner 原 Facts](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_RUNNER_V9.ps1:342)

静态验收只准 AST、差异、现有 API 签名与 64 位字段布局、静态可达性、边界算术和新源长度／SHA。每次前置请求都按实际发出容量计，失败不退额。禁止导入、运行两份新稿或用四阶段冒烟。原 WinCred 决定、发布批准和已用额度均单独保留。

## 给实际引导留下的预算

在 Probe 的四次角色路径中，普通文件的完整 Facts 上界分别是 4、9、11、13，共 37。包括解释器一次、保护工具前后各一次、实际管理记录、各阶段叶读及普通拒绝复核。Runner 的三个完整 Facts 是解释器、保护稿和同柄转换前的发布叶。保留规范路径的前提下，合并单次属性和标准信息严格省 **40 次**。前一轮的 894 次假设外三源可使用卷相对名替代绝对路径。此次每源把规范路径原查询加回三次，`894 + 3 − 40 = 857／896`，条件余 **39 次**。这使本候选不依赖省略三源的规范路径查询。 [前一轮三源 894 次条件基数](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_R2_DESCRIPTOR_READ_QUALIFICATION_V1.md)

读取从前一轮 3,641,599，加回三源规范路径 `3×1,024`，再加 40 个聚合普通文件查询的 `40×(384−32)`，从 512 收到 320 的 56 个描述符再减 `56×192`，得到 **3,647,999／3,670,016 字节**，条件余 **22,017**。含旧 PowerShell 7 实际映像、Runner、Supervisor 全量字节，尚待支付新源码增长、批准、受信父链和回执持有者。执行票必须收回逐项实际账，明确偏移上界、失败关闭、R6 核心与 R3 同窗。当前新入口的物理实际来源与独立写回执尚无完成证明。

普通回执持有者独立审批。标准 `CreateProcessW` 可以在出生时传入进程和初始线程描述符，但调用方实际获得的宽柄仍须受信。当前 a1887 的历史提升权源未观测到 `SeAssignPrimaryTokenPrivilege`，`CreateProcessWithTokenW` 签名不接收出生进程和线程描述符。暂不把任一路线直接当作可启动资格。本源码范围无需扩大 Windows 账户权限。 [Windows 进程和线程属性合同](https://learn.microsoft.com/en-us/windows/win32/api/processthreadsapi/nf-processthreadsapi-createprocessw) · [既有本机提升权源读回](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_LAUNCH_ENTRY_DECISION_V1.md:18)

## 批准格式

```text
SHA-256=<本申请原字节 SHA-256>
CC02_FOUR_PHASE_R2_SOURCE_REVISION=APPROVE
```

本次只完成范围与实证。项目源码修改、凭据读取、保护对象变更和实际四阶段启动均为零。真实四阶段的目标与验收仍完整保留。
