# G2-R53：故障注入与独立Oracle

原R51 ERROR写入和两个诊断try/except均原样执行。独立观察器只跟踪指定code object，保留main实际results list，使用base dict读取实际内容；没有f_locals赋值。

## 三个事件与四种知识

实际main在call()处收到指定异常对象，形成ERROR_KNOWN。原ERROR赋值行产生ERROR_RECORD_ATTEMPT。原赋值正常返回后的可执行formatter调用行提供store-return观察点，formatter入口再次检查真实行的ERROR及该确认。诊断赋值后的原failure读取行提供独立attach-return点。

ERROR_RECORDED由真实字典内容观察取得，store返回确认另记。PRE失败可保留RUNNING；POST失败可以已经ERROR且接口返回未确认。两者通过底层dict内容和实际控制流判定。

ERROR_COMMITTED要求RESULTS完整内容独立读取相等，并具备open、write返回字节、flush、fsync、close、emitter正常返回的观察轨迹。EARLY单独完成和文件可读都不提交完整case表。物理持久化标志保持false；缺失必要协议确认时ERROR_PERSISTENCE_UNKNOWN成立。

## 冻结故障

T02/T04/T10/T12分别处理formatter异常、其marker拒绝、非Exception传播及outer formatter再失败。T05/T13处理诊断挂接PRE/POST与该marker拒绝。marker或挂接失败不会触碰原ERROR键；接口返回失败与实际底层值分开读取。字典子类只用于冻结映射模型，真实builtin dict的OOM/破坏仍无发生性验证。

T06通过LocalAudit.event在RESULTS真正open之后、stream.write之前拒绝；独立读到空文件并核对未发生write/flush/fsync、已发生close、原费用未退还。T07由模块局部os代理在RESULTS完整write/flush后拒绝native fsync。T08同理处理EARLY；原控制流中RESULTS尚未发射。

T01检查真实返回D的对象身份及两个文件完整子树相等，重复存储分别计费。T09保留RESULTS内D1并让EARLY描述真实输出故障D2，两个错误来源分别验证。

T10和T11各覆盖三种冻结BaseException对象。Oracle检查实际传播对象身份、type和args，并区分普通Exception处理与旁路。SystemExit(0)的subject语义、测试器结论及worker原生退出分别记录。

## Oracle与恢复

检查真实28行身份/顺序/完整键集合、错误与未执行状态、marker、D1身份、D2来源、formatter次数、独占文件集合、文件身份及完整字节。真实emitter和close代码的操作前后事件提供协议证据，adapter自己的成功返回仅作辅助。

成功取得的完整描述符也原样进入受控Witness，文件副本分别计费；缺失原全文保持缺失。观察器失败、source/cap拒绝及未知清理均不能成为PASS。trace/argv及模块适配在finally恢复；每个subject结束后通过weakref与gc检查活引用释放，随后才进入下一变体。

上述均为源码装配与条件路径审查。真实trace事件、原生ABI和文件协议的动态证据当前为NOT_RUN，完整L0等价、Unicode及全局容量继续独立。

新增测试器自身也采用结果先登记：真实exercise入口标记执行，真实main的call事件另记；Oracle/装配失败先把当前变体登记ERROR，再格式化基础设施诊断。当前变体的Witness在调用前建立，finally补充已有描述符、费用和状态前缀；未进入的后续变体保持NOT_RUN。
