# G2-R54：正常/失败证据与2MiB

“正常suite”表示20个冻结局部Oracle预期均满足，其中包含19个故意触发subject异常的变体。它与subject无错的T14对照分别管理。本轮没有执行，所有状态仍NOT_RUN。

## 正常分量

源码级条件统计：20次真实main调用、66 callback、37次注入、23次formatter尝试、16份成功返回完整描述符（D1/D2各8）。目标产物尝试76份：74份有完整write返回，2份故意为空；72份协议完成，2份完整可读而fsync未确认。正常suite另有8份root产物，合计84份；169是预留目录表的最大文件数。

目标prefix固定wire长度：STATE_WITNESS16、TEST_MANIFEST546、SOURCE_LOCK469字节。它们由冻结字面schema和完整路径/哈希做独立JSON整数计算取得，未调用目标生产器。

令d1/d2表示真实完整描述符canonical JSON字节数、不含LF。slot2失败时，RESULTS基础ERROR无诊断1480、RUNNING1482；failure成员额外11+d1，format marker额外63，attach marker额外52。典型值为：T01/T09的1491+d1，T02的1543，T03 PRE1482/POST1480，T05 PRE1532/POST1543+d1，T04/T13为1480，T14为1400。T06构造1491+d1但实际RESULTS文件0；T07接受完整1491+d1而持久化未知；T08没有RESULTS发射。

EARLY为d1+1或d2+1，Witness另保留全部返回描述符。D1/D2共享、替换及三文件复制均分开计费，没有用hash代替原文本。d1/d2的全域数值界继续null。

全部正常预期成立时，外层LOCAL_RESULTS固定schema为 **13196字节**，小于其32768 cap；worker summary为51字节。该分量有条件成立，不能推出Witness、Ledger、LOCAL_SCOPE、错误文本、Pipe和H最终Receipt都适配。

## 17条失败路径

R54_NORMAL_FAILURE_EVIDENCE_COST.json覆盖来源、资源、Job、Child、worker加载、Driver mismatch、formatter、marker、PRE/POST、RESULTS write、两处fsync、BaseException、宿主终止、退出未知、Receipt和再次清理。

每条分别标明已完成k个、当前是否实际进入、后续NOT_RUN、已确认前缀、未知持久化和新增记录责任。R53当前变体先ERROR登记、Witness前缀保留的改序已复用；原始结果不会由未来未完成项替代。

T06空文件与T07/T08完整可读文件提供不同持久化知识。已接受字节的未知持久化视图不重复计入；首次/再次诊断、完整错误链与失败Receipt各自需要宽度证明。

F16下Receipt自己的open/write/flush/fsync/close也可能失败。保留既有可确认前缀及UNKNOWN是实际责任；同一失效存储不能提供无条件完整Receipt保证。H负责L最后输出/退出观测，H自己的最后tail仍需ROOT。

## 全局预算

20×36864=737280；worker三份root cap327680，worker合计1064960。launcher cap229376，其中Receipt65536与raw131072已包含。内部总cap **1294336**，相对2097152差额802816。

在raw生产量各满足观察cap且bootstrap≤4096条件下，加入131072+4096得到1429504，条件差额667648。原生Pipe已接受量、内核缓冲、shutdown、H控制及最终收尾仍未知，不能将该差额称为完整余量。

R53应用代码没有临时文件或atomic rename，当前额外磁盘发布副本为0；原始文件、未知尾部、JSON/str/bytes/hash副本、全部retained描述符、linecache和raw可同时存活。RAM/内核峰值与H的temp/发布策略仍未证。

旧B的Child933888和W最大1163264属于原28/54+Supervisor配置，不与当前A费用再相加。新A的L/W/F、每行限额、Child/H分配及Receipt预留仍待批准和证明。R54_GLOBAL_BUDGET_AUDIT.json登记GLOBAL_BUDGET_PROOF_UNPROVEN。

## 反例检验范围

本轮没有构造到针对冻结20变体的完整可达证据容量超额实例。任意长RuntimeError字符串无法免费加入已冻结种子；最长有效路径、完整错误链、各分量同时最大及R37逆关系也未证明。

已完成的两条具体反例分别是路径根判断和原样704来源编译，均不冒充R7输出容量反例。没有容量反例仍需保留ERROR_TEXT_CAPACITY_UNPROVEN及正常/失败/Receipt/全局容量UNPROVEN。原 `R(E(x))=P37(x)`、全文、args、OS/frame/source/context义务保持，未批准截断、摘要或新Codec。
