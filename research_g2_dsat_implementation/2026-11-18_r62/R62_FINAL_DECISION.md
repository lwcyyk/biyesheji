# R62 CC01 四函数实施裁决

**局部静态验收通过。完整执行准入仍为 BLOCKED。** 研究者的 APPROVE 事件 R61-CC01-APPROVE-001 与 Profile R60-A-S128000-C4096-M4096-v1 匹配。Profile SHA-256 为 8a9b24926932669336e5a12f6c2e6886784842904646aaf4f7a72bc4ef5f4895。R62 附件已独立授权本轮实施与静态验收。

仅修改合成探测驱动中的 admit、validate_limits、controller、main 四个函数，新增辅助函数数为零。原 SHA-256 为 36be4f25a0879149d2cffd56b9e313e5d98ecaba66d911469ca914fca3aa4b12，新 SHA-256 为 bdfcd8a6ff0a66536aa6640aa588ed638e3174939c2c91ed5667ce65da2d3d73。修改前后源码及差异已封存。[源码](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py) · [完整补丁](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r62/sources/CC01_FOUR_FUNCTIONS.patch)

admit 保留原路径、访问和资源检查。Policy 单份超过 128,000 字节时在其 JSON 解析前拒绝，两份实际原文合计超限时在 Approval 解析前拒绝。编码、BOM、换行和空白均计入。原八类资源门继续决定何时允许读取 Approval。

validate_limits 要求 Policy 和容量证书提供完全匹配的 cc01_profile。它按现有控制文件入口核验 R61 决定记录的固定路径、长度和 SHA，再核对唯一批准事件。四个角色均到达该门时，新记录累计增加 35,168 个读取字节和普通路径下 40 次显式 I/O 包装调用，费用计入原读取预算。SELF 的长度增量另计。

controller 按 Evidence.write 的字段合并和规范序列化规则测量完整空 Hex 头部 C。S≤128,000 且 C≤4,096 时，填入原文后的 Inline-A 长度 C+2S 最多 260,096 字节。实际单文件额度、P 余额、联合余额、同伴额度及其他产物保留都参与写入前检查。剩余 Witness 容量已包含失败预留，已确认前缀只从未来需求扣除一次。P 的四个控制帧分别保留额度。检查本身只读计数，原 Writer 承担一次实际载荷记账。

当前 CC02 元数据生产者集合为空，M 实际为零。4,096 字节用于合同边界及带未来归档的保守公式 5S+C+2M≤652288。A 的 655,360 字节规划包络与 B—H 的 1,441,792 字节规划份额合计 2 MiB。局部字节包络和显式额度检查成立，B—H 完整需求及全局适配待证。

main 在预 Writer 拒绝和 A 未确认时，通过既有异常组附带读取及交付状态。两个 7 字节输入在普通读取成功后均为 RAW_CAPTURED，Approval 为 UNREAD，恢复为 EVIDENCE_INCOMPLETE。读取或写入结果不明时为 EVIDENCE_UNKNOWN。原异常对象、既有前缀及关闭逻辑保留。固定状态描述的规范 JSON 上界为 465 字节，位于独立失败通道。异常组包装、解释器 stderr 和外部尾部的完整费用仍待证明。

| 问题 | 静态裁决 |
|---|---|
| Q1 审批与摘要 | 事件、Profile、R60 原文和源码基线均匹配。 |
| Q2 修改范围 | 一个源码文件及四个批准函数，新增辅助函数零。 |
| Q3 S | 按实际返回的原始 Policy 和 Approval 字节合计。 |
| Q4 C | 使用完整最终上下文和相同序列化规则，计入转义与 LF。 |
| Q5 M | 现有归档元数据生产者为空，实际 0。4,096 用于未来包络。 |
| Q6 越界拒绝 | S、C、M 判定早于 A 写入和全文 Hex。M 的非零边界按合同算术检查，当前无非零运行路径。 |
| Q7 Inline-A | 已批准子域上界为 260,096 字节。 |
| Q8 共存包络 | 合同保守上界 652,288 字节，规划包络 655,360 字节。 |
| Q9 预 Writer | 记录已读、未读和未知状态。完整恢复依赖合格的 CC02 提交。 |
| Q10 原义务 | 全文 Hex、原异常、来源身份及资源拒绝门保持。Job 阶段及后续控制流字节相同。 |
| Q11 历史及执行 | 核验 3,114 项，除获准的驱动差异外 3,113 项一致，含 5 项既有缺失状态。62 份历史最终锁匹配。动态执行为零。 |
| Q12 唯一下一步 | 独立审批 CC02 预 Writer 原件保管资格及尝试绑定审定。 |

19 项边界矩阵均保留 NOT_RUN。验收依据为 AST、四函数遮蔽后的原字节比较、独立序列化算术、异常路径审查与 SHA 回读。八类资源批准值均为 null。Native、Job、Child、测试、采样和 ETW 计数为零。实际运行权限为 false。 [静态证明及机器状态](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r62/R62_PATCH_AND_STATIC_PROOF.json)

唯一下一阶段申请聚焦现有受控保管和启动交接候选，核对预 Writer 阶段选中的原件能否绑定实际尝试并遵守元数据及共存包络。发现缺口时定位首个缺失接口。 [CC02 审定申请](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r62/R62_NEXT_AUTHORIZATION_REQUEST.json)
