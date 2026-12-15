# CC02 已核控制管道的同一实例复用

## 可证伪的分离声明

输入为已经完整读过一条有界消息的同一个 `NamedPipeClientStream`。现有引导已经设置 Message，Binder 已查该实例的实际服务器 PID。具体实例为上一轮实际启动原始控制连接并发送首个业务帧的公开对照。度量为对这一个连接重新发出的 PID 或模式操作、另一路仍有的独立 PID 核验、证据能否被换给别的控制实例，以及消息边界和主令牌条件是否保持。

接受两个任意裸流的强常规方法要查两路 PID 并设置本地读模式。固定引导后，旧 Runner 仍在同一控制实例上实查一次控制服务器 PID、再设置一次同一个模式。在本机实际 .NET 方法体中，模式 setter 通向 `SetNamedPipeHandleState`，`IsMessageComplete` 只读该管道实例自身的状态。候选把 Binder 已知的同一实例和服务器 PID 保存在小引用里，不保留所加载的来源数组。预测真实既有入口少两次操作，原公共调用保持原校验，错实例或错 PID 在原生操作前拒绝。实际原子令牌、活体来源和 raw 管道的 PID 检查仍要通过。强常规的已验证对象复用可达同一结果。

仅在普通公开自有进程、管道和文件上验证。同一控制引用具备资格仍依赖已核来源引导，不放行正式运行或替换实际外围。

## 实测和接线

Binder V3 在核完整引导消息、实际服务器 PID 和来源后形成小证据，只能认可同一个控制流对象及 PID。公开实际运行核其闭包仅含控制管道对象和 PID 两项，未保留 Scope、Runner 或 Native 的字节数组。Runner V24 从精确锁定的引导带入这项证据。Native V23 在已验证入口省下控制 PID 的再查和同一 Message 模式的再设置。raw 的实际服务器 PID 仍查，随后照旧核真实 Supervisor 映像、出生与提升主令牌。普通公共入口仍保留两路查询和一次模式设置。 [Binder V3](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_SHORT_SOURCE_BINDER_V3.cs.txt) · [Native V23](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RUNNER_V23_NATIVE.cs.txt)

真实公开跨进程对照在同一连接运行两条初始化路径，原三次降为一次。错实例和错 PID 均拒绝。正例继续以真实窄主文件能力完成协议 6 的第一帧。另以 4,096 字节提前终点、9,225 字节超宽和错误服务器 PID 验证原拒绝。所有公开子端仍取得创建原柄的终态及两路流、ctl/raw 的 EOF。最大公开命令实测 13,039 字符。 [原始实际回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_CONTROL_BOOT_REUSE_ACTUAL_V1.json)

Entry V25、Receiver V17 和新版引导一起联编。缺正式范围仍在 0 次显式操作处拒绝。合格引导消息精确为 9,224 字节，较旧版本多 512；两份同时存在的引导临时数组比旧版合计多 1,024 字节。Runner Native 库从 46,080 增至 46,592 字节。这些数据进入后续 R2 字节与 R3/R5 联合账，其实际峰值仍待证。 [联编候选 V25](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_SUPERVISOR_CANDIDATE_V25.dll)

按此前未计真实运输的条件工作 896，实测减两次后为 **894／896**。若首次外围目标身份两项仍未计，运输前就回到 896。真正的外围启动控制与已合格宿主仍未接通，现有管理员窗口还没有预检回证。正式四阶段、本轮凭据读取与保护写入均为零，单次额度保持。
