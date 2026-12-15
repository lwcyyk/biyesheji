# CC02 轻量 Runner 的短引导与宿主退出协议

## 可证伪的分离声明

输入族包含实际 9,224 字节引导帧、原接收者进程和两个实际管道、正确与错误的独立服务器 PID、以及不足和超长消息。具体反例取经控制台 PowerShell 可按原约定退出 23 的短帧。仅在 PowerShell SDK 运行空间解析 V27 或调用普通 cmdlet 的通用测试，不能证明托管宿主会转发指定的退出码，更无法证明 V5 的原生端点和 Binder 按相同边界工作。最强通用方案使用实际 PowerShell SDK 的最小非交互宿主实现 SetShouldExit，并在实际进程上运行同样的短引导和真实管道对照。本候选沿用该办法，同时保留真实 ProcessPath gate 和原始 V5、Binder V3、Runner V27、Native V24 的输入字节。正确只限公开夹具，预期同柄短模块交付及来源 SHA、同一控制通道、原位追加柄、终态与四路 EOF 通过。三个拒绝样本应保留原实际退出 23 与具体原因，未发出业务控制请求。具有相同真实绑定和受信加载的通用工程方法能够达到同等效果。

度量为真实生产引导和读取的 ABI、管道事件、退出码、宿主路径与 PowerShell 引擎实物、是否意外调用正式 Runner，及同一允许范围下的调用量。夹具只在自有临时 NTFS 主件使用实际原句柄，明确隔离真实账户验证角色和正式槽。短引导测试不能代替完整运行的 R5 或权限验收。 [前一同引擎观测](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_R5_HOSTED_RUNNER_V1.md>) · [已有控制通道测试](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_RAW_CONNECT_ORDER_BOOT_ACTUAL_V1.json>)

## 实际短引导、端点与退出

正例在新实际托管宿主中从原 9,224 字节帧读回自有主件，Binder 的范围、V27 和 Native 摘要匹配。子端实际读取 8 次；复用互认通道 1 次，对照独立配置 3 次。真实 kind=20 请求只发一次，原件窄追加能力被同一实际控制通道接纳，原 raw 通道可读，未调用正式 Runner。真实命令长度 13,207。受控宿主按原 SetShouldExit 转发三条拒绝：4,096 字节短帧、9,225 字节超长帧、错误服务器 PID，实际均退出 23，无业务帧。所有用例有真实进程终态、标准输出、标准错误、控制与 raw 的 EOF。 [四项原始结果](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_HOSTED_SHORT_BOOTSTRAP_ACTUAL_V1.json>)

公开父端复用了 V18 的原方法。已逐段比较 V22 的 SendBootstrap、ConnectWorkerChannels、DuplicateJournal，三个方法体原样一致。这个证据只覆盖对应引导接口。首次夹具派生在语法检查前停，后续正向中曾因输出编码不一致损坏中文路径。正式预检此前已不读取真实凭据。将写出与读取两端固定 UTF-8 后，实际中文路径往返匹配。失败识别和诊断保留，正式启动始终 0。 [父端方法核验](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_HOSTED_SHORT_BOOTSTRAP_PARENT_BODY_ACTUAL_V1.json>) · [前次公开夹具停点](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_HOSTED_SHORT_BOOTSTRAP_FIXTURE_FAILURES_V1.json>)
