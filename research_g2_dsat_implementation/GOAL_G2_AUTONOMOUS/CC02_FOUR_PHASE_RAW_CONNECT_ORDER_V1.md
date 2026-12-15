# CC02 raw 先连接与控制管道的准入顺序

## 可证伪的分离声明

输入为同一真实 Worker 连接的两个独立本机消息管道。具体实例是 Worker 完成 raw 连接后才连接 ctl，而 Supervisor 已经创建两条原服务端。度量为等待次数、两条原管道的实际客户端 PID、已接收原字节、真实双路 EOF 和错误连接下的释放责任。

接受两条无顺序约束通道的强常规方案应各等一次连接，再分别核 PID。V17 的现行路线发两次连接等待。在明确先 raw 后 ctl 的已核引导中，可在 ctl 连接后，用原来必要的 raw PID 查询核实先前连接。候选复用已连接原柄封装，预测一共少一次等待。错 PID 或尚未连接仍在发启动材料前拒绝。实际原柄、两条 PID 核验和 EOF 证据都保留。通用的顺序连接与同柄检查在同一个输入可达相同结果。若内核查询对未连接返回可被误用的值、封装后不能读或出现原柄提前释放，则不计这项减额。

只验证自有公开进程与临时本机管道。实际管理员窗口及完整四阶段保持独立准入。

## 实际连接、拒绝和完整引导

V5 引导先开 raw 再开 ctl，交给 Runner 时还原为原有参数顺序。Receiver V18 保有原生 raw 服务端句柄，只在 ctl 连接后分别实查两路客户端 PID。raw 通过后采用同一个已连接句柄。采用前未判明的原句柄进入原保管槽，采用成功后保持单一关闭责任。两路原进程、实际主令牌与原文件证据门不变。 [Receiver V18](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_SUPERVISOR_V18.ps1) · [引导 V5](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_SHORT_SOURCE_BOOTSTRAP_V5.ps1.txt)

同一公开实际连接条件下，旧两次等待路线实计 **4** 次，新路线实计 **3** 次。新路在同一个已采用原 raw 柄读回原始字节并取得两路 EOF。缺 raw 时原生查询返回 1168。raw 由另一个进程实际连接时，真实 PID 失配直接拒绝。两个负例都在发引导前停，并确认公开 Worker 原进程结束。首个公开夹具在收集父端阻塞，未完成等待后错误文本还同步取 stderr。只回收了已核身份的自建子 PID 60948。修正为确认前启动两路读取、终态前不取未完成输出后，四项对照通过。 [实际连接与拒绝](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_RAW_CONNECT_ORDER_ACTUAL_V1.json)

另以未替换业务准备的全部 V5 引导复核，实际连接计 3 次，9,224 字节引导一次交付，按原顺序返回两个管道。已核 Binder 与原 File ID，完成原追加许可首帧，观察到 ctl/raw 和完整进程双路 EOF，以原句柄确认公开 Worker 退出 0。仅执行公开输入。Entry V29 实际 .NET 9.0.10 联编，候选库为 65,024 字节。 [完整引导实测](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_RAW_CONNECT_ORDER_BOOT_ACTUAL_V1.json) · [V29 候选](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_SUPERVISOR_CANDIDATE_V29.dll)

## 条件账与下一步

同口径微分只有原 raw 等待这一项，创建和采用仍按实际来源与隐式系统工作分别证明。上一轮 `897 − 1 = 896／896`。这个等式依赖原已列身份费用付清。若真实外围的首次两项身份检查尚未计，则为 898；此外实际控制者资格、显式继承、资源总量和在途 I/O 仍须闭合，不登记联合准入。

实际管理员窗口尚无预检派发或回证，受保护主文件尚未创建。正式四阶段启动、本轮凭据读取与保护目录写入均为 0，单次额度完整。 [只读现场预检](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_EXISTING_CONSOLE_PREFLIGHT_V1.md)
