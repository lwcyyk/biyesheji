# 当前原生 Entry 预留与旧 R6 账的版本差额

以 V205 未发布 Entry 的原 `entry_apply_dispatch_limits` 运行内存配置对照。夹具使用工作 600 次、收尾 400 次，六路原始流候选上限 `8192,8192,0,8192,0,409600`，并将命名内存候选设为 16 MiB；计划与证书中的输入逐字一致。

| Entry 自身写入候选 | 实际局部门结果 |
| ---: | --- |
| 114,010 | 拒绝：`ENTRY_DISPATCH_TRACE_RESERVATION` |
| 161,831 | 拒绝：`ENTRY_DISPATCH_TRACE_RESERVATION` |
| 161,832 | 局部门接受；调用记录预留为 161,192 字节 |

该边界等于 `8192 + 153 × 1000 + 640 = 161832`。640 是当前源码的领取记录预留；它与六路原始流各自的费用分列。夹具未验证实际继承向量、来源、发行者或完整调用上界，1,000 次是具名候选条件。

## 与旧账的对应

V8 账中的 Entry 114,010 字节来自较早 C# Authority 的前缀／尾包形状。当前原生 Entry 使用不同的调用记录与领取预留，不能将旧行直接作为其局部准入份额，也不能把两者简单相加作为同一次运行。

在以下条件同时成立时，可作一项分配算术：保留 V8 的 P／H／L／W／S 各行、独立 Root 原始流 16,384 字节及尚未验证的外围 82,944 字节，将 Root 行换为 V211 的 140,288，并以当前原生 Entry 在 1,000 次调用条件下的最低自身预留 161,832 替换旧 Entry 行。

| 条件份额 | 字节 |
| --- | ---: |
| P／H／L／W／S 原候选行 | 1,748,451 |
| 当前 Root 局部最低值 | 140,288 |
| 当前 Entry 自身局部最低值 | 161,832 |
| 独立 Root 原始流候选 | 16,384 |
| 外围暂列额，待独立证明 | 82,944 |
| 合计 | **2,149,899** |
| 高于 2 MiB 的条件分配差额 | **52,747** |

保持前四行时，留给外围的算术空间为 30,197 字节。外围实际需求、当前 1,000 次调用是否覆盖全部正式路径、各候选是否可安全重分配均未证明。此表没有证明实际正式运行超限，也没有削减原始证据；其他尚未计价的成本继续单列。

组件 PID 3512 的原柄确认出生与退出，退出码 0，双路 EOF。正式 Native 启动 0 次、剩余 1 次，G2 继续进行。

- [实际局部门对照](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ENTRY_R6_ALLOCATION_BOUNDARY_COMPONENT_V1/terminal.json)。
- [夹具源码](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ENTRY_R6_ALLOCATION_BOUNDARY_COMPONENT_V1/probe.c)，SHA-256 `f46a6a3c257742e254fb0ee0f9a290fe85e1f6c0e033d956e06d092ce12d20bf`。
- [旧 Entry 账的来源](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_AUTHORITY_SEAL_BRANCH_BOUND_V1.json)。
