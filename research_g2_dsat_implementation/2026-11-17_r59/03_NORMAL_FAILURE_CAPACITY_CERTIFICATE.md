# G2-R59：正常、失败与2MiB容量

完整正常/失败总量仍为UNKNOWN，但本轮已取得可核对的容量前沿和早期失败接口反证。具体字节数据和输入样例都在sources，未运行探测。

## Producer A的精确等式

设原Policy/Approval长度为p、a，原生上下文头部长度为C，则真实源码1053—1058与Evidence.write给出

`L_A = C + 2(p+a)`。

JSON固定键、四个64字符值、场景、架构、ROOT字段、最小合法数值宽度和LF给出保守 **C≥571**。空image/version只用于更小的下界骨架，未伪装为实际原生身份。

静态尺寸样例为1,048,576字节未批准Policy及210字节未批准Approval；Policy仅在原完整JSON后添加1,045,635个空格，解析对象保持原样。hex总长2,097,572，包装后必需字节至少 **2,098,143**，超2MiB **991字节**。

八个artifact cap都严格为正且和≤2MiB，所以A单文件cap至多2,097,145；该样例距其最大可能份额还差至少 **998字节**。仅为A留出其它七个非空cap，便要求原文对p+a≤1,048,287；这是必要条件，未提供完整可用预算。

## 可达性等级与拒绝效果

尺寸样例的资源和批准保持PENDING/null/false；若直接交给驱动，会在前置门拒绝。本轮没有构造真实批准、实际Build或完整有效来源证书。

条件路径为：对真正可通过其它门的P0添加JSON末尾空白，再由研究者真实重新绑定Approval SHA，且来源读取等门有足够余量；raw内容未被runtime/capacity证书另行固定时，解析字段保持，Producer A按等式膨胀。若证书只证明较小输入域，该域必须在审批或代码中被明确绑定。

故裁决为 **CONDITIONAL_CAPACITY_EXCLUSION**。当前不登记完整获批路径的REACHABLE_CAPACITY_COUNTEREXAMPLE_FOUND。实际Evidence.write会在发布这份超大candidate前拒绝，样例没有证明实际文件写入突破守卫。

## 七字节拒绝输入的明确缺口

`{"z":0}`与`{"z":1}`均为7字节合法JSON，在失败输入域内。普通稳定读取后，resources缺省为空，admit194抛同一RESOURCE_LIMIT_NOT_APPROVED。此时WRITE和ROLE_BUS仍为None，八份P产物创建数为0；main的原始错误参数没有Policy字节或其摘要。

因此P自有产物及其结构错误接口无法恢复这两个不同raw输入。默认traceback不打印locals；内存中异常帧可能暂留raw，退出后持久化仍需要外部渠道。这一反证严格限定P单独接口；原Policy文件、完整argv和独立不可变档案可以区分，但当前没有合格外部绑定与取证实现。

## 正常及失败证书

正常证书按20阶段列出生产者、次数、宽度公式、持久/临时/未知部分。八份唯一P文件和Witness每条记录各计一次，生命周期表中的交叉引用没有重复充账。正常P文件下界包括L_A+5T+2Σd_i；累计写入再加入14个基础协议帧的实际写入，以及stdio和外部观察者。

失败证书逐列覆盖30条路径，包含全部指定失败、预Writer拒绝、原生身份初始化、Reader/queue、祖先终止EOF竞态及P自身失效。能形成main ExceptionGroup时，顶层子异常数P≤10、Child≤2；这不等于完整异常文本宽度。cleanup错误记录在注明进展假设下P≤26、H_s/L_s≤23。

CPython默认组格式器存在宽度/深度设置；当前自建顶层宽度在默认15以内，嵌套原异常和完整错误图仍需证明。格式器、线程excepthook和解释器退出输出没有生产者配额；消费者4096字节chunk与raw cap均不能充当生产总量证明。

## 已证明的守卫子性质

在类型化限额、可信源与标准I/O语义下，八份P文件的实际受控写入前缀≤2MiB，全部Meter计费helper写入前缀也≤2MiB。一次写与Witness未知前缀阻断重试，payload计费由锁保护并先于写操作。

该性质覆盖已接受的显式前缀；完整必需内容能否发布、CPython未计费stderr、隐式物理I/O与外部观察者仍独立。应用额外temp/rename磁盘副本为0；全域原子共存峰值、内存/pipe及外部发布协议待证。

NORMAL_PERSISTENT_BYTES、NORMAL_TEMPORARY_PEAK_BYTES、NORMAL_CUMULATIVE_WRITE_BYTES、最坏失败总量、B_peak及B_remaining全部UNKNOWN。条件尺寸样例的余量仅可写为≤−991，不能推广成所有合法固定配置的余量。
