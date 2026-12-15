# CC02 Probe V5 单次保护副本发布范围

**待独立批准。** WinCred V6 已成功真实登录一次并取得三个候选描述符。现阶段只发布后续合成验证使用的 Probe V5 保护副本及回读见证。保留已发布的 V3、正式两案、所有历史结果、原目录 DACL 和现有凭据。 [实际候选终态](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_DESCRIPTOR_ADMISSION_V2_e8f79fe7e5c14e968fd6831225cb3eea.final.json) · [旧 V3 发布回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_PROTECTED_COPY_ACTUAL_V1.json)

| 固定对象 | 字节 | SHA-256 |
|---|---:|---|
| [Probe V5 原稿](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_QUALIFICATION_PROBE_V5.ps1) | 49144 | `7c0225ea6f390e38ee8a5b6e9d9c59533084f0575d1c626f51ae3e90a0fd87f3` |
| [发布及回读器](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_PROBE_V5_PROTECTED_PUBLICATION_V1.ps1) | 14160 | `294fc9d1a9bf976dec33a0905822a805827b7d0f1b5c916a2c12dc9965af3da8` |
| 先前已证的 V3 保护副本 | 43764 | `0a9793fb51d2c548135be7313abf4ed20ccd75f2ff569378dbc452bd107c4968` |
| 已知引导 PowerShell 映像 | 301360 | `2a6769a3330dc1084d0154bfde7d164ab750ca7f700f313f9d417c1be78b2233` |

新目的路径只有 `C:\ProgramData\G2-CC02-SlotQualification-V1\tool\CC02_SYNTHETIC_SLOT_QUALIFICATION_PROBE_V5.ps1`。现有四级目录句柄的实际卷、File ID、最终路径及保护 DACL 已只读核定。目标尚不存在，原稿同柄长度和摘要匹配。预检实耗 27 个工作调用、70,833 字节读取、5 个收尾动作，目标创建与写入均为 0。新脚本已通过 PowerShell AST 和嵌入 C#。内存夹具接受 V3 已发布的真实 DACL 形状，拒绝给普通主体写权的对照形状。当前通过仅涉及只读和安全描述符形状。

## 允许的唯一修改及证据

- 只准由原本机 `小豆子\a1887` 按正常 Windows UAC 启动一次提升发布者。该发布者重新打开并保持四级目录原柄，核实际身份、ACL 与目标不存在。它在同一原稿句柄上一次读取并核 SHA-256，仅用一次 `CREATE_NEW` 创造上述单一目标，以不继承的保护 DACL 创建。SYSTEM 和 Administrators 有管理权限，普通当前用户与合成保管者的明确 ACE 为只读。其他 ACE、继承、使用重解析点、元数据错配或同名存在均停止。
- 目标写入、同步和实际回读采用同一原生文件对象。需核全量字节、物理 File ID、同卷、单硬链、无待删除、准确长度、已设 Owner/Group 和实际读回的保护 DACL。出现短读、短写、超时或完成不明即保全现有文件和源回证。对象已经创建时禁止再次创建或自动清理。
- 发布者最多新建一份 `CC02_PROBE_V5_PROTECTED_PUBLICATION_ACTUAL_V1.json`，上界 4,096 字节，保存原 API 结果、终态和计数。发布成功以后，以实际普通当前账户行一次只读重开，重核同一卷、File ID、DACL 和全量 SHA，输出单独记录。合成用户的 ACE 形状实际可核，其令牌有效访问将在后续独立运行中观测。
- 本票不准读取 WinCred、不准调用 LogonUserW、不准启动四阶段角色、不准建立任何合成案槽、改变现有权限或修改旧副本。实际文件创建上限 1，内容写入上限 49,144 字节。发布原处理写字节按已有守卫。明示正常调用上限 64、读取 128 KiB、尾部动作 8，OS、PowerShell 和回证写入单列。发布后的普通读回外观测另限工作 40、尾部 6、明示读取 80 KiB，零目标写入。以上是与四阶段试验分开的发布记账范围。

## 冻结执行入口

操作方先核本文件、上述脚本和 PowerShell 实物 SHA，并在独立账本中绑定真正的批准。下方唯一待替换符号是本文件原字节 SHA-256。提升启动一次。父调度者保留该次进程句柄，不依靠重复启动等结果。

```powershell
$work = 'D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS'
$image = 'C:\Program Files\WindowsApps\OpenAI.CodexPrimaryRuntime.v26-1116-1210-0_26.1116.1210.0_x64__3k8sg7r9htsxt\dependencies\native\powershell\pwsh.exe'
$one = '-NoLogo -NoProfile -NonInteractive -File "D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\CC02_PROBE_V5_PROTECTED_PUBLICATION_V1.ps1" -Publish -ScopeSha256 <本文件SHA256>'
$child = Start-Process -FilePath $image -ArgumentList $one -WorkingDirectory $work -Verb RunAs -WindowStyle Hidden -PassThru
```

只有发布真实退出为 0、实账和原回证齐备后，才以下列命令用普通上下文执行回读。

```powershell
Set-Location -LiteralPath 'D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS'
& 'C:\Program Files\WindowsApps\OpenAI.CodexPrimaryRuntime.v26-1116-1210-0_26.1116.1210.0_x64__3k8sg7r9htsxt\dependencies\native\powershell\pwsh.exe' -NoLogo -NoProfile -NonInteractive -File 'D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\CC02_PROBE_V5_PROTECTED_PUBLICATION_V1.ps1' -InspectPublished
```

发布完成后，记录具体 File ID 和保护描述符摘要。四阶段入口的独立授权仍待源码、活体身份及合并预算齐备。

```text
SHA-256=<本文件完整原文 SHA-256>
CC02_SYNTHETIC_SLOT_PROTECTED_COPY_PUBLISH_V5=APPROVE
```
