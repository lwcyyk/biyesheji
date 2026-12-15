# CC02 Probe V9 的运行来源绑定

## 可证伪的分离声明

输入族为已经独立复核的受保护 V9 和原字节完全相同、File ID 不同的文件。在具体实例中，旧 Runner 按现路径验长度和 SHA，并把临时观测到的 File ID 写进下一阶段的计划。因此只用一般的路径、长度及内容摘要，即使每项都精确，也会接受相同内容的另一个文件。度量为异物接纳、散列正文前的拒绝、原句柄保留和新增显式调用。

候选把独立复核取得的 24 字节身份冻结在范围，把现有同一 `PinFile` 句柄已经取得的 File ID 与范围比较，再读取正文。预测相同字节的异物在正文读取前拒绝，合法对象保留实际原柄，新增显式调用为零。强常规的固定物理身份与原字节联合核验可达到同一结果。若错误身份仍能被散列或传入 `initial` 计划，或启动后又按名取代该证据，否决。现有保护副本的 DACL 复核与发布创建原柄回读是分别留存的事实。

## 实际来源测试和联编

旧 Native V21 的公开对照接受了字节相同的两个输入，它们的物理身份不同。Native V22 在原已有的文件事实与长度检查后、散列前核独立预期 File ID。实测合法文件用旧接口和新接口均计 5 次。异物只发元数据请求、未发正文读取，确认一笔关闭并以 `PINNED_FILE_ID_SCOPE` 拒绝。合法流持同一原引用继续交给 Runner。 [实际原对象对照](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_PROBE_PHYSICAL_SOURCE_ACTUAL_V1.json)

Entry V20 要求冻结范围中的 `probeFileId` 和 `probePublicationDaclSha256` 匹配上轮实际独立只读回证。生成真实候选命令时，把该 File ID 传到 Runner V23 的原柄核验，发生在任何凭据操作前。DACL 字段保留实际发布后独立观察的来源关系。该字段只绑定这份已有证据。原发布者创建柄读回的缺项仍为 UNKNOWN，当前变更不声称运行时再次取得 DACL。命令形状实测为 12,179 字符。不完整联合证明、错 File ID 和错发布 DACL 证明均在入口 0 调用时拒绝。 [Entry V20](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_SUPERVISOR_ENTRY_V20.cs) · [Runner V23](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_RUNNER_V23.ps1)

Entry、Receiver、相对原主柄创建、耐久启封和独立终态构件使用实际本机 .NET 9.0.10 参考编译为一个候选库，53,760 字节，无错误或警告。库里的真实启动方法仍是内部入口，实际独立外围适配器及其联络授权未接通。 [候选库](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_SUPERVISOR_CANDIDATE_V20.dll)

## 正常 Windows UAC 的实际只读预检

为核实当前可用来源是否带出合格 `.NET` 宿主，以已保护、已锁字节的 Entry V2 仅发起一次 `preflight`。正常 Windows UAC 直接产生的本机 `dotnet.exe` 已用实际原进程柄取得活体证据，原始主令牌类型 1、提升 1，当时确实处于 Job 内。原柄核真实退出 2，按已冻结预检代码路径 Worker 派发为 0。这个结果更新了现场入口判断。实际提升已取得，原无 Job 守卫继续拦住此入口。保持 Windows 正常隔离。 [活体和真实终态](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_NORMAL_UAC_PREFLIGHT_ACTUAL_V1.json)

条件正常账保持 896／896。候选库、物理源和外层见证只完成各自证据。仍需合格且不受 Job 的实际宿主，接入并独立持有 Supervisor 的原创建句柄、双路 EOF 和完整 R1–R8 计算。正式四阶段启动、本轮凭据读取及保护写入均为 0。单套额度保留。
