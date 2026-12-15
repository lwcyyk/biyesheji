# G2-R56：可信H单文件实现

H源码实现master准入、ROOT票据验证、独立Job控制、挂起launcher、受限policy派生、实际结果收集、stop/reap和证据收尾。文件顶层只有常量、定义和__main__保护入口，stdlib与Win32均延迟到明确入口；本轮没有导入新模块验证这些行为。

## 独立责任

ROOT须在H初始化前给出来源、PID/creation/image、单调时间起点、内存与尾部保障。H验证自身实际身份、parent PID及当前ROOT Job约束，再创建自己唯一持有的O Job。L/W在O内，H在O外并依赖ROOT保护。ROOT资格当前未取得。

H直接创建和持有L的process/thread/pipe。W仍由固定40de版本L创建、赋予I、验证并恢复。H通过O的原生accounting/PID列表和固定L的OS绑定Worker receipt核对W；Worker自己的声明不授予监督资格。

master缺任何八类批准字典即RESOURCE_LIMIT_NOT_APPROVED。来源/完整runtime不具备则SOURCE_ADMISSION_PENDING；正常、失败、P37、Receipt、bootstrap/tail/pipe成本证明缺失则ARTIFACT_CAPACITY_UNPROVEN。所有门先于Native、输出和L创建。

## 受限晚绑定

研究者未来master须明确批准inner固定模板的完整hash及唯一可派生字段host_guard、approval_record。R55 source/scope/resources/tests/output/cwd都保持固定；H不能把候选或null值变成批准。

H创建受O保护的suspended L后取得实际PID/ticks/image，写入HOST_GUARD、LOCAL_APPROVAL和LOCAL_POLICY三个不可覆盖文件，再恢复L。host_guard绑定当前40de及H源码；RSS证明来自独立ROOT票据，未由Job commit或采样自封。

这属于明确委托下的控制记录物化，不提供本轮执行许可。当前master/ROOT/inner完整模板及所有额度均未获批；派生代码尚未运行。

## 路径与兼容性

H复制并收紧既有词法前提，raw遍历/设备/ADS/尾点空格检查先于normpath及metadata；组件根范围先于open；大小、累计32MiB、调用10000和post身份保留。按R56明确要求，H额外拒绝混合分隔符；已有R55文件允许的形式未被修改，frozen合法路径均保持。

H读取源码、策略、证书和control都有显式费用。check/open、ABA、hardlink/全部别名、loader/linecache隐式读取仍待独立物理来源验证。没有新增native安全打开协议或完整TOCTOU声明。

## 实际结果

H只读取L真实生成的LOCAL_SCOPE、LOCAL_RESULTS、PROCESS_EXIT及CLEANUP，核对完整20身份、Driver hash、实际L退出、Worker记录、O active0/total2及原28/54 NOT_RUN。H没有生成case成功结果来代替真实main返回。

四轴execution/resource/evidence/exit分开。终止请求、Job空、进程exit和所有权close分别确认。H自己的最终Receipt write/close/native exit仍UNKNOWN_UNTIL_ROOT，complete_success=false。源码返回0仅表达已取得的局部接受条件，不能把H实际原生退出或最终尾部提前写成事实。
