# CC02 新管理员 PowerShell 的单次只读预检

## 可证伪的分离声明

输入族为原预检控制台已经退出，而用户正常打开新的 Windows PowerShell 5.1 管理员控制台。具体对照为原 PID 61200 已缺席，以及本次通过标准 UAC 实际创建的 PID 22988。该新进程具备管理员令牌，实际仍在 Job 内。冻结 V1 将已退出进程的 PID 与 FILETIME 固定在两处，未来任何新进程在读保护源及发起子端前均拒绝。

度量为是否按真实控制台 PID、创建时间、映像、实际令牌和 Job 确定运行范围，是否保留原子端引用与双路 EOF，以及错误宿主发出的子进程创建次数。最强常规方法是在选定控制台用新进程实际出生身份和原宿主门生成独立的新范围。后继预检的两项身份参数由实际选定窗口测得，并仍交给 V1 的同一串原生查询。旧控制台、错误 PID、创建时间不符或处于 Job 内的控制台都须在零子端创建处停。合格控制台仅发现有 V2 的一次只读诊断。若取消了任一旧宿主门、替换冻结的四项输入或发起第二次诊断，撤回后继。

原 V1、原记录、正式运行票和保护位置均沿原授权。本轮在正常 Windows UAC 路径实际只创建了一个事实采集用 PowerShell，PID 22988 已确认退出 0，管理员为真、InJob 为真。事实采集未发起 V2 子端。 [实际 UAC 结果](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_NEW_ADMIN_POWERSHELL_HOST_447f4f7c97704347b9d54ca97a9ed33c.json>)

## 本轮验证

已实际通过标准 UAC 启动 PID 22988。该进程具备管理员角色，Job 查询成功并返回真，采集完成后实际退出 0。旧 PID 61200 已不存在。四个已发布预检输入的长度和摘要仍与原冻结值一致。

后继脚本 V2 的本机检查及双流收集构件与 V1 逐字相同。新脚本长 14,053 字节，SHA-256 为 d8eca066ad7f0779bb7ae4f1834c54f11e8c2f98c8dc616b62af99277d975842。采用 Windows PowerShell 5.1 实际验证两个拒绝，错 PID 得 EXISTING_HOST_PID，当前 Job 宿主得 EXISTING_HOST_JOB，均没有创建预检子端。既有记录保留，正式运行仍为 0 次。

## 在新管理员窗口执行一次

从 Windows 桌面的开始菜单找到 **Windows PowerShell**，选择 **以管理员身份运行**。在打开的窗口执行以下整段。加载器先核完整脚本字节，再在该窗口核原生 PID、创建时间、映像、主令牌和 Job。实际通过宿主核验后才读取已冻结输入并派发只读诊断。出现派发文件后，按该次结果继续核验。

```powershell
$path='D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\CC02_FOUR_PHASE_EXISTING_CONSOLE_PREFLIGHT_V2.ps1'
$f=[IO.FileStream]::new($path,[IO.FileMode]::Open,[IO.FileAccess]::Read,[IO.FileShare]::Read,1)
try {
    $b=[byte[]]::new(14053)
    if($f.Length -ne $b.Length -or $f.Read($b,0,$b.Length) -ne $b.Length){throw 'PREFLIGHT_SOURCE_LENGTH'}
    $sha=[Security.Cryptography.SHA256]::Create()
    try {$hash=([BitConverter]::ToString($sha.ComputeHash($b))).Replace('-','').ToLowerInvariant()}
    finally {$sha.Dispose()}
    if($hash -cne 'd8eca066ad7f0779bb7ae4f1834c54f11e8c2f98c8dc616b62af99277d975842'){throw 'PREFLIGHT_SOURCE_SHA'}
    $self=[Diagnostics.Process]::GetCurrentProcess()
    try {$born=$self.StartTime.ToFileTimeUtc()}finally{$self.Dispose()}
    & ([ScriptBlock]::Create([Text.UTF8Encoding]::new($false,$true).GetString($b))) -ExpectedHostPid $PID -ExpectedHostCreated $born
} finally {$f.Dispose()}
```

真实派发和结果分别在研究目录的 CC02_FOUR_PHASE_EXISTING_CONSOLE_PREFLIGHT_DISPATCH_V2.json 和 CC02_FOUR_PHASE_EXISTING_CONSOLE_PREFLIGHT_ACTUAL_V2.json。子状态 PREFLIGHT_EVIDENCE_READY 代表只读预检通过，正式运行的 V34 入口和联合资源账随后另行核定。
