# CC02 外围双路原始输出与终态绑定

## 可证伪的分离声明

取此前的公开 Supervisor 样本，同一回报 stdout 和五个非文本 stderr 字节由两个真实继承端点写出。再取 stdout 已见前缀而 stderr 仍由活端持有的实际管道。旧终态接口接收两个布尔值，且在 EOF 已得而进程尚未最终结束时以零时等待，调用者须另作同柄见证。最强常规的绑定捕获由同一个受信创建者在恢复后读两路原始字节，以实际零读得出 EOF，最后等待真实进程句柄。在第二个反例中它必须保留 stdout 原前缀且没有完整证据，不可仅凭调用方声明接受。

度量为每路请求次数、真实读回字节、截止前 EOF、同一进程引用、未知分支的原缓冲在途归属，以及能否从未证前缀得到通过。候选保留预检已采用的每路 4,096 字节加一识别超限、最多 16 次只读观察的有界形式。期望已知样本在归档前保留全部原字节，截止仍未读完则冻结可知前缀并保有两路原引用；后来完成不能提升原观察。由正向真实 EOF 触发原进程的单次有界等待，不另发重复等待。未知或失败继续使用当前复核路径。只在本地公开管道及自有子进程验证。

若布尔状态可跨进程复用、丢失已确认字节、完成后没有真实 EOF 或超时触发原操作重发，则撤回候选。实际双流读取与关闭会如实加入 R2。 [现有真实双路预检](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_EXISTING_CONSOLE_PREFLIGHT_ACTUAL_V2.json>) · [现有终态实现](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_OUTER_TERMINAL_WITNESS_V7.cs.txt>)

## 接入与真实对照

外围在实际 ResumeThread 返回原挂起计数 1 后才启动两路同次原端的收集；允许的截止受原 R8 尾端约束。每路保有自身 4,097 字节缓冲，以零读形成真实 EOF，已知前缀和发出计数均独立保存。超时只冻结观察，持有管道和未返读，稍后返回不提升旧结论。终态接入优先使用带原原生句柄、PID 和出生 FILETIME 的捕获对象。双路已完整后，以一次有界等待确认同一进程真实退出，避免在收到 EOF 后仍用零时等待给出过早 UNKNOWN。泛用旧布尔接口保留供旧候选兼容。 [捕获源码](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_OUTER_RAW_CAPTURE_V1.cs.txt>) · [终态接线](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_OUTER_TERMINAL_WITNESS_V8.cs.txt>)

公开原句柄 PID 3704 的两个子端均主动关闭后仍实际活着。真实捕获取完两路 EOF，实际下一步单次有界等待后取得原进程退出 0。同一测试同时比较到五个 stderr 原字节。过去的两路直接调用换为受时钟限制的捕获入口，原生等待数保持一。未提供生产正文，公开外围读回成立但没有业务通过。提前捕获拒绝。另一个真实两路对照在只得三字节 stdout 且另一端未返时保全原前缀；迟到收集不能提升已冻结结果。4097 字节极值对照保留 4096 字节并报告超限，仍拒绝通过。 [实际成功、在途和溢出数据](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_OUTER_RAW_CAPTURE_ACTUAL_V1.json>)

## 新须合入的预算

- 正常公开捕获实计 **4 次、16,233 请求字节**。R2 全局工作和收尾须按发出时间分别计。既有外围进程柄和原文件关闭与新增两个输出端点释放是不同资源；实际发布须独立核两者费用，不能先从余量扣除。每路最多 16 次，原缓冲和观察前缀的并存上界为 16,386 字节，需进入真实 R3 表。
- 候选保留原字节到外围内存。实际保护收据上与已知原前缀的持久关联、所有已发失败的尾部和四角色同窗 R5 仍未证明。已知组件条件账 896／896，并未通过实际四路联合准入。
- 可执行联编候选为 108,544 字节，SHA-256 d86948205788eb04014eb0a34f20bd8822b467e06977adba93d8e549d2d1c667，MVID ad23686b-4bce-4c57-b182-b96317038ca2。未发布保护位置，正式实验、凭据读取和保护写入都是 0。 [候选程序](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_OUTER_RAW_CAPTURE_CANDIDATE_V1.dll>)
