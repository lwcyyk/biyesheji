# CC02 V8 的 Runner、Receiver 工作调用结构账

本轮沿用冻结的 Runner V28、Native V24、Receiver V22 和 Supervisor V43。独立重编 Native V24 DLL 与实际 Supervisor V43 DLL，均逐字节吻合。Runner PowerShell 静态解析通过，SHA-256 和 Native、Supervisor 源码锁一致。没有调用候选 Main、执行脚本、触及凭据或修改保护目录。以下数值对应已量化的预算操作和源码控制流。 [重编和结构账 JSON](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_STRUCTURAL_WORK_ACCOUNT_ACTUAL_V1.json>)

## Runner 工作路径

启动前置共 95 次。独立载荷连接对端 1，Supervisor 原进程取得及属性 3，原主令牌检查和释放 5，自身身份和模拟资格 4，服务状态 1，普通桌面身份 8，目录 33，解释器 12，Probe Pin 8，八个缺席槽 8，共享 journal 5，准入记录 2，凭据读取预记 1，初始记录 4。目录采用根五次加七件各四次。映像为四项开柄元数据加八笔正文，Probe 四项加四笔。共享 journal 是请求、答复、掩码、身份、预留长度。之前的引导、凭据释放预留及运行后尾部关闭均在各自责任处另记。 [Runner 入口](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_RUNNER_V28.ps1:223>) · [Native 真实目录和文件函数](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RUNNER_V24_NATIVE.cs.txt:318>)

| Runner 步骤 | 成功工作 | 计费依据 |
|---|---:|---|
| 启动 | 95 | 上述前置 |
| ObserverBefore | 40 | 普通 Native 41 中减成功空 stderr 的 4，追加与进程关闭加 3 |
| Before 证据封存 | 4 | 新建、写、同步、关闭 |
| Writer | 37 | 保管 Native 39 中减 4，追加加 2，原进程和令牌保留到转换后 |
| Writer 证据、转换与重启证据 | 37 | 封存 4，转换 20，两令牌释放 2，三个目录同步 6，重启封存 4，Writer 原进程释放 1 |
| Recovery | 39 | 保管 Native 40 中减 4，追加与进程关闭加 3 |
| 回收 Recovery 用过的凭据对象 | 1 | 只在当前角色通过时发生 |
| ObserverAfter | 40 | 同 ObserverBefore |
| 合计 | **293** | 成功上界 |

末阶段普通 Native 原路径最多 41 次。每条普通管道连接和对端核验共两次，stdout 最多读四次，stderr 最多五次。成功判定要求 stderr 零字节且 EOF，于是 stderr 只可能有一次实际零读，后续追加与关闭才可运行。失败路径可用到 41 次，控制流会先停止而跳过成功追加和普通进程释放。在前七段均成功时，精确前缀为 95＋40＋4＋37＋37＋39＋1＝253，故失败路径工作上界为 **294**。更早失败的首个失败前缀加当前有限 Native 或封存操作，也不超过 294。工作失败后的补充保管由尾部另记。保管两个阶段的输出端本来已连接，Writer 保留原令牌，Recovery 关闭它。对应 Native 全容量为 39／40。历史 310 仍是代码硬门，静态账不会改写该门。 [Native 创建和工作任务](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RUNNER_V24_NATIVE.cs.txt:1206>) · [原判据与后续工作](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_RUNNER_V28.ps1:113>)

## Receiver 工作路径

正式 RunCreated 使用同一原工作进程和线程，并通过现有 Authority 复用同一主件核验。不会进入公开 Run 的重新按路径、重新取接收器身份及重核已知创建对。Worker 出生、映像和令牌共 9，创建两管道并恢复与关线程 4，连线和对端检查 3，发送引导 2，合计 18。接下来 journal 第一次读、复制和回复共 3。首阶段句柄 Offer 共 5。后续三个合法 Offer 各 10，已含上个阶段真实终态、峰值和释放。最后终态帧读或最后一次拒绝的读共 1，之后切入 Closing 或直接出循环。重复 journal、额外阶段、提前 final、部分帧或对端超时不会增加合法 Offer 数。正式 Receiver 工作上界因而是 **57**，原 78 仍是跨入口硬门。 [真实入口](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_SUPERVISOR_ENTRY_V43.cs:330>) · [Receiver 结构](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_SUPERVISOR_V22.ps1:608>)

## 与 V8 联合的预算

| 对账项 | 工作调用变化 |
|---|---:|
| 历史 V8 条件小计 | 932 |
| Runner 310 改为当前可达前缀上界 294 | −16 |
| Receiver 78 改为实际正式入口的上界 57 | −21 |
| 保持旧责任集合的修订小计 | **895** |
| 此前未计的 Supervisor Authority 7、继承帧 3、自身令牌与 Job 6、主件接纳 3、创建 Worker 和 Job 2 | ＋21 |
| 此前未计的 Worker 两次连接与消息设置和接收 4、Binder 实发 8、窄来源句柄释放 1 | ＋13 |
| 当前有依据的条件小计 | **929** |

895 只用于核对同口径差额，不能用作正式分配。补回 34 次后，929 比 896 多 33，仍未含外层工作双路读取或宿主外壳其余显式调用。Supervisor 原 Runner 映像 Pin 的 6 次此前已经列入，避免再次加算。Binder 的 8 次有已核真实管道和同一窄主件记录，也能由对端、能力、身份、预留长度、目录及三次成员读取重建。启动过程中更多托管身份、原生宿主加载、异常输出及负责计量的实际入口还需精确归属。929 是条件估价，尚未证明完整同窗上界或实际超额。 [Authority 与最终 Program](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_PROTECTED_SUPERVISOR_PROGRAM_V4.cs:71>) · [Binder 实测来源](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_HOSTED_SHORT_BOOTSTRAP_ACTUAL_V1.json>) · [V8 预读实账](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_OUTER_PIN_FILE_ALL_ACTUAL_V1.json>)

本轮冻结原构建和候选均未更换。正式四阶段 0 次，剩余唯一额度。正式 R2、R5、R8、运行时信任与宿主联合证据待核，调度 active。
