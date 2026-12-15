# G2-R51：ERROR先登记的实际补丁

原1059行捕获case Exception时，test_id已确定，调用失败事实已知；旧1060行先求值record_bounded_failure(error)，成功后才执行result.update(status=ERROR,failure=D)。formatter抛出时update未调用，原结果可能停在RUNNING。

## 新控制顺序

1. 捕获原Exception，保留原result/test_id。
2. 1061行直接在原字典写status=ERROR。
3. 1063行调用原formatter，返回值暂存局部diagnostic。
4. 1068行写入原result.failure字段。
5. 原failure变量绑定已存D并break。

没有新结果容器、并行状态机、登记helper、重试或测试修改。原结果机制就是results中的字典行；没有借用用于MODEL A01的State.observe_result来重复登记。

## 两个最小异常边界

formatter抛出BaseException时，在原行加diagnostic_status=FORMAT_FAILED_FULL_MESSAGE_NOT_PRESERVED，随后裸raise。诊断挂接抛出时加DIAGNOSTIC_RECORD_UNCONFIRMED，再裸raise。第二种状态不把“已生成但挂接未确认”写成formatter失败。

这两个handler均不清空状态、failure或已有记录。原outer Exception handler和finally保留；BaseException的既有传播类型/退出代码也保留。原先未由Exception分支分类的测试级KeyboardInterrupt不会被新增为ERROR。

formatter及挂接成功时没有新字段，仍把原返回D放入failure；statusERROR提前可见是本次授权的时序变化。完整反射callback/源版本/Formatter等价不由本轮证明；原R50边界继续。

## main外保持

AST核对确认模块其他所有节点相同；PoisonClassification28的完整源码片段相同，28个test函数/选择器/54变体及fault输入未变。record_bounded_failure自身、所有Collector和codec均未改。

来源/输入校验、独占输出、主循环break、前三文件发射、outer处理、EARLY→ledger/log→RESULTS顺序与退出表达式相同。补丁只改变指定内层handler和其元数据。
