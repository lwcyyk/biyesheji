# CC02 两案独立消费的耐久状态与 TPM 备选约束

**两个 Attempt 保持独立时，单一累计次数无法重建各自是否已占用启动名额。** 逐案位图可以区分这两项状态。标准 TPM 置位命令只合并位图，不提供谁第一次取得该位的独占回证，正式使用仍需独立的可信串行化或已经验证的原子认领。上述两项只讨论防止再次发起。真正的 Handoff、物理进程创建、后续读取和可恢复原件仍分别验真。 [R63 一次 Handoff 的完整语义](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r63/R63_CC02_QUALIFICATION_AND_RECOVERY_PROOF.json:302) · [TPM 2.0 Part 3 第 31.8、31.10 节](https://medias.cdn.trustedcomputinggroup.org/production/Trusted_Platform_Module_2_0_Library_Part_3_Version_184_pub_2337d80b91.pdf)

## 同一可观察状态的两种历史

设 A、B 为两个各自绑定真实 L 决定的案。若唯一从独立存储看到的状态是已占用数量 `c`，在历史甲只占用 A，在历史乙只占用 B，恢复后都看到 `c=1`。两案在此时需要的防重判断相反。只依赖总数和不含实际消耗轨迹的事前 Grant，不能给出两案均正确的结论。这是对顺序自由且只保留总数的情况。它与旧观察到的「同案消费事实已确认、进程效果仍为 0 或 1」是两个不同信息缺口。 [原丢失启动回执与消费事实](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_LOST_LAUNCH_ACK_RECOVERY_PREFIX.md)

若真实权源另行冻结严格发放顺序、每个单调序号对应唯一 Attempt、成员永不重用，并证明允许的动作只能形成无跳跃前缀，则可从断点判断哪些旧序号被占用。该条件不能由已有的十六进制 Attempt 编号格式单独推出。若较晚的 B 可以先进行，或允许认证的废弃编号，计数到达 B 至多在已核前缀合同下证明旧号不再可被启动，不能确认 A 的实际 Handoff。对 TPM 的 orderly Counter，TCG 文档进一步允许在非有序关机后的启动中向前推进计数。没有真实独立事件前缀时，不能把位于推进区间的每个编号解释为已获准且发生的启动。 [R63 原 Attempt 编号格式](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r63/R63_CC02_QUALIFICATION_AND_RECOVERY_PROOF.json:286) · [TCG v184 Counter 启动条件](https://medias.cdn.trustedcomputinggroup.org/production/Trusted_Platform_Module_2_0_Library_Part_3_Version_184_pub_2337d80b91.pdf#page=332)

## 逐案位图及顺序责任

固定真实共同合同 D，把两案各自分配到同一授权时期内不同的位。位置、实际索引、合格主体及真实存储生存期先独立核验，有效角色和两次 L 仍不得合并。若该位图是真正耐久和受保护的，从 `01` 与 `10` 可以区分上面两条历史。官方 `TPM2_NV_SetBits` 把指定 UINT64 形状与现值按位合并，响应表没有旧值或首次取得标识。下列纸面交错足以排除「先查零、再置位、命令成功就启动」的实现合同。

1. 两个提议者都读取同一案的位为 0。
2. 两者各自提出设置同一位。两次合并都可以得到成功和同一个最终位图。
3. 后续同样读取 1 的两者都无法仅凭该状态区分谁先占用。若二者各自根据成功返回创建 P，就失去一次性保证。

这里没有访问或改动 TPM 的任何 NV 索引。成熟的充分条件是排他受信者对同一案串行核对授权和写入，或已经资格化的原子认领。确认耐久占用及原 R63 Handoff 后才允许实际发起。若占用动作已下发但返回、持久化或真实 Handoff 未知，应保留以前缀为准的不可重用判断，不重试启动。真实位为 1 时，可以在其归属与适用条件都成立时阻止该案再发起。证明 P 曾经出现、读到原件或得到预期拒绝仍要看原 Launch Ack 和读取回证。 [TCG v184 置位与响应字段](https://medias.cdn.trustedcomputinggroup.org/production/Trusted_Platform_Module_2_0_Library_Part_3_Version_184_pub_2337d80b91.pdf#page=336) · [原冷恢复失败处理](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_LOST_LAUNCH_ACK_RECOVERY_PREFIX.md)

## 元数据和实际部署条件

沿上轮具名的 `M=4,087`，若另持久记录一个八字节固定宽度位图，名义 M 为 **4,095**，余 **1 字节**。若还需四字节实际索引编号，则为 **4,099**，超 **3 字节**。旧 `attempt_id` 已为 32 个十六进制字符，包含两个具名 64 位值。若已获准的 D 能唯一绑定这两个值与真实索引及角色位映射，可以避免每案重复某些静态标识；本案的新索引身份、授权上下文、回执、时间和真实读写仍须收费。不能只把本地 8 字节复制当作可信独立状态，也不能把同名但经重新定义或清除的索引继承为旧授权时期。 [原 4,087 字节候选](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SIGNED_PUBLICATION_AND_DURABLE_PREFIX.md) · [原 M 归集](D:/毕业设计/research_g2_dsat_implementation/2026-11-17_r60/R60_MINIMAL_PATCH_OR_CONTRACT_REQUEST.json:62)

本轮本机只有只读可见性资料。Get-Tpm 命令可发现，但查询得到的存在及就绪字段无可用值；普通当前环境运行 Win32_Tpm 元数据查询返回 `0x80041003`。安全设备名的小范围枚举没有可见匹配。上述结果不足以判定设备无 TPM，亦没有提供本案可使用的真实 NV 能力。Windows TBS 对 TPM 命令还有控制，真实可用索引、权限、重启和等待均须由合格主体另行验收。未定义、读写或清除 NV 索引，未访问 TPM 的任何密钥或执行实际工程。 [Microsoft TPM 命令控制](https://learn.microsoft.com/en-us/windows/security/hardware-security/tpm/trusted-platform-module-services-group-policy-settings)

**工程裁决**为现有独立耐久 Handoff 仍是首选执行范围，不新增 TPM 为当前强制依赖。TPM 备选只有在存在真实可核的独立授权、位图生命周期、排他认领和资源证明时方可单独审定。下一项沿当前角色审签确认实际提交者和可受信的持久 Handoff 槽，以及是否把可能持普通写权限的进程纳入公开信任范围。正式两案、Native 和定向回归均保持待验收。 [已有角色审签](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FORMAL_ROLE_BINDING_REQUEST_V1.md)
