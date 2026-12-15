# 当前容量门与组合关闭核对

目标调度为 active，G2 保持未完成。CC02 已通过的156项核对继续复用。当前正式 Native、R56 14/20及原28/54执行均为0。本项新增研究机制0，P、S与历史文件保持原字节。

## 新增真实回证

后继夹具完成28个具名组合行：七个尾部阶段分别发生 write/flush/fsync/close 首故障；只有首故障实际发出后，后续关闭故障才生效。执行的是提取后的原 Evidence/main/controller 尾部及内存流。固定CPython3.12.14使用原C终端，父核验器保持原进程句柄直至真实退出，保存两路原始输出。

28行均真实退出1。最大具名R6行是Receipt fsync同时遇到Receipt close故障：P共存1,143,118、协议177,200、原stderr542,176，合计1,862,494，加入S之前余234,658字节。它的原异常组有2个直接成员，异常上下文保留原fsync错误。

全组合集合的最大stderr为546,115字节，来自首个witness write故障加后续关闭故障；其P物化前缀较短。公共角色份额需覆盖各自包络，单一路径合计则按该行自己的数据计价。当前最大行与最大stderr分别登记。

新增离线回证84个文件，共15,335,530字节，夹具解释器启动28次。这些属于离线核验准备，正式Native额度消耗0。该有限集合补核了组合关闭费用，完整Native可达性、早期故障、reader应急、C返回slot恢复及格式化/CRT失败包络继续待证。

## 现有准入公式

controller在写入SOURCE_AND_PLATFORM_LOCK之前执行：

`inline + other_caps - witness_paid + 4*(4+frame_bytes) <= P_allocation - S_reserve - payload_spent`

同一已经支付的witness在两边相消。剩余的准入必要条件为：

`inline + other_caps + four_control_reserve + S_reserve + peer_allocations + prior_nonwitness_payload <= joint_payload`

当前宽型模型的P产物向量合计1,143,250字节；四条P控制写入为3,280，其他角色协议为173,920。将28行加入后，公共outer-stderr候选至少需覆盖546,115。以下各行都是该具名模型的分配算术，实际Native超限保持UNKNOWN。

| 分配方式 | 四条P预留 | 加入S自身控制/回报/外围前的条件小计 | 条件余量 |
|---|---:|---:|---:|
| 当前frame=65536 | 262,160 | 2,125,445 | −28,293 |
| 仅把frame改为当前模型最大44251 | 177,020 | 2,040,305 | 56,847 |
| 按当前四个P消息结构计价（待完整适用证明） | 3,280 | 1,866,565 | 230,587 |

现有模型的stderr.raw为0字节，validate_limits要求每项artifact cap为正。因此真实候选R7至少再加1字节；上表三个小计各加1，余量各减1。完整失败stderr.raw及其他未计字段的实际包络可能还需要增加。旧V1计算结果保留，正文在此明确补足该正值条件。

若仍以原文对≤12,000、Attempt原文218和外围观察候选32,768计价，源结构四消息方案留给S完整报告的条件上限为185,600字节，再减去其他尚未定价的失败需求。32,768只是一项候选分配；实际外围正常、异常及结束回报需求仍须证明。12000为拟用具体输入的计价假设；CC01已批准的128000域保持原样。

S的REPORT_CAP=262144保留NUL后最多容纳262143字节。这个拒绝/存储边界只能证明被接受长度；对完整报告需求仍须逐项计价。S完整报告需要按实际引用集、路径转义宽度、trace各API数量、最后发布及释放路径证明落入剩余份额。

## 可直接推进的最小工程工作

1. 先按固定源码证明P的BOOTSTRAP、两次RESUME及ARM_BARRIER各自的身份字段宽度和一次发送条件，覆盖故障前缀。完整适用性齐备后，再从当前P派生后继版，仅细化controller控制写入预留，维持原Codec、原字节、单项cap和超限拒绝。
2. S使用当前原report和trace格式，对拟用物理引用集、实际路径、各API首失败/收尾次数及最后关闭给出完整报告上界。真实原文需求与存储cap分别登记。
3. 合并未定价的Native/reader/slot/终端分支、32MiB来源读取、R3同窗、R5峰值和R8结束保管，再形成真实派发证书。

以上工作处于用户现有授权范围。当前停止点是完整容量/来源/资源证书的技术证据门，审批数量保持原状。本轮P/S实现改动0、正式运行0。

来源字段澄清：旧G2_TAIL_FIRST_FAILURE_MATRIX_ACTUAL_V2.json的source_sha256对应V2夹具源码ba800f4d…，每行state文件的source_sha256对应P源码2907d7c5…。后继矩阵已把project_source、fixture_source和renderer_source分开登记。旧字段和旧文件字节保留。

计数字段澄清：组合矩阵每行的failed_close_attempts实际记录了该行所有write.close尝试，包括首故障之前的成功关闭。G2_CAPACITY_RESERVATION_ACTUAL_V2.json逐行保留该原计数，另按首故障操作位置给出actually_faulted_closes和具名对象；费用采用实际发出的全部调用，成功项继续计费。
