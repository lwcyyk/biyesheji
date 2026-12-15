# 具体等费反驳实例与两个紧边界

## 范围与证据标签

DCL-R6-Research-Bottleneck-Breakthrough，2026-11-17，Asia/Shanghai。ANALYZED：本会话只读源级/文献/数学审查；外部独立复核与动态实验均0。PROVED仅标静态字节核验或所声明数学模型中的证明；CONDITIONALLY_PROVED列明前提，COUNTEREXAMPLE_FOUND区分纸面执行与真实运行，HYPOTHESIS/UNPROVEN/NOT_AUTHORIZED保持各自含义。本轮没有候选实现、原工程修改、模型/参考导入运行、WSL/容器/服务、动态计量、预算或T0。

**本文件给出具体覆盖/反驳见证，严格优势见证保持空。** 全参数、时序和成本见[CONCRETE_COST_WITNESS.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-Research-Bottleneck-Breakthrough/CONCRETE_COST_WITNESS.json)。状态NO_SEPARATION_FOUND，真实全局BASELINE_LOWER_BOUND_UNPROVEN。

## I*：一次丢响应、两任务、无交集委员会

n=1，f_old=f_new=1；旧q1…q4、新q5…q8，各quorum3，q4/q8可故障；A/B独立当前授权且各有原生scope，B有预先当前的独立支持路径。设采用原架构允许的理想P1/P2原生cut profile，A刷新回复丢失、E1不可用；网络分区5个逻辑event slot后恢复。分区仅影响迁移通信/E1，B的独立当前支持和Provider在全部slot可用；业务效果按该理想profile原子完成且无异步尾。双方使用相同根、Gate/Provider接口、checkpoint与数据，额外域/状态/准备费用都计入。

操作顺序：建立A/B scope并批准→A Release/refresh丢回复→Revoke A与Seal并保留charged/UNKNOWN→分区→完整Stop/ReadyState/Activate/ReadyUse接管→查询A原key、cut A、读回A→B执行与读回→相同清理。

|操作|候选|G*|
|---|---:|---:|
|setup_A|1|1|
|setup_B|1|1|
|refresh_A_response_lost|1|1|
|query_A_original_key|1|1|
|cut_A_scope|1|1|
|read_A_postcut|1|1|
|execute_B|1|1|
|read_B_result|1|1|
|cleanup_A_test_scope|1|1|
|cleanup_B_test_scope|1|1|


本例是2次共同setup＋1次既有A尝试＋5次恢复/工作证据＋2次共同cleanup=10，双方差0。2/2是明确选定的理想工作负载费用参数；这些操作是纸面接口实例，没有声称真实Casdoor存在满足该语义的一调用cut或setup/cleanup。保持其理想性标记避免把设计接口当成已部署组件。

5个恢复义务若按已声明的标量profile各需不同端点证据，则至少5调用；此为该profile局部下界。若存在batch、联合收据或更强native接口，G和候选同享，它可能降低两边成本。整个现实算法/Provider类的最优性仍未证；否定必要优势只需上述可行等费G，已经成立。

## T-INFO：必须保留责任数据的紧下界

M=4个可能ID，恰有n=2个pending，每个payload为任意128bit。可区分状态数K=C(4,2)·2^256=6·2^256。若所有可恢复信息（含长度/名字/外部原件）都计入固定总表示，单射恢复要求L≥ceil(log2 K)=259bit，即至少33bytes。

标准G用3bit子集字典序rank加两个有序128bit payload达到259bit；候选可用同法。259bit来自计数法和构造，33bytes只是整字节封装结果，其他DCL元数据另计。Hash可绑定原件，无法独立承载所有这些可恢复信息；外部原件引用必须仍真实可用并计入总保留成本。此下界不要求找到哈希碰撞，也不建立新密码学机制。

## T-OBS：证据宽度下的查询下界

n专指用完双方相同的全部有效缓存/证书后仍未决的独立状态位；已有证据减少n，缓存优化继续对双方开放。固定接口按同一个已认证不变snapshot/version查询这些状态位，每次仅返回至多b个独立lineage状态；也可采用在证实期间保持终态的等价前提。没有覆盖它们的联合cut/聚合查询。任意动态点读欠缺这个稳定性前提，不能据下文的查询次数上界宣称关闭。n=2、b=1时，仅查询lineage1得到closed的观察，同时兼容(1closed,2closed)和(1closed,2live)。若宣称全关闭而未查询2，第二世界反驳它；安全证实全closed至少2次。一般对抗者把live放在未覆盖lineage，得到ceil(n/b)下界，逐组查询在all-closed输入上匹配该界。

允许global cut/snapshot时必须改变这个接口前提，G也可以用同一能力。该界属于受限观察接口的条件定理，既未证明当前Casdoor的b/完备性，也未证明发表新颖性。它把潜在差距的真正来源收敛到“原生证据一次能覆盖什么”，避免把缺接口的G当作更强架构的对手。

FO-P1=USER_APPROVED_SCOPE_ONLY；FO-P2=BLOCKED_NOT_EFFECTIVE；FO-P3=PREPARED_NOT_SUBMITTABLE；FORMAL_ONLY_RESOURCE_GATE=NOT_OBTAINED；FORMAL_ONLY_STATUS=UNRUN_PERMISSION；F1/F4=UNRUN_RESOURCE_GATE；RESOURCE_GATE_PASS=NOT_OBTAINED；PASS_FORMAL_ONLY=[]；PASS_BOUNDED=[]；P2-7/P2-9/P2-12=UNDECIDED，四批准/生效标志false；STRICT_SEPARATION_INSTANCES=0；IMPLEMENTATION_GATE=CLOSED。
