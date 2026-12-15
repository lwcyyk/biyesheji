# G2-R52：入口、故障模型与独立判定

推荐实施对象为 **A_LOCAL_MAIN_EXTERNALLY_CONTAINED_DESIGN**：一个新增验证文件内实现可信launcher、worker、注入适配器及独立oracle。当前文件尚不存在，A的实际执行准入为REJECTED_UNIMPLEMENTED_UNAPPROVED。无外部监督、无独立结果观察的同进程简化方案予以拒绝。

## 真实代码边界

未来worker读取并校验完整Driver原字节，用非__main__模块名加载完整冻结模块，再调用该模块的真实main。禁止摘抄main、AST改写、字节码补丁、替换TEST_IDS或执行Runner。当前回合仅解析源码，尚未进行上述加载。

真实main的parser、循环、状态写入、两个新try/except、outer/finally、文件顺序与返回表达式均保留。成功委托路径使用原record_bounded_failure、emit_owned_evidence和close_owned_resources。受控全局接口的逐项替代与损失范围见R52_INDEPENDENT_ORACLE_CONTRACT.json。

FaultSchedule、真实源/批准gate、输出目录预留、Runner loader和原suite构造由明确标注的局部适配器替代。这是一份针对控制流的unit合同；原R43/R47批准gate、G4、原28/54及真实认证过程保持独立。未来原ID出现在合成结果行中时，LOCAL_SCOPE必须说明其合成性质，原测试状态维持NOT_RUN。

## 登记与输出注入

普通用例保留实际plain dict。T03/T04/T05/T13通过精确code-object过滤的trace在results初始化后取得实际list，替换选定第二行的映射对象，保留test_id和初值。PRE在base store之前抛出；POST在base store之后抛出。观察器用base dict读取实际内容，单独记录store返回确认。该模型验证映射接口故障；内置dict真实OOM、堆损坏及任意重入的发生性仍待独立证据。

trace只用于保留引用、观察及限定位置安装适配器，避免f_locals赋值。实际异常事件与预定抛错意图区分；观察器自身失败应登记基础设施ERROR/BLOCKED，禁止由缺失事件推定PASS。main导入完成后，仅Driver模块的os全局换为代理，原进程共享os模块保持。fsync指定位置拒绝发生在native调用之前；其他操作委托原模块。测试器自己的独立读取及证据落盘使用原始引用。

RESULTS写边界拒绝发生在真实open/create之后、stream.write之前，可能留下空文件；fsync拒绝发生在真实write/flush返回之后，可能留下完整可读文件。full payload费用继续入账，失败路径没有退费或重试。

## 四种知识状态

| 状态 | 独立证据 | 关键限制 |
|---|---|---|
| ERROR_KNOWN | main真实exception trace事件确认来自callback的对象身份及case/slot | 与结果字典内容独立 |
| ERROR_RECORDED | 观察器读取实际保留行，status为ERROR | store正常返回的确认另记；POST可能内容已变但接口返回失败 |
| ERROR_COMMITTED | RESULTS完整write/flush/fsync/close/emit返回轨迹与独立完整读取相符 | 属输出协议确认；EARLY单独完成不提交整张case结果；物理持久化仍未证 |
| ERROR_PERSISTENCE_UNKNOWN | 缺失或失败的相关协议确认、异常中断或未证原生状态 | 可读文件与内存ERROR均不足以升级 |

这些事实可以同时成立，并非四个互斥标签。被测程序自己的返回和新marker均只作为输入证据。oracle还核对原始容器、时序、完整文件内容及subject异常；每个判定失败保留原证据。

## 隔离与监督责任

拟建可信launcher先创建专用worker的suspended进程，绑定已批准的owned Windows Job、active-process-limit1、kill-on-close、无breakaway、身份/句柄白名单和资源guard，核对后resume。worker全部20变体顺序执行，每变体采用新subject模块并在finally恢复trace/argv/适配器；保存规定证据后释放frame、结果list、exception/traceback和模块活引用，再进入下一变体。失败清理保持BLOCKED，防止跨变体污染或峰值1与实际保留20模块相冲突。

宿主对launcher的bootstrap/导入/父进程成本与外部截止负责，launcher对worker负责。尚缺已实施入口、来源闭包、外部宿主界面和成本证书，当前执行继续BLOCKED。Job commit限制与RSS具有不同含义，观测到峰值也不能自动给出全域上界。

方案B使用既有Supervisor完整gate，受到旧Driver pin、全28资源/G4/容量及缺少main故障选择接口共同阻塞。改一个pin不足以产生本轮覆盖。本轮保留B的源拒绝门，选用A的独立局部实施规格；无需提交B更新为当前下一项。
