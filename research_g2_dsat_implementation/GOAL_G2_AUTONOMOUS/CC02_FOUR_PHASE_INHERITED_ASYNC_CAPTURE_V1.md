# CC02 继承写端与异步读端的收尾核查

## 可证伪的具体输入

固定窗口为保管布局中的两条原文输出，各自先交付准确的 23 与 7 字节。子端已使用真正继承的同步标准写句柄，之后保持其实际活体和两个写端。父侧接着向每路发一次异步读，且子端在这段窗口不再写。度量为等待超时后的真实读取完成、原字节及双 EOF 边界、为每路补取的工作柄／调用。现行强常规的匿名同步管道与 `CancelSynchronousIo` 对该具体输入要求绑定真正的两个专用读线程。上一轮已证其办法可保全原字节，但四条正式同步读端的这个配置至少加入 12 次工作。标准可取消异步读也能解决此情形，现拟用异步命名管道读端及实授继承的同步写端，沿用原管道捕获已有读方法。预算预测是每输出端由匿名 `CreatePipe` 加设继承的 2 步，变成创建、连接、同步打开 3 步。若实际同步继承写失败、注销的读无法达成真实完成、任一已确认前缀变化或在写端活体时把取消标成 EOF，则否决。对同样可取消的最强 Windows 异步方法不主张新机制优势。 [原同步实证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_SYNC_READ_CANCELLATION_ACTUAL_V1.json) · [原管道创建](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_RUNNER_V12.ps1:1124)

公开夹具只启动普通同账户 WinPS 5.1，以非提升的标准 `CreateProcessW` 和显式继承列表交付三个标准引用。实际 R1 保管接口仍是 `CreateProcessWithLogonW`，本对照不使用它或替代它。记录原进程原柄、出生时间、实际退出及两个真正 EOF。所有管道由本轮自建，只有公开短字节，不使用凭据、不同账户、保护文件或实际四阶段。Job 和宿主资格门保持。

## 已连接原柄的独立对照

针对同一输出窗，已有实测路线在 `CreateNamedPipe` 后发一个连接等待，再打开同步客户端。标准 Windows 允许客户端在 `ConnectNamedPipe` 前成功连接。在仅一实例、调用者实际成功取得自己创建的受限管道的同步打开时，可用保有原柄的 `NamedPipeServerStream` 已连接构造承接这个事实，省一个显式连接等待。以固定的 23／7 字节和分立首次借用作为输入，该常规路径预测保持同一可取消性与 EOF，同时每路的显式创建／打开仍为两次。没有把托管对象的标志视为独立物理证明。若同一首次成功的同步打开不能使实际读通过，或任何异步完成缺证，保留失败。实验只开本机、单实例、受保护名字，远端客户端拒绝。

## 已取得的真实效果

两个公开样本都以真实继承的同步句柄保留 23 和 7 字节。写进程仍活着时，两个异步读的 16,384 字节请求先确证未完成。一次受控 token 取消使两项 managed Task 真正进入 Canceled，两个借用后缀和已确认原文均保持。原进程仍为活体，所以当时没有给任一路记 EOF。实际结束原写者后，原柄退出 0、出生 FILETIME 一致，再分别得到两个零字节 EOF。V1 为两次显式连接等待，V2 为零次，两者各两次新建、两次同步写打开。该观察没有单列库内部 `CancelIoEx` 或调用次数。 [V1 原始结果](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_INHERITED_ASYNC_CAPTURE_ACTUAL_V1.json) · [V2 原始结果](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_INHERITED_ASYNC_CAPTURE_ACTUAL_V2.json)

允许把 V2 的作用域接入新的 Runner 源候选。仅保管 stdout/stderr 使用管理员和 SYSTEM 保护的单实例异步读，继承端保持原同步写，仍使用原 `CreateProcessWithLogonW` 调用及匿名 stdin。普通两路保持已有真实父子 PID 核验。已连接原柄版本复用 `ReadCore` 的取消令牌和冻结边界；任何还未结束的借用继续判为 UNKNOWN，禁止以取消吞掉错误或声明 EOF。新候选不进入正式生产实际调用，不能以本轮普通账户测试宣称跨账户管道继承已证明。只构建、语法／静态差异核验与原关口检查，原历史保留。

## 候选已接入并编译

| 文件 | 字节 | SHA-256 |
|---|---:|---|
| Native V15 源 | 72,904 | `fd0b152860dd1e966d03beb9e089ec35f800834ce9ca5a06b216ece77489394c` |
| Native V15 DLL | 44,032 | `5ff38f0d4e56a48d8639482eb3361e7fdbdd7c6fc81df205f4269e747b107eae` |
| Runner V15 | 23,052 | `1540ee5fdb0f4ae8d3eb519f76f862358432d0f7f20b0a17ebc9ff03a2e814ea` |
| Supervisor Entry V8 | 17,785 | `9f45bf0e980da40a8d47ae95f97a3d31a4d320714208940d97d703d3a0a74cc3` |

新 `OpenCustodyOutput` 对真实读柄设置独占首实例、拒远端和 BA／SYSTEM DACL，再同步打开写端并作已连接封装。两路 `ReadConnected` 复用 `ReadCore` 的原始长度、计量和冻结，维持原失败归属判据。已验证旧源与加载者摘要，修改保持在上述托管原柄 ABI 及新组件的绑定。原保管账户配置、启动函数、-File 来源路径、普通 PID 认证均保持。DLL 比上版多 1,024 字节，Runner 源读守卫与 Entry BootCheck 均已更新为 44,032。Runner AST 零错，Native 与 Entry/Receiver 在本机 .NET 9.0.10 引用上内存编译零诊断。Entry 的正常文件为尚未发布的 V6 范围，隔离反射检查确实拒绝未闭合的联合证明。未进入 `Main`、`Launch` 或凭据函数。 [Native V15 源](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RUNNER_V15_NATIVE.cs.txt) · [Runner V15](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_RUNNER_V15.ps1) · [Entry V8](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_SUPERVISOR_ENTRY_V8.cs)

按锁定的 DLL SHA，另只调用新编译的 `Frame.ReadConnected` 鉴别真实 EOF 和截止。原普通 .NET 10.0.14 工具宿主上的两个自有数据夹具，写端先关闭时保全准确 23 字节并得到真 EOF；写端活着且超时时，该方法实际抛 `OperationCanceledException`，同样保全 23 字节且 `OutEof=false`，真实关写端再独立读到 EOF。每个对照的工作帐都真实计 **2 次、8,192 字节请求**。这是对已编译捕获方法的直接证据，仍未实际在正式环境运行 `Launch` 或候选保管者。 [方法原始回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RUNNER_V15_CONNECTED_READER_ACTUAL_V1.json)

已列每路显式创建和同步打开各一次，无 V1 的显式等待，也无需上一轮同步专用线程增加的 12 次工作。沿原联合条件方案，这项替换不会把 890 再加到 902，不能因此登记 890 为全局上界。托管管道封装、IOCP 和取消的真实费用、阶段仍活着时的已保存原引用、R5 峰值和错源闭环仍须验。Gate 保持拒绝合并证明不全的范围。当前仍缺实际跨账户继承、原 `-File` 和一载体合并权源、可计预算及合格提升无 Job 宿主。两个公开进程启动在独立带真实终态的证据中，正式四阶段、凭据、受保护写入和发布均为零。
