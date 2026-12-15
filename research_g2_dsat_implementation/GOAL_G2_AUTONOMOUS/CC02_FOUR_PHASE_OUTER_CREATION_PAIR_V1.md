# CC02 外围 Supervisor 创建结果的原柄接纳

## 可证伪的分离声明

输入族为外层用原 `CreateProcessW` 调用挂起创建的 Supervisor，实际继承的是已核的双路端点。具体取上一轮公开 .NET 对照的实际返回 `PROCESS_INFORMATION`。同一个内核结果同时给出原进程句柄、线程句柄、PID 和 TID，随后独立收集端从该原进程句柄核对实际出生及退出。旧的通用 Target 核验接收任意原句柄和独立整数 PID，须付一次真实 PID 查询和一次出生查询。

度量为相对同一次创建的身份请求数、读取字节、原柄连续性、重复派发及闭合的拒绝项。强常规的直接原子创建结果承接，在这个具体输入上可使用已绑定 PID，只为实际出生和活性再查一次。候选在内部创建函数成功返回后直接生成不可外造的创建结果，限同一结果一次接纳。预测普通来源照付 2 次、36 请求字节，准确创建结果只发 1 次、32 字节。非该类型、复用、截止不明或真实出生未证继续拒绝。若实际共享的句柄/PID 与 Windows 回读不一致，或需要重复原生 PID 查询才成立，撤回减额。

只对自有公开 .NET 进程验证。保持明确的标准输出、标准错误继承名单、同一原进程柄、挂起前置与真实终态。内层业务入口、合格管理员现场和联合证明仍须接入。 [双路原创建实测](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_FROZEN_WIRE_WIDTH_ACTUAL_V1.json>) · [通用 Target](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_OUTER_MASTER_TRANSFER_V4.cs.txt:40>)

## 生产候选和实际对照

候选创建器固定实际系统 `.NET` 映像、界定子环境、按明确属性列表只交付原 stdout、stderr 客户端。创建器实例只允许一次发起。真实 `CreateProcessW` 成功后，从同一返回结构保有原进程、主线程和 PID／TID，随后用一次同柄 `GetProcessTimes` 取得确切创建时刻与活性。旧通用入口继续从传入的进程句柄单独核 PID。被接纳的物件仍可沿同一 Target 进入既有独立主柄保管和终态见证。 [候选创建器](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_OUTER_SUPERVISOR_CREATION_V1.cs.txt>) · [V5 Target](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_OUTER_MASTER_TRANSFER_V5.cs.txt>)

三项公开对照分别验证准确入口、绑定前真实退出和错服务器。实际候选创建均为 **5 次**、16 个请求字节，含 Windows 属性表尺寸、初始化、更新、销毁和原创建。该五项替代同类创建路径，保持为显式实账。针对同一真实进程，通用身份观测为 **2 次／36 字节**，原生创建结果接纳为 **1 次／32 字节**。三项中原进程均实证退出 0，两路物理 EOF 完整。句柄关闭前的真实退出负例只发出生查询，未给出 Target。重复创建与重复接纳各在零请求处拒绝。对照未启用业务入口或读取凭据。 [三项实测](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_OUTER_CREATION_PAIR_ACTUAL_V1.json>)

## 条件资源和下一步

| 同口径计算 | 上轮 | 本轮 | 上限 |
|---|---:|---:|---:|
| 外围出生及 Supervisor 身份都尚未计费的条件工作 | 897 | 896 | 896 |
| 有效内联与定位失败条件收尾 | 128 | 128 | 128 |

减额只对应被删除的一次内核 PID 查询及 4 字节申请。使用该结果的前提是实际创建器产生相同的原结构，并在真正首次创建和两路管道、参数装载、保管、最终回报的合账中逐项计费。本次实测没有把这 5 次创建费用作为免费额度。若真实宿主需要增加当前未列动作，必须继续如实入账。R5 四角色及独立尾部依然待证。

V32 联编候选为 82,432 字节，SHA-256 为 `165bce4db8ade3940431cd465dc4af00f27188a700f5b3e0181c573e88647885`，MVID 为 `d38e1c64-3734-4bd4-bd28-5ca969d2ddd7`。它验证承接协议和真实创建构件，仍缺经核外层、可执行子入口及独立联合证明材料。现有管理员窗口的只读预检未见派发或回证。G2 保持 active。正式四阶段启动、正式凭据读取及保护区写入为 0，唯一额度保留。 [本地候选](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_OUTER_CREATION_PAIR_CANDIDATE_V1.dll>) · [现场预检](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_EXISTING_CONSOLE_PREFLIGHT_V1.md:22>)
