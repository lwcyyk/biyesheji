# 新 Root 报告预留与旧 R6 候选账

使用当前未发布 Root 候选的原 `root_configure`，以 V13 草稿的 Root stdout 份额 0、stderr 份额 8,192 字节为输入，在内存中核验写入份额边界。夹具将与本项无关的命名内存候选设为 16 MiB，以单独到达写入份额检查；它没有运行 Root 入口、创建 Job 或修改正式配置。

| Root 写入份额 | 原函数结果 |
| ---: | --- |
| 116,736 | 拒绝：`ROOT_PAYLOAD_VECTOR` |
| 131,071 | 拒绝：`ROOT_PAYLOAD_VECTOR` |
| 140,287 | 拒绝：`ROOT_REPORT_AND_RAW_RESERVATION` |
| 140,288 | 该配置函数接受 |
| 294,912 | 该配置函数接受 |

最小份额为 **131,072 报告预留 + 0 stdout + 8,192 stderr + 1,024 固定预留 = 140,288 字节**。V13 草稿中 Root 的 294,912 字节通过这个局部门；V8 候选账的 Root 行 116,736 字节无法直接作为当前 Root 的写入份额。两个文件均是未生效、不同版本的草稿或候选。

## 与旧 V8 候选的条件合账

若把 V8 的 Root 行解释为 Root 写入份额，并保持 V13 的 0／8,192 原始流候选及 V8 其余各行不变，替换差额是 **140,288 − 116,736 = 23,552 字节**。包含 V8 中尚未证实的外围 82,944 字节预留时，原条件合计 2,078,525 增至 **2,102,077 字节**，相对 2 MiB 高 **4,925 字节**。这是候选分配证明缺口；实际同次用量及实际超限保持 UNKNOWN。

在上述其他行固定的前提下，Root 最多可分配 135,363 字节；扣除新报告及固定预留，仅余 3,267 字节给两路 Root 原始流。原始流是否可用该份额覆盖正常与失败路径尚未证明，不能据此缩短完整原文义务。也可通过其他已证份额的同次重新分配消除差额；外围实际需求及其他尚未计价费用仍须证明。这里没有改写任何额度。

V13 的 294,912 仅表示旧草稿在 Root 局部门通过，无法自动放入 V8 联合账；真实最终清单、Entry／S 候选、受保护来源和所有生产者的完整预算仍须统一。

组件 PID 23388 以原柄确认出生与退出，退出码 0，stdout/stderr 分别 EOF。正式 Native 启动 0 次、剩余 1 次，G2 未完成。

- [五个配置边界回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ROOT_R6_ALLOCATION_BOUNDARY_COMPONENT_V1/terminal.json)。
- [夹具源码](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ROOT_R6_ALLOCATION_BOUNDARY_COMPONENT_V1/probe.c)，SHA-256 `8dc5259d7f3bb0d48e47467dc81e75eb518bd349003302a08e1ad88c65daa6b6`。
- [原 V8 条件账](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_TIGHT_NATIVE_JOINT_RESOURCE_CANDIDATE_V8.json)。
