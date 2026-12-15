# CC02 窄追加回包的单次接纳与原物件校验

## 具体输入及判据

输入族是在已认证控制通道应接一次原物件窄引用。具体对照包括正确原物件、内容相同但 File ID 不同的真实副本、同物件的宽柄，以及同一个合法回包重现。度量为错误引用的接纳、重发时新发出的系统调用数、对合法已持有引用的影响。仅核 ACK 序号、允许值与内容相同的强常规核验，对同内容副本缺少真实身份区分；对重复合法字节也没有单次所有权约束。按原已测的对象能力和一次接纳，预测正确引用一次成功，副本、宽柄和重发拒绝，重复回包不再查柄、不关闭已持柄。成熟的一次性能力协议结合物理标识可达到同一结果。若实际复制品权限失配被接受或任何拒绝关闭了不归该接收者的柄，否决。 [此前跨进程物理能力](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_SINGLE_LEAF_CROSS_PROCESS_V1.md) · [既有 ACK 布局](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RUNNER_V16_NATIVE.cs.txt:755)

48 字节仍为原控制消息大小。前 16 字节核魔数、回复类型、序号、许可；后 8 字节是目标中的引用，再后 24 字节是完整卷号及 File ID。比较对象必须同时匹配已从独立受信主柄取得的预期 ID 和目标的真实内核值。类型探查先用非拥有引用，权限只允许精确 `0x00100084`。两项实核均成功后才领用为唯一所有者。首尝试结束未知或失败时禁止重新接纳；拒绝不能按未经验证的数字关闭引用。此处测试仅是握有自己公开文件的同进程数据对照，直接调真实内核和已锁 V16 写入方法。它不能替代实际生产对端身份或物理保管证明。 [先接纳后读取的真实源码](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_JOURNAL_BEFORE_CREDENTIAL_V1.md)

## ACK 真实消息边界的可证伪输入

既有 V7 Receiver 已用 Message 管道并在发送正常回复前清零 48 字节。V17 的客户端只检查一次读取的字节数及头。具体公开对照为同一 Windows 消息管道送 48 或 49 字节，其中前 48 字节一致。度量是原单次 48 字节读能否区别真实消息结束，以及非法形状能否获得允许。最强常规的固定长度字节读取仅有 48 的返回事实，要可靠判消息结束还需另取原边界。Windows 托管 Message 模式保留该边界，设置一次后每次可读 `IsMessageComplete`。该共同标准做法预测完整 48 可以采用，49 的同前缀被拒，同时保持实际 `allow=0` 的否决。旧协议仍要求回包其余 32 字节为零。正式同物件能力协议未接时，原格式保留区不得成为授权输入。此处只对公开自有管道使用固定合成数据，邻接的实际凭据与角色不运行。 [V7 原发送](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_SUPERVISOR_V7.ps1:191) · [V16 原读](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RUNNER_V16_NATIVE.cs.txt:755)

## 已得实证

窄引用公开对照共七项。真实同内容异物在实际 File ID 查询被拒；同物件的宽柄在权限查询被拒，后续 File ID 探查为零。错序号、否决和回包自报错物在原生探查前被拒。对合法引用一次接纳，实际 V16 写／同步 7 字节，计两次，原物件之末真实回读相符。重发实际查柄次数为零，合法接纳的柄仍在。五类拒绝中的原始测试引用均可由原拥有者继续核身份和正确释放。 [窄柄原始实证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_APPEND_ACK_ADOPTION_ACTUAL_V1.json) · [实际执行文本](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_APPEND_ACK_ADOPTION_EXECUTED.ps1.txt)

实际已编译的新 ACK 方法通过八项公开管道对照。相同前缀的 49 字节在字节模式只返回 48 可见字节；消息模式下实际拒为 `EVIDENCE_ACK_MESSAGE`。精确 48 字节允许和否决各自保留。47 字节、保留字段非零、异常允许状态和错误序号均被拒。当前设置 Message 模式一次计费，同一公开调用的其它请求维持读 56 字节、写 48 字节。生产中只有在已验证真正的 Supervisor 之后才设置。已测的窄柄试验还没有接到真实生产专用回包。 [八项原始回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RUNNER_V18_EXACT_ACK_ACTUAL_V1.json)

| 冻结候选 | 字节 | SHA-256 |
|---|---:|---|
| Native V18 源 | 73,703 | `25917c2027140392f4eb46f4dbc7f3b0796da34db9d05ff9098f9f5923d2cfbf` |
| Native V18 DLL | 44,032 | `011b8295b4d41a09fbd8b40fc17cbc438e96a4e789210f93cf6dc7c811f4eeab` |
| Runner V18 | 23,335 | `39a83e7a36420e733a1396d8019e41fdf1877a478711adaed4c227d42c452dec` |
| Entry V12 | 17,789 | `234824263925a6da7411e97452e99386fb4d78cc0609085ad5d204348ab366e0` |

Native V18 保持入口授权和核验后的 File／凭据顺序。生产的管理者 `VerifyRunSupervisor` 添加一次已计模式设置。用不同专用测试作用域仅实际调用了编译后的初始化和回包核验方法，未试图从当前工具伪造原管理者。完整 Runner、真实 File、保管者启动及发布均未进行。Entry V12 绑定独立仍未发布的 Scope V10，原联合证明不全仍实际拒绝。旧目录、权限和历史原始字节保持。已核实的提升无 Job 窗口仍须与实际发起及原句柄保管绑定。 [生产候选 Native](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RUNNER_V18_NATIVE.cs.txt) · [Runner V18](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_RUNNER_V18.ps1) · [Entry V12](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_SUPERVISOR_ENTRY_V12.cs)

以此前 890 为条件基数，当前旧协议候选每个 Runner 加一次设置为 **891／896**。真实专用同物件接纳若在原消息上复用，真实权限和 File ID 查询各一次，且仍需核合格外层绑定、实际进程权限与整体联合预算。实际正式四阶段、凭据读取和受保护写入均为零，未发布候选。
