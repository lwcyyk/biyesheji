# G2 当前主任务状态 V17

Goal服务active；上一轮和本轮均为实质进展。CC02正式两案156 PASS、Root10/S14实际来源组件239 PASS继续复用。正式Native、R56 14/20、原28/54仍0，正式额度消耗0。本轮工程源码、保护副本、ACL及原合同保持；Authority V10未发布或运行。新代码均为已有源码的核算/内存呈现辅助器，完整P4模块、admit、完整controller、Native实例与ABI探测0。

## 实际产物容量门改变了可达分支

V16前的错误呈现夹具将每个artifact cap放宽为2MiB，用于记录表示宽度。它不能直接证明冻结artifact域中的晚失败路径。当前夹具改用原manifest八份真实caps：EXIT2421、OWNERSHIP323303等，所有真实写入均在各自产物上限内。

新增10行含原6个错误角点和4个reader前缀。两项good诊断会使EXIT请求3285字节，先在2421门拒绝，设定的Receipt fsync故障尚未发出。reader前两行也在EXIT门拒绝，后两行在OWNERSHIP门拒绝，未把被拒绝产物当作已写入。本有限状态集合的较小父盒联合投影最小余6166；完整可达域和全部父盒条件继续独立。

reader真实函数体的4个内存输入显示：下一条4字节前缀ReadFile失败且本次返回0字节时，last_raw_hex保留上一份完整消息体，分别为38176、85082、69654、45728个hex字节。原raw_out和原I/O前缀同时保留相同输入。这是既有数据重复的明确证据。最强通用方法可用帧局部状态或无损引用同样处理，未建立对最强通用方法的正分离，研究候选实现0；此处仅观察原实现，所有字段和工程代码保持。

第一版real-cap reader夹具漏设native.meter，实际产生AttributeError，4行原始结果保留，未当作预期PIPE_READER_FAILED通过。新V2补齐接收者，并逐行断言Refusal('PIPE_READER_FAILED')，以下引用以V2为准。

## 指定good()错误子域的完整源级栈

33个显式good调用点全部映射，未发现该方法值作为回调逃逸。以controller主try、cleanup、Native.request_stop为根，得到63条调用路径，最长5帧。原good在call已返回后构造OSError，因此call内部的Python回调此时已退出本错误栈；其它内建/回调错误和异常链继续另算，child_role其它根也未被本项替代。

用原调用位置和原raise/diagnostic构造63份保守栈呈现，原caller函数体及任何原Native实例均未执行。最大JSON1241字节，对应controller→resume→Bus.send→Native.bytes_write→Native.good。补入22字符OSError子类名及可能缺失的光标提示行（最大398字节），得到1669字节上界；无notes/cause/活动context是该子域条件。

把1669字节载体代入真实Writer caps，两行均在EXIT门拒绝：请求4086、上限2421。两行条件联合余9165。该载体是字节上界，不是实际OS异常对象；原始测量栈和完整上下文分别保存。最初栈辅助器因私有库缺copy退出1，原创建柄终态和原stderr保留；后继用小型AST克隆并退出0。

## 动态导入值域的限定实测

在两项Windows环境变量、项目cwd和-I/-S/-B/-X utf8/固定pycache_prefix下，只执行原runtime/parser/diagnostic函数体：10个parser用例中6解析、4准确拒绝，formatter始终width80；两种实际使用编码utf8/utf16le往返；两个固定ImportError名完成诊断。记录219次导入事件，shutil/bz2/lzma及两扩展尝试0。

实际warnoptions空、trace/profile hook空、sys.path只有冻结zip、DLLs及私有运行时目录，meta_path为标准Builtin/Frozen/PathFinder。它补强了固定输入的值域证据，任意codec/import名和并发失败链的封闭证明仍待补齐，_bz2/_lzma来源引用保持。

## 错误源码读取的Raw请求回证

在分析进程中只对已经打开的raw FileIO实例readinto方法包装计数，仍调用原C方法；原FileIO精确类型、BufferedReader和编码流程保持。CPython v3.12.14 bufferedio.c参考源的Git blob e87d04bd07ac8af861966430362368c7702cfe70逐字核验，结合原fileio/fileutils和UCRT binary read路径，解释该缓冲长度与ReadFile请求的对应。没有使用内核钩子；一一对应属于参考语义推导。

| 已观测状态 | Raw调用 | 请求字节 | 返回字节 |
|---|---:|---:|---:|
| P4源码冷缓存 | 12 | 98304 | 89805 |
| P4源码缓存命中 | 0 | 0 | 0 |
| 显式清缓存后P4源码 | 12 | 98304 | 89805 |
| 恢复首次ast导入的额外archive读取 | 4 | 32768 | 32768 |

冷P4加首次ast合计131072字节。初始辅助器已经导入ast，故另做sys.modules冷状态并保留此前暖模块结果，避免漏掉首次导入。所有实际raw文件均关闭。

threading、queue、pathlib、argparse、json.decoder、json.encoder、traceback、linecache、tokenize九个archive源码各一次冷获取，请求分别16384、8192、16384、24576、8192、8192、16384、8192、8192，合计114688，随后暖查询均0。10个源码槽加首次ast按一份安静冷扫算245760，四角色若均发生则983040；后两数是条件算术，正式四角色实际启动仍0。并发首次填充、MemoryError清缓存和各故障路径组合仍无完整上界，未据这一冷扫宣布32MiB适配。

## 下一道实际门

1. 按真实artifact门划分早期、reader、强制终止、上下文链和隐式内建错误，结合字段缩减与Writer拒绝关系完成联合包络。
2. 完成动态导入封闭与Raw源读取的并发/清缓存上界，随后才资格化可选来源精简；本轮引用数量未改。
3. 补齐CLR/PSRP/Loader信任与全体R1–R8，冻结正式输入后安装合格后继，再执行原Native、R56及原回归。

原目标INCOMPLETE、全G4/B–H/R1–R8均false，实际Native超限UNKNOWN。2MiB/32MiB和原默认null未改变；虚构SHA表决0、新研究机制0。主要入口：G2_CAP_STACK_READ_RECONCILE_ACTUAL_V1.json（20项）、G2_REAL_CAP_TAIL_ACTUAL_V2.json、G2_GOOD_STACK_UPPER_ACTUAL_V1.json、G2_REAL_CAP_GOOD_UPPER_ACTUAL_V1.json、G2_IMPORT_VALUE_AUDIT_ACTUAL_V1.json、G2_LINECACHE_COLD_IMPORT_ACTUAL_V1.json。
