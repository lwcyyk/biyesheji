# G2-R48：Supervisor完整Witness审查

实际代码的显式输出与隐式失效路径已登记22类Producer，见R48_COMPLETE_PRODUCER_MANIFEST.json。完整Witness正常与失败最大需求均为UNKNOWN；R48_FULL_WITNESS_CAPACITY_CERTIFICATE.json保留精确原因。

## 源码可定位的Producer

原ADMITTED、LAUNCH_INTENT、CHILD_SUSPENDED，before/sample/after-exit资源记录，两个Pipe的Raw/Base64帧，最终receipt和其错误/清理字段都计入。ExplicitIO来源记录与Raw确认游标有各自子结构，没有另建Raw文件。

还需覆盖：ResourceObserver捕获的memory_error、来源失败前的继承stderr、Child启动/未捕获异常的stdio、formatter失败、receipt之后的关闭/退出。现有自有witness创建之前的来源拒绝没有独立拒绝receipt Producer，外部取证责任尚未落地；无法将所需拒绝证据默认为0。

## 有限子域的文法界

在所有进程/内存/Job查询均正常表示、primary_error=null、cleanup_errors=[]的子域，用固定键和SDK数字宽度独立推导：

- 资源记录每行≤1895B。
- K704时ADMITTED整行通用上界485071B。
- 无错误最终receipt整行≤23495+P；P为实际Child执行packet路径的JSON编码宽度。
- LAUNCH_INTENT也线性依赖P，所有资源记录累计依赖S，Pipe累计依赖各分片。

完整式子及数值宽度在sources/CONDITIONAL_SUPERVISOR_SCHEMA_WIDTHS.json中。P、S及Raw输入域尚未冻结，不能据此给全程总量。

该子域也无法代表所有最终exit0路径：process_snapshot捕获OSError并附memory_error，sample(after_exit=True)允许UNKNOWN；最后成功返回条件没有排除该错误对象。正常最大需求也需要完整错误消息边界。

## Pipe和四类前缀

原帧长 `264+d(seq)+d(n)+4ceil(n/3)` 保持。q≤65536，Base64最多87384字符，单行上界87672B。stdout/stderr的实际批准Raw cap均为null，完整分片数也尚未取得数值批准。

H个分片满足 `Σb(n_i)≤4ceil(R/3)+4(H−1)`，每帧另付完整头、序号和Raw长度。零字节/极小分片继续消耗头与API名额，不能只按总Raw大小编码一次。已确认帧H受A与W−F接纳界约束，但接纳界无法证明完整Producer输出均被保留。

R47的C≤P≤A≤R及字节/SHA/流内帧数对应原样继承。短写、flush/fsync失败、持久化后ACK失败、提前EOF、Child中断、Job终止与最终失败各自保留未确认尾部；未确认字节无法计入完整证据。

## 新的F耦合排除引理

令A为实际完整ADMITTED行长。原合同给 `A≤L≤F` 和 `A≤W−F`，所以 `2A≤W`。原native Child cap预留固定933888B，W≤1163264。每条成功runtime来源记录至少444B，故A≥444K，并得到必要条件 `888K≤1163264`。

K=1310时至少要求W=1163280B，超出16B；因此当前逐来源完整记录表示在K≥1310时已被该耦合排除。此结论比仅用来源行总量的2620条件更强，完全来自源码与整数不等式。它没有为冻结K704构造出一次合法超额执行，也没有替代其他字段费用。

## 失败Producer仍缺的界

error_record完整type/message，Driver完整traceback及源行/异常链的编码宽度尚未证明。原R37九组有损条款继续关闭；没有采用截断、摘要替代或删除必需内容。

Full Witness还缺S/A、双Raw输入上限及P的数值绑定，来源兼容/审批也尚未完成。故FULL_WITNESS_CAPACITY_PROVED=false。可靠存储假设下的字节需求，与短写/设备失败时最终能留下多少确认前缀分别管理。
