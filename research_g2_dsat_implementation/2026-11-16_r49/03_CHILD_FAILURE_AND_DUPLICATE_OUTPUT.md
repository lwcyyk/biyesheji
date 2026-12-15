# G2-R49：Child失败输入与重复输出

Producer C仅由main的两个except Exception handler调用：1060行测试call失败，1071行装配或前三个产物发射失败。record_bounded_failure返回type、标准格式化文本、status=ERROR、retry=false；没有本地文本长度检查。

## 实际输入族

固定OSError(22,synthetic literal)与PermissionError(13,literal)故障通常被expect_os/refused或专门分支消费，正常匹配不会直接进入C。错误匹配、assertion失败、预算/时限拒绝、Native内存查询异常、target导入失败及handler/formatter失败分别核对。

原生RSS查询分支直接构造OSError(last_error,PROCESS_MEMORY_QUERY_FAILED)，有一个可核对的小子域：按signed/unsigned32位错误整数的保守11位宽度，原ASCII消息≤47字符，JSON字符串≤49B。完整traceback仍要另算。

Unexpected Runner.Refusal可进入inner handler；预期Refusal被局部消费。控制码与Source AssertionError均有有限字面量子域。ValueError/TypeError/UnicodeError、导入/Native/分配异常的全前沿未闭合，逐项保留条件。裸KeyboardInterrupt/SystemExit不被这两个Exception handler直接捕获，cleanup新Exception可使其进入context。

没有在三个项目文件找到显式ExceptionGroup或add_note构造，无法据此排除整个依赖/运行时边界。原68项异常计数没有当作当前28项上界。

## 两个handler与两份文件

首次case异常后循环break；inner handler最多格式化1次。随后的装配/前三次输出故障可触发outer handler再1次。显式格式化调用总上界2。

若内层描述符D保存成功，failure变量引用它：EARLY_FAILURE先写一次，RESULTS稍后在失败case内写一次。stdout.log仅计数，stderr.log仅布尔标记；文件内容不会自动发送到OS Pipe。相同D可以在两个原生文件同时完整存在，每次独立支付JSON字节。

若前三份产物发射失败产生D2，failure被替换成D2，RESULTS中原D1仍可存在。EARLY保存D2、RESULTS保存D1，各一次。内存别名无法免除相同内容的第二份序列化。

若inner formatter本身失败，result.update尚未完成，outer formatter可捕获新异常并保留原异常context；该case可留在RUNNING。outer formatter或finally再失败会绕到未捕获stderr。EARLY、ledger/log、RESULTS的发射位于protected block之后，其失败没有第三次C重试。

## 精确条件式

记J为紧凑ensure_ascii字符串/值的JSON字节数，D为一个完整C描述符的JSON大小：

`D=58+J(type_name)+J(rendered_traceback)`。

第j项失败且inner handler已完成时，n=28−j：

- EARLY_FAILURE：D+1。
- RESULTS：1413+D+3n。
- 同一D两文件：1414+2D+3n。
- 外层替换D2时：1414+D1+D2+3n。

常数包括真实固定容器、状态PASS→ERROR、剩余NOT_RUN、passed及末尾LF；与R48的1400B正常Schema用独立整数路线复核。这里没有产生实际PASS/ERROR结果。

EARLY的65536B cap要求D≤65535。若同一D成功写入两文件，RESULTS≤67029B，两文件合计≤132565B。这是成功共存子域的上界，无法证明任意输入描述符都能通过EARLY。

外层替换时，D2的小尺寸不能约束保留的D1。其两个已接受存储前缀只能用524288+65536=589824B文件cap包络，完整需求仍需独立界。若EARLY过大，它在open之前拒绝，后面的RESULTS也不会继续发射。

上述2份限制针对直接描述符目的文件。异常链/notes/Group内部同一节点的重复，以及未捕获stderr，无法由“两个文件”直接得到全域文本重复上界。
