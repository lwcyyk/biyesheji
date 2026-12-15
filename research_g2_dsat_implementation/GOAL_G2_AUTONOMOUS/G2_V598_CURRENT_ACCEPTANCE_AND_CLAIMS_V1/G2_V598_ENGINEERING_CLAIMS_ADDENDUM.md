# G2 工程证据补记（V598）

本补记承接 V3 工程验证正文和原 G2 验收范围。两项 CC02 结果可用于各自限定的论述。完整 G2 仍有九项验收未闭合，正式 Native 的唯一运行额度尚未消费。[前一证据版本](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_THESIS_ENGINEERING_EVIDENCE_V3.md>)

CC02 合成实验的第十次尝试中，ObserverBefore、Writer、Recovery 与 ObserverAfter 按顺序实际执行，四个角色均退出 0。原进程终态、回证和 R1–R8 均在该次冻结范围内验收。结论适用于进程重建，Windows 重启和断电耐久性仍需各自证据。[四阶段原验收](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_ATTEMPT10_R1_R8_FINAL_ACCEPTANCE_V1.json>)

CASE_A 与 CASE_B 的冻结范围是 Policy。两次独立恢复已验收，156 是同一验收记录中的检查项数，实验单位仍是两案。该结果可支持对于两个具名拒绝场景的恢复结论。Approval、承载准备与正式 Native 的范围各自独立。[两案原验收](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FORMAL_ACTUAL_TWO_CASE_FINAL_ACCEPTANCE_V2.json>)

R56 已取得同一个普通 W 的 14 模板、20 变体、37 注入和 66 回调组件回证。现有 77 件产物的清单及回读已关联到 W 的原始双流和原过程。本项没有完整 ROOT/H/L/W 的现场派发。原 28 项／54 变体的 R47 对照在一个 201 字节文件上复现了旧准入漏计 EOF 的情况，22 件系统对象的旧计数也已对上。上述对照分别支持同一 W 的组件行为和前置读账纠正。两套正式回归均待运行。[R56 同一 W 回证](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_V586_R56_W_EVIDENCE_COST_JOIN_V1/archive_cost_join.actual.json>) · [R47 读账对照](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_V585_R47_PRE_QPC_READ_AUDIT_V1/read_floor.actual.json>)

当前 Native 的普通冷启动观察记录了 31 个映像路径。若逐件完整读取其清单中的物理正文并各请求一次 EOF，单是这批映像就需 **37,908,663 字节**，较 32 MiB 参考多 **4,354,231 字节**。把审计打开的文件、命名映像和发行者清单按 File ID 归并后，条件请求为 **41,899,848 字节**。即使只从这个账面条件中去掉 `libcrypto-3.dll` 的正文及 EOF，仍需 **36,670,423 字节**。三项数值均为固定全读路线的请求下界，冷启动没有逐个重新读取映像并证明其中已消费的代码，也未建立未来选择子集的来源权源。[冷启动原始观测](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_V597_COLD_SOURCE_FOOTPRINT_V1/source_footprint.actual.json>) · [来源计费比较](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_V597_COLD_SOURCE_FOOTPRINT_V1/source_route_comparison.actual.json>)

P 的晚回执失败对照把写入和读入数据替换为内存流，保留冻结的错误处理路径，用原版本 CPython 实际渲染异常组。预设预算下，37,186 和 37,187 字节的相邻前缀分别使 P 产物刚好容纳和超出 3 字节。同一个 4,096 字节被拒块在非帧路径渲染为三份十六进制文本，在帧路径为两份。该结果约束具名失败前缀的证据开销。发生频率、全域最大值、真实失败是否与其他保留对象同窗，均需同构建正式取证。[相邻边界与拒绝分支实测](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_V596_P14_BH_FRONTIER_CONTROL_V1/frontier_and_copies.actual.json>)

V577 的原管理进程经 PID、创建 FILETIME 和映像匹配，重开的只读查询句柄在采样前后都报告存活。该次观测可引用工作集和 Pagefile 峰值，无法补出原控制台持有的终态、两个 EOF 或完整进程树 R5。原尝试保持 UNKNOWN，V591 发布回证仍待原控制台。[V577 只读采样](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_V588_V577_CONSOLE_CUSTODY_READBACK_V1/manager_counter_sample.actual.json>)

正式 Native 启动 0 次，剩余 1 次。正式资源八项仍无实际批准值。归档索引按原 11 项要求列出证据、适用范围及缺失项。
