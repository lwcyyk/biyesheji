# CC02 本次合成四阶段的 R3 并存上限

## 可证伪的分离声明

输入族为其他资源与来源完全相同的合成四阶段范围，具体取外围、Supervisor、Runner 与活动 Probe 的四进程并存窗口。旧 V30 的固定上限守卫对该输入必然拒绝，哪怕联合证明其他字段齐备。度量为允许的具名进程峰值、范围外是否可接受第四个进程，以及其余资源前置能否继续独立拒绝。最强常规方法是按独立许可记录限定额度，继续用共同守卫核其他费用。候选对本次唯一证据 ID 和决策摘要绑定的范围接受四，其他范围保持原三。真实 R1–R8 通过仍需该范围的独立联合证据。

对照具体取同一份结构完整的公开范围，预算只分别取三、四、五或把本次决策摘要替换为错值。预测四只在绑定准确的本次范围进入后续准入，其他值按本案和原域分别验证。对第二输入将真实 R5 工作集预算从 268,435,456 增到 268,435,457，预测本案仍拒绝。若超过四、错证据 ID、缺决策绑定或变更联合预算仍能予以准入，撤回候选。使用仅内存的合成守卫样本，保持正式额度。 [四者并存实责](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_CONSOLE_R3_RUNTIME_BOUNDARY_V1.md>) · [原共同守卫](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_SUPERVISOR_ENTRY_V30.cs:148>)

## 决定与实际源码

研究者于 2026-11-25 明确批准本次单套合成验证 R3 峰值为 4。具名角色为独立外围、Supervisor、Runner 和一个活动 Probe。分配本案证据 ID `7cf047890964437e998077f1ad6237a9`。决策原件 SHA-256 为 `fcd983e37c749a3bd59d3ddd0d4814fa2ec5063549b8b3cbe1044de93c66a84b`。这个摘要校验本地登记字节。其权源是本次研究者的明确消息。 [决定原件](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_R3_CONCURRENCY_DECISION_V1.json>)

V31 只对 `mode=run`、证据 ID 及预算中的决策摘要同时吻合的范围采用进程上限 4。联合证明使用独立摘要，且必须绑定完全相同的预算。其他范围的进程上限为 3。R3 的句柄数 48、具名缓冲 256 KiB、无 Job 守卫和 R5 的工作集／私有提交各 256 MiB 沿用现有合同。正式运行仍需要真实保护主件、一次性实际准入、原句柄及两路 EOF。 [V31 守卫](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_SUPERVISOR_ENTRY_V31.cs:148>)

## 验证与下一处准入

15 项内存对照均符合预期。V30 拒绝四，V31 的本案允许四。五、错证据 ID、错或缺决策摘要、非 run 模式、句柄超限、工作集或私有提交各超 1 字节、联合证明不完整均被拒绝。替换联合证明中的决策摘要会触发预算绑定拒绝。R5 状态为 UNKNOWN 会触发联合证据拒绝。联编候选为 77,824 字节。SHA-256 为 `6b06603d45ce263d7a7224300be5321f2baa02385c57fed8781dab0c895a8536`，MVID 为 `e6eff6cb-6b65-4fd0-9e26-19572148557d`。候选仍为库，无 CLR 启动入口。 [守卫对照](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_R3_CONCURRENCY_ACTUAL_V1.json>) · [候选库](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_R3_CONCURRENCY_CANDIDATE_V1.dll>)

只读查询原管理员控制台 PID 61200，查询前后均确认相同创建 FILETIME。该进程所观测的生命周期峰值为工作集 **106,258,432 字节**、私有提交 **75,411,456 字节**。若按这两个数为它预留，其他角色分别有 **162,177,024** 和 **193,024,000 字节**。跨时点历史三个被动角色的工作集样本超出第一项余量，说明旧样本不能直接充当四角色准入。仍缺同次外层开销、在途缓冲、原柄与双 EOF、R5 四角色及适用失败收尾证据。当前终态见证 V5 只汇总 Supervisor、Runner 和 Probe，采用实际第四角色时须在独立联合验收纳入该角色。 [当前只读计数](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_R3_FOUR_ROLE_R5_READONLY_V1.json>) · [现有终态计数器](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_OUTER_TERMINAL_WITNESS_V5.cs.txt:123>)

既有管理员窗口的 V2 只读预检尚无派发和回证。该步骤与 V31 的本案四进程守卫独立，仍须在同一原窗口取得实际子启动与两路输出。正式启动 **0 次**，单次额度完整，G2 调度已恢复 active。 [预检命令](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_EXISTING_CONSOLE_PREFLIGHT_V1.md:22>)
