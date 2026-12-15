# CC02 桌面决定的来源、定位和归档资格

在当前实际会话日志中，用同一个只读文件句柄、两个已知字节区间取回两条历史用户决定相关正文，共请求并收到 **2,024 字节**。这证明确切定位能降低复核读量。当前日志的 DACL 和消息字段只能支持同一历史的辅助回核，无法独立认证两案的正式发布者。桌面工具的现有分页接口也没有给出适用的整体回读上界。 [V3 原用户决定和桌面回核](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_APPROVAL_ORIGIN_RECHECK.md) · [原 M 的容量条件](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_APPROVAL_ORIGINALS_CAPACITY_AND_AUTHORITY.md)

## 1. 实际历史来源及有限取回的对照

只读检查当前线程的本地 `rollout` 日志，以及桌面工具可见的同一活动线程。`authority` 和 `published` 保护根仍各为空。正式审批包的七项依旧待决。本轮未找到正式签发文件或已核定项目签发入口。其他工作区或未经检查的服务不在该结论内。 [当前正式审批包](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/HUMAN_APPROVAL_BUNDLE.json)

在实际线程日志先定位下列已知历史事件，再独立打开同一日志，以给定偏移和长度对两条完整 JSONL 行精确读取。两条均为 `event_msg/item_completed/UserMessage`，行中核轮次及条目标识，取 `content` 的文本并按 UTF-8 逐字节核验。两次读取前后同句柄的设备及文件索引一致。检索偏移的前置扫描与下表随机读取是不同费用，表中不计前置扫描。 [同一 V3 消息的已存服务端定位](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_APPROVAL_ORIGIN_RECHECK.md:7)

| 实际历史样本 | 行首偏移 | 单次请求／返回，含行尾 | 正文大小与验证 |
|---|---:|---:|---|
| 普通直接用户消息，条目 `01a1ecbc-45c4-7f83-a7ad-a6da0f312ef7` | 506,989,338 | 537 / 537 | 80 字节，SHA-256 `2ca3b928916c7ca3455521ef79042d617ff00933e45e2bd49276519bae4f5fb6`，与同日志的 User `response_item` 一致。该话语未用于批准本合同。 |
| 旧 V3 双答复，条目 `01a1f19f-216e-7161-9e0f-f40bb6d96626` | 586,412,656 | 1,487 / 1,487 | 988 字节，SHA-256 `7730c4ecdc6ec2238517cb929e7457a09383e773386d56f252513fd3e8e9f41b`，与旧桌面工具原文及固定副本一致。 |

同柄读取上表时文件长度实测 **604,261,597 字节**。若把当时全文读入，就比 32 MiB 上限多 **570,707,165 字节**。只核两个确切区间用 2,024 字节。若偏移未提前依法固定，全文检索费用不能并入这个较小数字。文件仍可增长。严格证书需要从受信权源获得有限偏移、长度和确切对象身份，并审计之后的句柄稳定性。已测两个长度没有作为所有消息的上界。 [原 R2 逐案模型，余 419,775 字节](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_PER_ATTEMPT_RESOURCE_LEDGER.md)

桌面 `read_thread` 可沿工具游标回溯。当前取四页、每页十轮的有效结果正文分别为 **90,030、136,834、165,041、159,928 字节**，共 **551,833 字节**，均未返回用户消息条目。这记录了本轮往回找的具名样本，非正式 Windows 文件 I/O 测量。若该四页都作为新案内容获取费用接入旧逐案模型，仅这些返回文本就比具名余量多 **132,058 字节**，还未取得目标消息。已列工具参数中没有按条目或轮次 ID 精确取得全文的接口。常数页数也不能保证覆盖继续增长的历史。 [先前取回目标时的具体分页开销](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_APPROVAL_ORIGIN_RECHECK.md)

## 2. 作者身份和保护域的证据限制

两条实际 `UserMessage` 项公开的四个字段为 `type`、`id`、`client_id`、`content`。事件层还有会话、轮次和阶段时点。在所读条目中看不到绑定操作员账号、Windows SID 或数字签名的字段。`UserMessage` 是事件内容类型，可以定位角色消息，不能独立认证目录所有者或正式研究者资格。日志实物 DACL 当前继承，目录所有账户有 FullControl，另观察到多个继承 ACE 可写或修改。检查只证明了该 DACL 的授予情况，未运行其他主体的 AccessCheck。日志条目与桌面结果相同也未证明两者来自相互独立的权源。 [正式角色必须分别核验的 R64 合同](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r64/R64_CC02_BOOTSTRAP_GRANT_DRAFT.md:19) · [实际保护根的单独 DACL](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_LOCAL_APPROVAL_READBACK.md)

