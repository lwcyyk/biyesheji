# CC02 启动帧与独立准入摘要

## 可证伪的分离声明

输入族为同一已绑定双工启动通道上各自结构合法且内部自校验正确的启动帧。具体取公开范围 A 与公开范围 B 的一个字段不同，或独立联合证明字节改变。发送帧中的数据和对应 SHA-256 一并更新。现有 V32 在解包器中会验证帧内自洽，并直接把帧内 SHA 作为 `RunFromOuter` 的独立参数。对于这一具体输入，自洽性无法确认是否为真实批准的原件。

度量为独立来源缺失能否在零通道读取处停止、替换是否在业务调度前拒绝、正常通道新增调用，以及真实原句柄与双路 EOF 是否保留。最强常规基线为可信外层独立固定预期摘要，接收端把完整验证与该值绑定。候选入口先要求外部已核两项预期摘要，再实收一条既有消息，只把输入的预期值交给现成证明门。预测准确摘要可到后续既有守卫，缺值或格式错在零读取处拒绝，两种自洽替换会在真实通道接收后拒绝。若接收帧内摘要可自行授予权源，或正常路径新增原生 I/O，撤回候选。

本轮公开对照将独立预期值与消息载荷分别送给受控夹具。它验证消费契约，后续实际启动还须由符合合同的外层提供真实独立证明与预期值。 [现有证明权源合同](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_JOINT_PROOF_BINDING_V1.md>) · [V32 入口](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_SUPERVISOR_ENTRY_V32.cs:223>)

## 接入与实测

V33 源码要求调用方提供两项独立、非零、规范格式的 SHA-256。真实启动帧仅提供需核对的原件和传输内摘要。比对成功后，后继实际联合证明门从独立预期值核同一范围和证明。候选保留 V32 的联编类型名称，以复用已冻结 Wire V4 的宽度接口，派发调用签名纳入两个新参数。旧 V32 文件和原证明保持。 [V33 入口源码](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_SUPERVISOR_ENTRY_V33.cs:222>)

使用实际 .NET 进程原创建句柄、真实继承的 stdout 双工管道和原 stderr，执行七项公开对照。精确材料在三次既有读取相关操作内达到原模式门。更改范围或联合证明并使消息重新自洽的两例，在收到一条消息后由新门拒绝。缺摘要和全零摘要均发出零个读取请求。错服务器仍在正文读取前拒绝。旧 V32 的替换对照在没有独立预期值时进入原模式门，实证前述契约缺失。候选结果未创建 Worker，七个自有子进程均从原柄核真实退出 0，双路物理 EOF 完整。退出码 0 仅代表公开夹具正确报告预期路径。 [实测结果](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_WIRE_AUTHORITY_BINDING_ACTUAL_V1.json>)

正常通道仍实计三次和 24,458 读取请求字节，未增加原生 I/O。实际取得独立预期值的来源、认证与预算尚未由这段代码承担。正确的公开对照使用了明示诊断模式，既无正式批准，也不触及保护主件、槽或凭据。下一段真实连接应从已核外层的独立归档取得预期值，而不是让同一个线包成为授权来源。 [相关预算和候选创建器](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_OUTER_CREATION_PAIR_V1.md>)

联编候选为 82,944 字节，SHA-256 为 `88dd61bfca5afe7a2953f21ba71b2135ebd739a949079225e86ff1e2134a2bea`，MVID 为 `46cbaf78-5acc-43e1-a3d1-ae288f2f22e5`。候选内含准入消费门，正式可执行入口、现场独立权源和完整联合证据仍待接入。现有管理员 V2 预检未见派发或回证。正式启动 0 次，唯一额度保留。 [联编候选](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_WIRE_AUTHORITY_CANDIDATE_V1.dll>) · [现场只读预检](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_EXISTING_CONSOLE_PREFLIGHT_V1.md:22>)
