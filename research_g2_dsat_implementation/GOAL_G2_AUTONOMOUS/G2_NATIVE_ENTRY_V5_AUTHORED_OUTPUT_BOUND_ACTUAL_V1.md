# V5 入口回报宽度与收集条件账

夹具使用 V5 发布构建中相同的 `entry_dispatch_summary`，生成空状态、极宽字段状态和未封存状态。极宽样本将整数设为各自类型可表示的最大宽度，填满 159 字节的错误字段，并渲染 6 路完整摘要。它构造了字段组合，用于检查编码容量。

| 夹具 | stdout 实际长度 | 退出 |
| --- | ---: | ---: |
| 空状态回报 | 650 字节 | 0 |
| 最宽前缀与极宽字段 | 2,551 字节 | 0 |
| 前缀与未封存字段 | 2,242 字节 | 0 |

极宽样本由 118 字节的启动前缀和 2,433 字节的终态回报组成。未封存样本保留 `null` 与 EOF=false。三个样本均完整解析，stderr 为空。字段组合属于合成输入，无法单凭样本证明所有执行路径达到终态。

V5 渲染器只有在内存中生成的终态回报少于 4,096 字节时才写入 stdout。按最多一个换行在 Windows 文本模式下扩展一个字节，终态回报的物理写入上界为 4,096 字节。启动前缀按 DWORD 最大 PID 与 UINT64 最大出生值实测为 118 字节。若 stdout 只包含这两段，使用 V114 的按可用字节读取方式并各计一次 1 字节 EOF，stdout 全文和两路 EOF 请求合计最多 4,216 字节。另一条 stderr 若承载正文，应另计其读取和 EOF 以外的费用。

V113 紧凑计划条件账余 5,691 字节。以上 4,216 字节若此前均未分配，计入后余 1,475 字节。该差额为条件核算，尚须核对输出是否已有重叠预留，并计入 CRT 诊断、传输异常、持柄等待、实际来源和所有失败路径。V114 的 144／151 字节为独立合成用例，未将其再叠加到本次最大全文。

本轮未启动正式 Native，原 R56 和原 28／54 回归启动数继续为 0。Native 唯一额度保留，G2 保持 active。

- [实际渲染夹具源码](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_NATIVE_ENTRY_V5_AUTHORED_OUTPUT_BOUND_COMPONENT_V1.c)
- [极宽及未封存原始输出](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_NATIVE_ENTRY_V5_OUTPUT_BOUND_BUILD_V1/results.json)
- [来源与预算前置](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_NATIVE_ENTRY_V5_RELEASE_BUILD_V1/r2-compact-candidate.json)
