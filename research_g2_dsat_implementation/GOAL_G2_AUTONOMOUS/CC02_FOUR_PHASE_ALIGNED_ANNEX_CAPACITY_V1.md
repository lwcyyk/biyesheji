# CC02 对齐扩展区与原 Runner 日志容量

## 可证伪的分离声明

同卷实测表明原布局 89,832–98,303 的全零范围，即使原位精确清零或 4 KiB 对齐清零，仍被 NTFS 报告为已分配。具体对照是使用最大 8,192 字节 Scope、现已压缩的 Runner 原件 7,946 字节和现 Native 50,176 字节。再用验证过的 Deflate 保存 Native 后，预期原 catalog 端点能落在 65,536 之前；把日志逻辑起点设为 131,072，二者中间即可放整段分配单元。强常规将其显式清零并直接查询未分配范围。候选用同样方法，以实际新 Annex 122,600–131,071 的同柄查询证明可行性。若实际追加开始后该区仍显示已分配，或非零首末字节分别不能被拒绝，则撤回该方向。允许等价的序列化和同卷对齐的常规方法可达到同样结果。

度量是完整恢复 Native 原 SHA、原范围、追加前后逻辑 EOF、额外准备调用、持久文件最大现有限制与最宽合法 Runner 日志。原 262,144 字节总限保持。另以正常阶段原生产上界和互斥的最终扩展写核对日志容纳，若任何实际原域不能证明落入新起点后的宽度，就不实施布局。此轮只是同卷公开自有文件和静态入口证据，无生产源码、原受保护主件或正式运行。


## 具体新坐标与原容量

Native 原件 50,176 字节，经标准 Deflate 实际为 24,115，解压原字节完全一致。按现有已压缩 Runner、目录及 Scope 的实际原长度，Scope 8,192 源终点为 56,773，正式 Scope 2,923 的终点为 51,504，均早于第一道 65,536。两种实际自有文件中，清零整 64 KiB 段后，待用 122,600–131,071 扩展区均能用一次查询核零范围。追加实际小正文到 131,072 后仍空洞，首、末各写单独非零立即得到已分配结果，原来源和追加正文完整。没有对正式主件做本轮变化。夹具首次生成的数据记录因 PowerShell 向算术传了枚举结果停下，显式转换单值后完成并回收本轮物件。[真实两组新布局](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_ALIGNED_ANNEX_CAPACITY_ACTUAL_V1.json>) · [执行夹具](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_ALIGNED_ANNEX_CAPACITY_FIXTURE_V1.cs.txt>)

保留 262,144 全量上限，新日志逻辑宽度 131,072。实际旧 Frame 以 320 字节原范围头渲染 5,479 字节成功正文，输出 7,664；最宽双路、两份头对照输出 99,001，小于既有传输上限 99,168。当前实际生产 guard 对成功 Probe 报告按 5,479 预估。用旧准入行 8,192 预留、三个先通过阶段 3×7,664、最后 99,168 扩展作条件合计 **130,352**，余 **720 字节**。保留失败追加及撕裂写的独立前缀分析，尚未冻结所有可接纳的日志情形。[精确 Frame 及条件容量](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_ALIGNED_ANNEX_CAPACITY_ACTUAL_V1.json>) · [旧 Runner journal 顺序](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_RUNNER_V32.ps1>) · [固定输出生产上界](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_QUALIFICATION_PROBE_V16.ps1>)

按新坐标，可将空白检查五笔缩到一笔，条件尾部约节省四次。旧 139 保守底账相减仍为 135，尚未计双路尾读。初始化稀疏标记、有限实际写、逻辑伸长和整块清零的正常段费用都要单独计。这个结果支持进一步审定而尚未进入正式格式。下一步是把压缩 Native、逻辑 EOF、偏移、最大日志与所有 ownership 在一个正式候选链共同绑定，余项仍待解决。正式四阶段启动 0 次、额度余 1。[边界和预算](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_ALIGNED_ANNEX_CAPACITY_JOINT_DELTA_V1.json>)