该日志能承担索引和历史字节交叉核验。若直接从它签发正式 U、O、L，则即使行类型、ID、文本及偏移都符合，只要字节来自可写该本地文件的非授权进程，复核仍会误认主体。要采用现有桌面路径，须由已经合格的实际发布者在**真实入场的时点**核验用户、显示范围、角色和时效，直接保留原始回应。桌面历史可补充复核，正式 P 只从其获准的本地定长槽取得决定证据。`S` 用哪个真实接口接收授权方的原件、如何核验真实输入和升格到已保护槽，目前仍缺合格来源与授权。旧 V3 宿主只通过操作者输入绑定了已有用户回复，它没有可在受限项目 P 内读取桌面原件的接口。 [V3 约定与执行证据的职责划分](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RETAINED_PROFILE_SCOPED_WRITER_V3_EXECUTION_SOURCE.py.txt:70) · [两案的 S/P 申请](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_EARLY_SUPERVISOR_AND_TWO_FILE_APPLICATION.md)

## 3. 普通直接答复的完整计费

已观察普通 `UserMessage` 的原始正文可以与其较大的存储行独立定界。由此可比较一种原生定长直接答复。下式是纸面样式，未给研究者发送实际待决命令或创建记录。条件包括同一真实人经独立资格核验可分别承担研究者和目录管理角色，且 U 和 O 可在同一真实消息中分别表达。启动角色保持另一次、真实 Commit 之后的独立决定。 [R64 同一人两角色的独立记录要求](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r64/R64_CC02_BOOTSTRAP_GRANT_DRAFT.md:19)

- 前置消息的语法 `U{0或1}O{0或1}.` 后接完整 43 字节摘要，不附尾部字符，共 **48 字节**。被承诺对象为冻结的双范围完整表示，分别含用途与目录职责，不合并两项决定值。两位为真才准入两项相关能力。
- 独立启动消息的语法 `L{0或1}.` 后接完整 43 字节摘要，共 **46 字节**。摘要绑定实际 C、对应案和已核启动范围。只有真实 L 角色可在收到实际 Commit 见证后作出这项决定。
- 两条答复原文共 **94 字节**。按已实测的两条用户消息 ID 类型，将每条 `(turn_id,item_id)` 中两个 UUID 各以 16 字节保存，共 **64 字节**。前置收件、实际 Commit 确认、独立启动收件的精确同域时间各 8 字节，共 **24 字节**。这三时间均为经核发布者观测，不能以日志内时间戳替换。具名小计 **182 字节**，216 余量内剩 **34 字节**。固定会话标识仍须由已核共同合同给出；若这一标识属于本案新增项，再付 16 字节。
- 若再保留两条日志的 `(byte_offset:uint64,line_bytes:uint16)` 作定位，共 **20 字节**，具名小计 **202 字节**。若还需额外计入每案 16 字节会话标识，达到 **218 字节**，超 2 字节。文件的 24 字节物理身份、可能的更宽行长度、独立认证或源记录的其他本案内容均须按实列出。索引本身不能认证日志。
- 本轮桌面观察的 Agent 消息 ID 形如 `msg_` 加 50 个十六进制字符。若固定此类型，再为 Commit 后的提醒单独保留该 ID 的完整 25 字节值和轮次 UUID 的 16 字节，**182+41=223 字节**，超 7 字节。需要这种证书时，不能把 Agent ID 误记成 16 字节 UUID。若合格 S 在真实 Commit 后直接开放独立接收并见证其收件先后，是否还须在本案保存这个提醒定位，取决于实际审批合同。 [原 Commit、启动及同域职责](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SUPERVISOR_APPROVAL_BOUNDARY.md) · [附加原件、定位及包装统一计费](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_EARLY_SCOPE_RECONSTRUCTION.md)

三个表项的判定边界分别是固定角色、完整实际正文和可核位置信息。会话页、真正的持久来源、职责裁决以及实物证据若承担本案权源，同样要追踪并计费。182 字节路线需要事先批准同一人作独立双角色决定、真实来源记录、独立启动接收和完整计费；当前只验证了载体样式和费用。原按三份不同消息保存的条件证明仍可参考。 [此前三原件布局](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_APPROVAL_ORIGINALS_CAPACITY_AND_AUTHORITY.md)

## 4. 当前裁决和下一步

`BOUNDED_SEEK_CONFIRMED_FOR_KNOWN_HISTORICAL_RECORDS`。`LOCAL_ROLLOUT_AUTHORITY_UNQUALIFIED`。不能将可定位的本地回放日志选为正式发布权源。正式 U/O/L 和工程实施仍为待决，不创建新的批准或 Grant。下一项应由同一份实际审签将 **实时接收的 S、独立决定主体及三类原件职责**绑定起来，并冻结从显示真实范围到直接保留答复的允许入口。只有合格发布方能够独立验明实际用户角色、收齐本案原件且证明真实 L 收件发生于 Commit 后，才能把具名 182／202 字节转为正式资源账。源码及保护根未改，正式两案恢复、Native 和回归均 `NOT_RUN`。 [本轮之前的实施范围](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_EARLY_SUPERVISOR_AND_TWO_FILE_APPLICATION.md)
