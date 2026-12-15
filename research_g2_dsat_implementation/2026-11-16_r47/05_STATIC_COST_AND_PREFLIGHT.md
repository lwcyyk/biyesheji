# G2-R47：新增字段完整计费与静态准入

字段成本表见R47_EVIDENCE_FIELD_COST_MATRIX.json；包含145项嵌套/叶字段记录，总量仅按根证书加总，避免父容器和子字段重复相加。所有推导使用静态键集合、有限状态字符串、整数宽度和容器递推；没有调用Supervisor的canonical或其他函数。

## 新增字节的闭式界

K为拟用runtime目录项数，计入重复项；控制读取20次、PE片段1次。计数器采用保守40位十进制宽度包络，源代码的数值域/主图停止条件保证实际受控计数小于该包络；输出不截断原值。每条source记录上界649B，数组另付逗号。

- ADMITTED新增PRE_QPC_COST成员：`26831+650K` 字节。
- 最终receipt新增accounting成员：至多14687B。
- 两处新增成员合计：`41518+650K` 字节。
- K=32768的粗范围下，新成员上界21340718B。该值是需求证书的上界，现有证据预算仍为2097152B。
- CHILD_STDOUT/STDERR每帧新增0B，仍为 `264+d(seq)+d(n)+4⌈n/3⌉`，单行上界87672B。

对象JSON长为2+Σ(J(key)+1+value_bound)+(字段数−1)，数组长为2+N×element_bound+max(0,N−1)。新增成员按一个逗号、键、冒号和值计费。SHA包含引号66B，所有新状态使用有限ASCII枚举；每流pending的可选UNKNOWN/数值、两流的4类前缀、确认阶段、身份引用、文件标识、覆盖范围及尾部列表均已计入。

原错误message/traceback等字段不属于新增有界状态，继续保留其原义务与未证容量。新表没有批准R37九组有损表示，也没有用摘要替换原必需内容。

## 明确的容量阻塞

原代码继续要求Child显式cap和933888B，加父witness W≤2097152，故父最大可分配1163264B。仅本保守新增成员证书在K≤1725时可落入该剩余容量；原有ADMITTED/样本/Pipe/receipt还要支付费用，因此1725无法充当完整运行的充分阈值。上界证书超额本身也无法证明实际需求必超额。

另有独立下界：每条成功runtime来源记录的固定键、两个64字符标识、状态/close以及每个数值至少一位，JSON至少444B。K≥2620时，runtime记录本身至少1163280B，已经超过父最大1163264B。该排除范围是“当前逐对象完整记录表示+固定Child预留”的大目录子域。目录格式允许重复项，若某来源目录合法，增加可核对的重复项会逐次增加读取与记录需求；相应额度与完整容量证书仍须独立成立。本轮没有声称本机实际K达到该数，也没有制造OS运行证据。

因此可登记 `R47_ADDED_FIELD_COST_STATICALLY_BOUNDED=true`；`FULL_WITNESS_CAPACITY_PROVED`及`COMPLETE_L0_CAPACITY_PROVED`继续false。需要冻结实际K和字段宽度，核验所有正常/失败完整需求，才能得出真实适配结论。

## 共存与所有权

新增source行、旧self.pins、IO快照、raw/pending/committed字典与receipt可能共存；复制后再JSON序列化，还会持有str、bytes及LF拼接。drain跨轮保留Raw/encoded/frame局部变量，保守再加入2q+2b(q)及对象头，不能沿用R46的875180B分量作为R47完整峰值。

没有新增临时文件、Raw文件、rename或原子发布操作；全部Raw存入原witness。明确自有Win32/FileIO句柄上界仍为8+1，目录仍为Child2+父1。whole Working Set、内核Pipe、哈希/JSON工作区与分配器峰值继续null，全部实测NOT_MEASURED。

## 静态结果与执行门

20项局部检查逐项列于R47_STATIC_PREFLIGHT.json。AST解析通过；保护定义及ABI字节模型不变；63次成功启动封装调用、28次cleanup上界、32槽reserve和至多5次receipt尾部QPC保持。新增PRE_QPC的显式文件close预留1次，与Win32的32槽分别计量。

原null资源、来源、解释器、Driver/Runner、manifest、输出与实例批准门保留。新增读取额度/目录bytes门进一步约束接纳。旧evidence/resource证书的Supervisor SHA不会匹配新源码，后续必须独立重新绑定，无法复用旧布尔标记自动放行。

局部STATIC_VERIFIED成立；整体 `R47_STATIC_PREFLIGHT_BLOCKED`、CURRENT_POLICY_VALID=false、JOB_CREATION_ALLOWED=false、CHILD_CREATION_ALLOWED=false、EXECUTION_AUTHORIZED=false。八项approved_maximum均null，没有准确可执行命令。
