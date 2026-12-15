# 既有通用 Root / S 基线的最小接入

沿用研究者持续工程授权。当前工作为已选 Win32 通用基线接线与错误修补，研究候选机制新增 0；对最强通用方法的研究分离声明新增 0。原研究候选的实施门槛保持。

## 固定接线

派生 S9 和 Root V5，原 P2、S8、Root V4 原字节保留。Root 将两个 DuplicateHandle 结果加入原三路 stdio 的唯一 HANDLE_LIST：

- 原 Root 进程：PROCESS_QUERY_LIMITED_INFORMATION | SYNCHRONIZE（0x101000）。
- 已回读的 Y：JOB_OBJECT_QUERY | SYNCHRONIZE（0x100004）。

Root 在 S 初始线程恢复前核验实际 S，并设置和回读 S 的 hard working-set max。Root 自身也在 Y 配置后设置并回读同一限制。S 通过 NtQueryObject 回读实际 GrantedAccess，清除两柄继承位，核对 Root PID、十进制创建 FILETIME、映像、主令牌与同一不可变代码对象。S 再核 Y 的原始限制、Root/S 同组成员关系和本进程的 hard working-set 状态。两柄保留到 S 最终关闭阶段。正式 P 仍沿原独立 G/R/O/I 逻辑；S 在 P 恢复前设置并回读对应 hard working-set 参数。

Root/S 的代码对象仍完整散列，新增持久证据分别记录本次散列和预期摘要；当前实际读取节省为 0。提供者元数据沿用已匹配的现有证据，完整 G4 资格继续待证。

## 有限组件入口

新增固定 --binding-inspect 模式，须绑定受保护 manifest 中的组件名称、仅一次 S 启动与 0 次 P/正式 Native。Root 建立 Y 后只启动一个 S，S 核验上述绑定并返回，不进入 formal_proofs / policy_instance / run_subject。该组件预留两个进程、一项 Y、两份原始 stdio（各≤8192）、两份报告（各≤262144）、新控制目录 2 项；源读取候选每角色≤1 MiB、共同≤2 MiB，证据≤1 MiB。时间沿既有 90/115/120 checked 口径，未知保管和零自动重跑保持。

源码、保护输入准备及组件工作由现有总授权覆盖。组件实际运行前仍须核对当前源码、来源、参数、资源与唯一组件消费状态。正式 Native 的全部 G4、B–H、R1–R8 标志保持 false，原八类默认 null，完整 2 MiB /32 MiB 合同保持。

## 静态与实际验收

静态要求：P2 全字节保持；S9 原 formal_proofs、policy_instance、run_subject、普通 Native 分支继续保留，唯 create_child 增加恢复前 WS 设置/回读；Root 原正式 false 门先于消费与创建。新增二柄在返回后立即登记、一次关闭、严格白名单继承。缺参数、权限宽于查询、身份/Job/WS 不符时停在 P 之前。

实际组件通过须有同一原 Root/S 的 PID/出生时刻、各自真实退出、Root 所持原 S 句柄、两路原始字节与 EOF、Y 提交/回读/总数2/末态仅 Root、S 绑定报告与最后关闭结算。失败与 UNKNOWN 保留，正式次数始终为 0。
