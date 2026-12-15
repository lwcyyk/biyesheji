# CC02 Runner 的 stdout 消息管道核验

## 可证伪的分离声明

输入族是当前冻结 Probe 的单次原生 stdout WriteFile 和随后真实 EOF。具体取 8,192 字节输出。旧 Runner 的字节流只能按 4,096 字节分块，至少两次正文读取再读 EOF。最强常规管道方法可使用 Windows 消息型 stdout 并从现有 8,193 字节数组一次接收完整帧，然后对原管道单独确认 EOF。候选采用这一方法，预测实际两笔可取得全部原字节与 EOF。原阶段成功必须观测一次有效正文读取，否则保留原数据并按失败处理。等价的标准消息管道实现可达到相同结果。

目标及错误流语义保持。退化、分段或额外消息不被判成角色成功，已确认 stdout 前缀、独立 stderr 与原四笔／五笔失败预算仍可保留。8,193 字节消息在哨兵处拒绝，实际收到的 8,192 字节前缀仍留存。预计单次标准对照实际少一次读取，前三段均为真成功的原结构预算各少两个工作预留，保守总上界至少少六。度量包含原生 stdout 写请求、实际管道调用、真实 EOF、原字节、既有数组容量和所有拒绝。公开对照只用当前本机普通账户自有临时管道。旧 DLL、真实保护文件和正式额度保持。

## 后继绑定的可证伪分离声明

输入是已实测 Native V25 原字节和当前 V13 的固定运行范围。V29 对这个已验证的确切 DLL 必然在长度和摘要门拒绝。最强常规做法是仅更新实际绑定元组、准确预算字节及启动包成员，保留审签、角色和所有运行守卫。候选 V30 沿用，预计准确的新 Native 内容通过，旧宽度、错 SHA 拒绝。原五层接线仍需对其真实重建产物验证。

## 实测与作用范围

Native V24 从冻结原源确定性重编，逐字节匹配原控制件。Native V25 以真正管道工厂建立普通及保管两种路径，原 Win32 读取模式确认 stdout 为 MESSAGE，stderr 为 BYTE。两种上一代标准实现对单笔 8,192 字节各用 3 读并收 EOF，新版各用 2 读（一笔完全正文和原管道 EOF），原字节逐字节相等。正文仍复用已存在的 8,193 字节数组，没有新增正文缓冲。 [真实管道结果](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_RUNNER_STDOUT_VERIFIED_CHECK_ACTUAL_V1.json>)

两个消息共七字节的对照原样保全，两个正文读和真实 EOF 均记录，无法通过现在的单次正文成功要求。8,193 上溢均按原 CHANNEL_PREFIX_LIMIT 判失败，确证 8,192 字节前缀保持。独立 stderr 保持字节流与 EOF。初次普通夹具把小消息写后立即关闭，实际在原客户端 PID 检查前关闭了发送方。诊断保留了原“管道正在被关闭”以及原生模式。最终夹具等实际读取入口通过连接和 PID 核验后再发，小消息边界得到真实复验。正式逻辑未放松原 PID 或双 EOF 检查。夹具只创建本轮短管道，未调用真实 Launch 或任何登录。 [早退原证据](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_RUNNER_STDOUT_MODE_CHECK_ACTUAL_V1.json>)

## 来源链与调用数量

Native V25 为 47,104 字节，较旧件增加 512。Runner V30 的新元组通过，旧宽度及错 SHA 拒绝。启动包 V3 为 82,889 字节，完整最大源区含 8,192 字节 Scope、Runner、Native 和目录 79,307，仍在 81,920 内。轻量托管 V4、固定原生包装、Supervisor V45 与外围 V13 继续独立锁定该链及原已发布 V13。原嵌入运行时清单精确字节保持。 [Runner 和新试验包](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_V30_RUNNER_SOURCE_BINDING_ACTUAL_V1.json>) · [链构建](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_V30_HOST_CHAIN_BUILD_V1.json>)

外围当前六件原源实计 35 次、475,393 字节，比旧相同调用数多 512 字节。形状正例及五项已知拒绝通过，真实普通新宿主原柄退出 2，两路 EOF，停在原 Job／映像门。初次准备联编时历史宿主清单的源文件顺序与旧模板不同，在唯一替换检查前拒绝，修正顺序后完成，旧构建保持。 [物理正例和拒绝](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_V30_HOST_CHAIN_PHYSICAL_ACTUAL_V1.json>) · [真实宿主拒绝](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_V30_HOST_CHAIN_DENIAL_ACTUAL_V1.json>)

每个成功阶段的条件工作预留从四笔 stdout 收到两笔，真实 8,192 对照测得一笔减额。前三段均通过才能进入第四段，所以末失败仍可使用四笔时，Runner 结构上界由 294 降到 288；全部成功时由 293 降到 285。原失败读预算未扣。整体已列工作条件小计 **896→890**，尚未合入外围双路、卷日志和未归责的宿主开销。正式联合 R2、R5、R8、加载连续性及实际准入包仍未通过。正式四阶段 0 次、余 1 次，保护写入及真实凭据读取为零，调度 active。
