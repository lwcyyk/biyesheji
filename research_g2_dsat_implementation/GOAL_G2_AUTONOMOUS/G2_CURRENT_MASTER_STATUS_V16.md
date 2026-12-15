# G2 当前主任务状态 V16

Goal服务active。上一轮与本轮均为实质进展。CC02正式两案156 PASS与Root10/S14实际来源组件239 PASS继续复用。正式Native、R56 14/20、原28/54仍0，正式额度消耗0。本轮未创建Root/S/P/H/L/W或Job，P4完整模块导入和执行0；只读来源核验及隔离的抽取函数/呈现辅助进程独立登记。Authority V10仍未发布或运行。

## 真实错误和读取前沿

冻结stdlib.zip为410527字节、SHA-256 002cb3205697f247004dd442834b7686a78a989e2c561c8e764af4b914ef2e26，实际包含64份.py源码、展开1598210字节。最初V1按pyc假设准备，断言在任何成员写入及worker启动前停止，空V1目录保留。V2在新目录按真实源码准备，并由固定CPython3.12.14只编译/分析代码；68个模块代码对象（含冻结模块）、477条import指令已落盘，未执行完整P4模块。

普通导入图包含argparse→shutil→bz2/lzma路径。原P4的HelpFormatter始终传width80，原标准库只在width is None分支import shutil。移除该不可走的普通边后，图中_bz2/_lzma路径消失。编码器选择、warnings选项、ImportError建议和固定扩展加载的动态值域继续独立补证；当前两份引用保持，精简未激活。

对实际缺失文件和目录各做一次只读FileIO打开，通过原io及diagnostic函数体取得FileNotFoundError和PermissionError完整字段。首次诊断实际回读辅助源码与保护P4源码，第二次命中linecache，格式化打开0。该回证记录open事件，原始ReadFile请求字节仍UNKNOWN，未把打开次数充当读取上界。固定CPython帧来源为stdlib.zip内的traceback.py、linecache.py、tokenize.py；库源码文件受原archive pin约束，错误格式化时仍会产生相应读操作。

## 错误文本来源锁

通过GitHub工具取得CPython v3.12.14的errors.c、fileio.c、fileutils.c、posixmodule.c原始参考源；4份本地文件的Git blob SHA-1均逐字匹配。另保存当前Windows SDK中8份UCRT参考源。参考代码与实际PE构建同源关系继续单列，完整G4保持待证。

当前已pin的ucrtbase.dll，公开__sys_nerr/__sys_errlist只读回证给出_sys_nerr43，44项表内容与固定CPython的对应os.strerror值相同。完整表最长35字节；参考Windows errno映射的闭合输出集合最长32字节。CPython参考逻辑对errno1..42直接使用该表，域外errno另走FormatMessage，现已区分。参考FileIO write/close及fsync错误路径不传filename，_commit失败设置EBADF9；打开/元数据失败的filename路径仍独立计价。只读CRT访问2次，未输入任意地址。

## 六个新增错误组合

在原18字符时钟、6152字节原文对的同一个尾部模型中，分别采用真实CRT文本、完整表角点、独立字段宽盒，并增加抽取的Native.good函数体。good()的call由固定返回元组替代，原Native实例、ABI和原生探测调用均0；两次实际good函数体诊断保留DWORD最大错误及最长API标签。

| 条件对象 | P产物/协议/stderr投影 | 原父盒下余量 | PE子集父盒下余量 |
|---|---:|---:|---:|
| 同辅助器基线 | 1730532 | 1933 | 6201 |
| fsync EBADF＋映射关闭错误 | 1730546 | 1919 | 6187 |
| CRT完整表角点 | 1730558 | 1907 | 6175 |
| 独立类型/errno/文本宽盒 | 1730598 | 1867 | 6135 |
| good诊断＋CRT尾部 | 1732288 | 177 | 4445 |
| good诊断＋独立字段宽盒 | 1732340 | 125 | 4393 |

所有6个辅助进程原柄确认退出1，stdout/stderr原始文件各自EOF及句柄关闭保存。退出1为原异常组呈现的预期结果。原main/尾部抽取执行6次；原admit、完整controller和Native实例0。good诊断目前两层合成调用栈，完整Native栈、reader紧急记录及其它故障族继续待定价；独立字段盒只作表示上界样本，未被声称实际可达。

## 已有来源中映像集合的收紧

用原始只读句柄重新核对S已登记31份来源：File ID、长度、全文SHA-256及首64字节均匹配，SDK计538次、请求23246977字节（含其元数据维度），最终句柄0。31份中22份具有PE所需MZ头，其余9份为已核数据/源文件。未来两份有效JSON Policy/Approval在支持编码中的初始字节也与MZ不相交，仍保留完整原字节。

在S14已有“映像路径互异且逐项匹配pin”的前提和标准Windows映像加载语义下，晚分支映像数量可按22定价，来源pin仍保守保留33。正常Windows模块枚举、实际文件集合保持及无PEB/映像元数据篡改是推导条件，完整G4继续独立。没有新增过滤器、改变工程源码或删除来源文件。

原生产编码器重算：晚S报告由170774降至166506，减4268；Root晚报告100364保持。原late18模型合计2090938、余6214；本轮六个组合最小余4393。全域宽报告仍S257256、Root215849，存储份额262144保持。此前335次工作门、20组Y轮询、65414前缀和7798后缀结论复用。

## 继续推进的实际门

1. 构造并定价完整Native异常调用栈及reader/早期/强制终止组合，当前两层good诊断与六个条件对象只覆盖指定子域。
2. 关闭动态导入值域，完成出错时linecache/ZIP源码的原始请求和并发费用；在此之前继续保留_bz2/_lzma。
3. 统一CLR/PSRP/Loader权源及全体R1–R8，冻结真实正式输入后再次按相同范围计价；合格后才安装控制后继并执行Native、R56及原回归。

主结论仍为INCOMPLETE；实际Native超限UNKNOWN。没有扩大2MiB/32MiB、改变原null默认额度、伪造SHA表决或替换原合同。P4、Root10、S14、R62/V3及保护对象原字节保留；新研究候选与分离主张0，沿用通用验证和已有编码器。

主要入口：G2_ERROR_FRONTIER_RECONCILE_ACTUAL_V1.json（17项），G2_P4_ERROR_IMPORT_ACTUAL_V2.json，G2_ERROR_REFERENCE_AND_CRT_ACTUAL_V1.json，G2_P4_ERROR_TEXT_CORNERS_ACTUAL_V1.json，G2_FIXED_SOURCE_PE_INVENTORY_ACTUAL_V1.json，G2_PE_SUBSET_REPORT_ENVELOPE_ACTUAL_V1.json。
