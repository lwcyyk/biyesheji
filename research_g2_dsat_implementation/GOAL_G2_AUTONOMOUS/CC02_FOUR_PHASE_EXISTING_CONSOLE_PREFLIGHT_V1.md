# CC02 已有管理员控制台的独立只读预检

## 可证伪的分离声明

输入为已确认活体的用户管理员 Windows PowerShell 控制台、同一已发布的 V2 只读预检构建和两路标准输出。对照实例是已实测的普通工具 UAC 路线：真实 `dotnet` 主令牌提升成功，仍处于 Job，入口退出 2。度量为真实创建的子进程映像、Job、实际原柄、双路 EOF、终态和是否增加项目专用外围进程。

常规新建独立外围可保有创建句柄和输出，在当前运行拓扑下另占一个实际进程。候选要求已有控制台在本进程保有原句柄和双路读端，只用正常 Windows 子进程启动一次固定的只读预检。预测对这个明确输入，可以分别取得实际子端的 Job、两路 EOF 和终态，而无需创建额外长驻外围。对于已在 Job 或身份不匹配的控制台，候选会在子进程创建前拒绝。标准的现有进程内观察可达到同一结果。若调用没有实际原始子进程句柄、丢掉任一路已确认前缀、把进程检查外推成正式 R3 通过，或需修改 Windows 安全隔离，就拒绝。

准备包只允许现有已经观察到的控制台执行一次固定 V2 `preflight`，不开放 `run` 模式，不读取凭据或写入保护目录。既有控制台的实际角色费用与三进程资格仍须单独证明。

## 本轮已完成的验证

在实际 Windows PowerShell 5.1 上编译并调用同一个收集构件。错控制台 PID 在创建前拒绝。第一次公开对照观察到两路已经 EOF，原进程的零等待仍返回待终结，并且夹具 stderr 含 PowerShell 首次模块加载进度。该次原进程终态未确证。改为使用剩余时间有界等待原柄，并消除夹具的模块加载。复核用原柄取得真实退出 37，两个 EOF 和原始输出均匹配。迟返对照保留原进程根及已收的 6 字节 stdout、4 字节 stderr，实际迟返退出 39 没有修改原结果。 [公开对照](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_EXISTING_CONSOLE_PREFLIGHT_FIXTURE_V1.json)

脚本与已发布的 `dotnet` 入口、配置、范围均核实际完整 SHA。它只接受已核控制台的原 PID 61200、创建 FILETIME 134399776050623241、实际管理员主令牌、确切映像和无 Job。只读子进程由该控制台本身创建，并由它保留原进程和两路输出。成功仍只是宿主及现场能力证据。若该控制台作为实际外围使具名活动角色达四个，则原三进程上限继续阻止正式执行。 [此前工具内 UAC 的 Job 拒绝](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_NORMAL_UAC_PREFLIGHT_ACTUAL_V1.json)

## 在现有管理员控制台执行的单次只读命令

工具会话和现有管理员控制台是两个实际进程。这一步需要在 PID 61200 的已有窗口本地发起，以取得该进程的原始子句柄归属。脚本会在研究目录排他写入派发记录和实际回证，源及回证路径固定。下列加载命令先核同一读取原柄上的 13,496 字节及完整 SHA-256，才执行受限路径。

```powershell
$path='D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\CC02_FOUR_PHASE_EXISTING_CONSOLE_PREFLIGHT_V1.ps1'
$f=[IO.FileStream]::new($path,[IO.FileMode]::Open,[IO.FileAccess]::Read,[IO.FileShare]::Read,1)
try {
    $b=[byte[]]::new(13496)
    if($f.Length -ne $b.Length -or $f.Read($b,0,$b.Length) -ne $b.Length){throw 'PREFLIGHT_SOURCE_LENGTH'}
    $sha=[Security.Cryptography.SHA256]::Create()
    try {$hash=([BitConverter]::ToString($sha.ComputeHash($b))).Replace('-','').ToLowerInvariant()}
    finally {$sha.Dispose()}
    if($hash -cne '03159c6ff57bb2c7df8d363665cb2e335d43bf44f602ec43715234a01462aec7'){throw 'PREFLIGHT_SOURCE_SHA'}
    & ([ScriptBlock]::Create([Text.UTF8Encoding]::new($false,$true).GetString($b)))
} finally {$f.Dispose()}
```

本轮实际主控台 V2 预检仍为零。正式四阶段、本轮凭据读取和保护写入均为零，正式单次额度保留。仍须取得上述实际宿主回证、独立外围资格以及联合预算。已发同步调用的迟返责任继续由原保管方案承接。

已在独立的普通 Windows PowerShell 5.1 进程运行文档里的原加载命令。加载器接受了准确长度与摘要，并在实际控制台 PID 不匹配处退出 1。派发及实际回证文件均未出现。 [加载器闸门实测](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_EXISTING_CONSOLE_PREFLIGHT_LOADER_ACTUAL_V1.json)
