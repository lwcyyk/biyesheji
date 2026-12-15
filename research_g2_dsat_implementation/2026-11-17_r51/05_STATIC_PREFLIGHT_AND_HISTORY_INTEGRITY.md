# G2-R51：静态验收及历史完整性

局部18项源码条件已逐项登记于R51_STATIC_PREFLIGHT.json，7项结果不变量见R51_RESULT_REGISTRATION_CONTRACT.json。结论为LOCAL_PATCH_STATIC_PASSED；整体STATIC_PREFLIGHT_BLOCKED。

## 源码核查

前后AST确认只有main节点不同，所有其他模块节点相同。PoisonClassification28源码片段保持22034字符，所有test函数/selector/变体/expected不变；原manifest28项、54变体保持同一SHA。Collector和record_bounded_failure实现未改变。

ERROR赋值先于primary formatter；两个新handler均只写诊断marker并裸raise。成功路径同D、同字段，失败路径无ERROR→PASS/NOT_RUN或容器清空。原outer、finally、文件序、预算claims和退出表达式保持。

本轮没有执行target、--help、单测、suite、formatter、故障注入、Job/Child、Windows资源采样或ETW。普通AST/JSON文法/整数核对仅为分析工具工作，不能登记为运行测试覆盖。

## 登记失败与持久化

status赋值抛出不会执行primary formatter，不会声明RESULT_RECORDED。其普通异常进入原outer，BaseException继续原传播；代码没有内存成功冒充持久化。原writer的write/flush/fsync和输出未知状态未变。

已知ERROR在可写原容器中的先登记顺序修复，不保证任意内存/设备故障下全部原文与事件可靠落盘。fullL0和动态持久化验证责任继续保留。

## 来源绑定仍阻塞

安装后Driver SHA为`d578403369d3e65e8b0dec0748975f14cac9815cb4a80c856097fba269fbb238`，Supervisor的DRIVER_SHA仍绑定旧`28e9ccf96f20a634b274f5350e8044da87b33f0c73905448664a68a3c41c67fd`。当前wrapper会继续拒绝新Driver；本轮保持该门的原有实现。旧704来源快照及所有旧锁保持原字节，新授权代码版本要独立审定。

原nlink冲突、pth、旧7变化5缺失、8类null额度、T20、父尾部/内存和120秒完成责任均未自动通过。Driver原子替换后nlink实测1仅属安装观察，未据此批准整体G4。

## 历史

最终核验2742项基线：活Driver完成一项授权SHA替换，其余2741项相同，51份旧SOURCE_LOCK字节相同，5个旧缺失状态相同。逐项比较见sources/HISTORY_AFTER.json；独立AST和整数字节复算见sources/INDEPENDENT_STATIC_AND_INTEGER_QA.json。

旧Driver采用路径替换，R43与R50历史快照完整。新源码版本保留独立来源责任；新SOURCE_LOCK独立绑定本轮源码与静态材料，旧锁维持历史绑定。

## 后续覆盖

原28项test_T01..T28调用execute/execute_variant测试Runner checkpoint等方法，没有调用本次main故障分支。12条未来需求来自R51原请求，均为规格槽、existing_test_id=null，没有虚构已存在测试或实际PASS。

下一阶段的唯一申请为冻结最小动态验证准入包与补充测试范围。新测试代码、资源/来源/命令与单次运行批准分别列项，当前command_argv=null，实际运行预算尚未批准。
