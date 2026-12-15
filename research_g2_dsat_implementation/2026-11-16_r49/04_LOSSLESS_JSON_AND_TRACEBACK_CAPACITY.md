# G2-R49：完整文本、JSON字节与格式化语义

当前源码使用sort_keys=true、ensure_ascii=true、separators逗号/冒号、allow_nan=false、indent=None，UTF8写出并在每个文件/JSONL记录末加1个LF。字段排序改变排列，标点与字符串转义均已计费。

## 三种长度

记J(s)为含双引号的JSON字符串ASCII字节数。Python码点数、严格UTF8字节数和JSON长度分开：

| 字符数据 | 码点数 | UTF8字节 | J(s) |
|---|---:|---:|---:|
| A | 1 | 1 | 3 |
| 双引号或反斜杠 | 1 | 1 | 4 |
| LF | 1 | 1 | 4 |
| NUL、DEL | 1 | 1 | 8 |
| 中 | 1 | 3 | 8 |
| U+1F600 | 1 | 4 | 14 |
| 单个高代理码位 | 1 | 严格UTF8未定义 | 8 |
| 相邻高低代理两个码位 | 2 | 严格UTF8未定义 | 14 |

精确规则为 `J(s)=2+Σw(c)`：普通可打印ASCII为1；引号/反斜杠和五种短控制转义为2；其他C0/DEL/非ASCII BMP含代理码位为6；非BMP标量为12。故J(s)≤13len(s)+2；不能直接用len或UTF8大小代替J。

字符串数据核算发现：一个U+1F600与两个U+D83D,U+DE00是不同Python字符串，却都序列化为相同的双代理转义JSON；json.loads把后者恢复为单码点。完整Python str域上的编码并非单射。Unicode标量子域可逆；该代理码位组合能否进入冻结项目Producer尚未证明，未将此字符数据示例登记为可达容量反例。若原L0域已经排除它，仍需证明两个新Producer实际满足该前提。

## 两个容器的精确式

对S当前5字段投影：

`S=54+J(operation)+J(type_name)+J(message)+J(errno)+J(winerror)`。

对C当前4字段描述符：

`D=58+J(type_name)+J(full_traceback)`。

固定数已含键、冒号、逗号和括号；LF另加1。对stock builtin OSError，可条件表示消息关系：若strerror长度m、路径长度n_i、错误数字宽度d，则原字符串可用 `d+12+m+Σ(10n_i+4)` 保守界，J再按12倍+2计。m、n_i未知时，该函数无法变成固定适配证书。

CPython AMD64构造成功的str具有Py_ssize_t长度域，提供机器表示级有限包络。这并不证明所有原异常都能成功格式化，也不能推出2MiB适配；本轮没有登记可达无界文本。

## traceback源码规则

核读的traceback.py源文件匹配R48快照；未来实际cache/frozen加载等价仍由G4负责。当前C不传limit，标准库会读取sys.tracebacklimit。项目没有以此建立原始frame数量上界；递归限制也无法普遍约束通过重新抛出累积的traceback长度。

每帧文本包含文件、行号、函数、源码行，Python3.12还可加入PEP657列位置和caret。380个已锁定源码文件行宽≤271码点/275B JSON，只约束这些行。完整filename/function/position、loader/source可用性和总帧数未闭合，MAX_FRAME_TEXT_BYTES与MAX_TRACEBACK_FRAMES保持UNKNOWN。

chain=true按cause优先，否则在未suppress时使用context，循环由seen处理。seen能够抑制遍历循环，无法作为输入节点数量或全部原关系的无损编码证明。

标准库默认max_group_width=15、max_group_depth=10；重复帧在3次后摘要其次数。异常组可达性尚未闭合，无法把默认省略当作批准的输入限制。重复帧摘要有计数，其是否保留所有必需位置细节也需明确对应。

notes进入format_exception_only；Sequence逐项转str，其他notes使用repr。capture_locals=false避免locals repr，notes异常分支仍可能调用repr。_safe_string采用裸except，渲染失败乃至该处中断会返回替代文本；notes读取失败也生成诊断替代。替代文字无法履行未取得原全文的无损义务，原长度/摘要也不得补造。

## 无损合同结果

S没有采集原traceback/chain/notes/args，完整L0对应未建立。C原样保存标准格式化输出，这个事实无法自动证明对全部原异常元数据无损。原R41.exception_record还明确保留FULL_EXCEPTION_TEXT_PRESERVED=false和完整义务，它的1024/16384等诊断界不能移作S/C全文容量界。

R37的九组有损条款继续未获批准。本轮没有新增截断、改名、摘要替代或编码实现。可逆文本域、原字段映射和原生/格式化错误域共同决定完整无损证书，目前为LOSSLESS_CAPACITY_UNPROVEN。
