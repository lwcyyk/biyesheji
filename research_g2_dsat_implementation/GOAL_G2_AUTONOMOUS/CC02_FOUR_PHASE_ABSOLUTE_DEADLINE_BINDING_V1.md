# CC02 四阶段的绝对工作与收尾截止

## 可证伪的分离声明

输入族为真实外围已发起的运行、带共同单调时钟范围及已耗前置时间。具体取测试频率 1,000、外层起点 1,000,000，Supervisor 在起点后 10 秒完成准备。V37 此时从自己的 now 重新生成 120／150 秒，给出尾端 1,160,000，超出本案原全局上限 1,150,000。被动用线上格式中的时间数字还须有独立联合证明绑定，不能因进程已提升而另得时段。

最强常规方法由真正首次运行控制者记录单一绝对单调时钟，所有角色只使用该时钟衍生的原截止。在该具体输入上它不丢失已耗 10 秒。度量是工作与尾端字段、迟到拒绝、实际 Worker 创建前窗口和未决原资源归属。候选将起点和本机频率纳入 scope 与独立 joint proof 已完全绑定的 budget。固定用同一时域导出工作截止 120 秒、尾端 150 秒；当前窗断言必须覆盖 ingress，文件 Pin 前每笔都在工作窗检查，错或过期在下游新增操作前拒绝。若缺失、错频率、未来起点、过期或跨窗口命令仍能得到派发机会，则否决。

公开时钟和本地映像的只读对照与真实保护槽分开。尚须由实际外围在首次正式动作前捕获同一个运行起点。这一时钟证明不授予正式运行、独立材料或整体 R1–R8 权限。 [V37 的相对计算](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_SUPERVISOR_ENTRY_V37.cs:336>) · [R8 原要求](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_WINDOWS_HOST_QUALIFICATION_DECISION_BUNDLE_V2.md:46>)

## 正常接线与原保管

候选在共同 budget 下绑定 suiteStartQpc 和 suiteQpcFrequency。Supervisor 以实际同域频率检查范围，核 ingress 未越过工作端，再把同一工作端和尾端交给原 RunnerCommand。启动准备已耗时间计入同一运行窗口。各笔映像开启及读取都在工作端前检查。若原流已经打开而后续核验未知，文件原柄从被调用方法交回上层，现有尾部按时关闭或保留原引用。外围已有准备对象在正式同域模式只接受同一起点和频率，并给同一次原柄终态见证设置不可延长的尾端。 [共同时间类](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_RUN_WINDOW_V1.cs.txt>) · [新 Supervisor](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_SUPERVISOR_ENTRY_V38.cs>) · [外围绑定](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_OUTER_BOOT_WINDOW_V3.cs.txt>)

公开六个时钟对照通过。耗用 10 秒时仍给出工作端 1,120,000、尾端 1,150,000，到工作端、未来起点、错频率、缺字段和整数上溢均按约拒绝。实际三柄公开流程在共同起点下拿到相同范围、原句柄真实退出 0，stdout、stderr 均 EOF。请求把外围尾端延长 1 个 tick，已经在真实见证入口被拒。启动准备仍实计 6 次。独立的两项聚焦对照分别验证篡改起点被既有联合预算绑定拒绝、过期映像前置在 0 次时停止。 [实际流程及边界](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_ABSOLUTE_WINDOW_ACTUAL_V1.json>) · [独立证明和过期读门](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_ABSOLUTE_WINDOW_GATE_ACTUAL_V1.json>)

联编候选 102,912 字节，SHA-256 5c36167a8d7d6349a5800c73951e3f1b3a87d1f614cd2957cdde22635a0ea6bc，MVID 428d9dcb-9d6e-4f8f-915a-833174c98db1。原条件工作 896／896 沿同口径。给出的候选只闭合绝对截止的程序传递；实际外围首次发起、全部原生请求和晚返的保管、同次 R3/R5 联合证据仍待真根。候选未发布保护位置，正式启动、凭据库读取、保护区写入均为 0。 [候选程序](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_ABSOLUTE_WINDOW_CANDIDATE_V1.dll>)
