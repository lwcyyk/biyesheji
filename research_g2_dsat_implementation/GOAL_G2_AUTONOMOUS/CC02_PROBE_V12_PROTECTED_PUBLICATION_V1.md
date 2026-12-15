# CC02 Probe V12 定长同柄发布

## 可证伪的分离声明

输入族为当前实际 C 盘四级保护父链、工作区的 Probe V12 原物件、固定目标与回执，以及规范路径长度已可由可信清单获得的 Windows UTF-16 字符串。具体输入为 63,310 字节的 V12，保留两次全内容请求时，原 V11 方法按 512 UTF-16 单元取每个规范名并按 4,096 取目标 DACL，至少请求 141,310 字节，原 131,072 字节门会在发布途中拒绝。一般不可知名称长度的最强通用取法需使用宽请求，或先查询尺寸再取完整内容。对固定全名，最大可接受长度已知，使用同一 API 只请求准确长度加终止符，仍须完整路径匹配，突然变长不能通过。当前最强的尺寸预置做法可以同样取得一次准确回读。对 DACL 继续使用保留完整原始字节的 320 字节有界查询，原四父对象曾独立查实不超过该值。错误目录、错 File ID、短读、超宽或已占用仍要在同一阶段拒绝。 [V11 实际调用与保护回执](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_PROBE_V11_PROTECTED_PUBLICATION_ORDINARY_ACTUAL_V1.json>) · [已知目录原始描述符长度](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_R2_DESCRIPTOR_READ_QUALIFICATION_V1.md>)

度量为已发实际请求、路径真实长度和实际 File ID、原 CREATE_NEW 的物理回读、DACL 原摘要、失败次数与独立普通读取。预测工作准备读为 126,622 字节正文加 3,056 字节元数据，合计 **129,678**。独立回执准备新计 **586**，总为 **130,264**，低于原 131,072。只改变明确的缓冲请求和对应计量。保持四级保护原柄、源前后物理名与长度链接检查、实际目标两次同柄元数据和读回、创建时固定 DACL，不省略原内容和收尾。首先做实际同一原柄预检，源、环境、两个目标与请求上界齐备时按现有授权单次发布，不占正式四阶段额度。若上界不符、句柄未知或要求更宽缓冲，停止且不重发。 [V12 冻结源码](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_LOW_RESIDENCY_PROBE_STATIC_ACTUAL_V1.json>)

## 实际范围锁与 Runner 绑定

同一原件 Win32 路径容量为 111 个 UTF-16 单元，实返 110；少一单元时 Windows 返回所需 111。实际单次发布的原进程确认退出 0，63310 字节写入并同柄同步读回。发布读取 129,678，回执准备 586，合计 130,264。普通账户独立读回同一个 File ID、SHA-256 和 DACL。 [源边界](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_PROBE_V12_SOURCE_OBJECT_ACTUAL_V1.json>) · [创建与独立回证](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_PROBE_V12_PROTECTED_PUBLICATION_ORDINARY_ACTUAL_V1.json>)

Runner 绑定的具体反例是实际新保护对象使用 V12 原 SHA，旧 V27 仍要求 V11 的长度和摘要，必在首阶段前拒绝。最强固定来源门可显式核已经独立验证的完整新 File ID 和 SHA 并保持其他控制路径。候选 V28 沿此方法，重用已实证的 Probe 局部竞争 17 次工作计费替换 V11 的 23，不把后续全套执行当作已测。预测精确的新源通过，旧摘要、旧物件、错宽度拒绝。四段加 Runner 的正文请求上升 42,090 字节，既有联合资源仍须在正式入口复核。

V28 已按实际 V12 File ID、SHA 和长度联动。局部入口矩阵中准确新源通过，旧物理对象、错摘要、错长度均拒绝。主流程执行 0 次。准备工作与回执合计 130,264，原 131,072 内余 808 字节。出版前的解释器和冻结加载器读取继续独立记账。正式轻量宿主物理绑定、全角色 R5 和 R1–R8 联合证据仍待。 [V28 源绑定对照](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_V28_RUNNER_SOURCE_BINDING_ACTUAL_V1.json>)
