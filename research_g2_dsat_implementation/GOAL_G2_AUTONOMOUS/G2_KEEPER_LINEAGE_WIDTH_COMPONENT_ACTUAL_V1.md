# 角色一致性检查的报告宽度边界

使用 V205 未发布的实际检查函数，在独立组件中构造完整 ASCII JSON 并验证长度边界：

| 输入形状 | 实际结果 |
| --- | --- |
| Root 报告总长 131,072 字节 | 接受身份形状 |
| S 报告总长 262,143 字节 | 接受身份形状 |
| S 的 `before_own_report` 子对象 65,535 字节 | 接受身份形状 |
| 同一子对象 65,536 字节 | 拒绝 |
| S 报告声明长度 262,144 字节 | 拒绝 |

65,536 字节边界来自既有 JSON `parse` 的 `DOC_CAP`：新检查单独解析 `before_own_report`，因此该子对象须严格小于该值。组件中的长字符串是合成填充，用来核验解析门；它们没有证明实际报告所有可达形状的宽度。V15 真实 S 报告的该对象重新紧凑编码为 1,619 字节，V205 的 S 报告编码样本为 1,458 字节，均是样本值。正式接入前须依据当前 S 报告生成器及所有可达字段证明该对象宽度满足解析门，或另行修复后再验证。

组件使用 QPC 频率 10,000,000 Hz；一次具名 Root 解析为 835 ticks，S 的一次测量含缓冲填充为 2,267 ticks。这是当次观测，不是最坏时间或完整运行时上界。组件原进程 PID 15576、退出 0，原柄出生与终态一致，stdout/stderr 分别 EOF。

该检查未执行真实报告读回、正式发行者或 Native。正式 Native 启动 0 次、剩余 1 次；2 MiB／32 MiB 与完整 R1–R8 的资格继续待证。

- [组件源码](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_KEEPER_LINEAGE_WIDTH_COMPONENT_V1/probe.c)，SHA-256 `b33cb5862b27a69df42e2700b3fd48ee979cfff6eb6e0690de691c43cebc535f`。
- [原进程和边界回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_KEEPER_LINEAGE_WIDTH_COMPONENT_V1/terminal.json)。
