# G2-R54：运行来源、旧pin与路径反例

快照层面四份工程SHA及Python、原manifest均已核对。运行层面分开登记：SOURCE_SNAPSHOT_VERIFIED成立；LOAD_CLOSURE_STATICALLY_REVIEWED表示已检查声明；RUNTIME_ORIGIN_ADMITTED=false，RUNTIME_ORIGIN_UNPROVEN保留。

R53/R51直接stdlib导入、builtin/frozen模块、缓存选择、ctypes、System32 kernel32/API-set/forwarder、msvcrt和新H依赖尚未构成获批完整闭包。新局部入口使用-I -S -B，-S只排除正常自动site启动，不能豁免旧R47的.pth白名单或所有动态来源责任。

## 已排除的具体编译

R48完整候选K=704，长度70,126,955字节。R53 validate_policy的catalogue字节守卫为33,554,432，差额36,572,523字节。

对稳定、存在的普通路径，R53 read_bytes每次需要2d+5次显式包装调用：每个路径分量一次exists与lstat，再加stat/open/read/close/stat。704项合计19,976次，已比10,000守卫多9,976次，尚未计入其他control、cache和核验操作。

因此原样编译清单的路线被具体排除。代码会先在目录字节门拒绝；19,976只是完整遍历的条件成本，没有执行相应读循环。此结论不排除更小的充分来源闭包，其最小性与可获得性仍未证明。

历史25项nlink=2与distutils-precedence.pth冲突保留。对原25项做本轮metadata复核，其中24项仍nlink=2，旧Driver一项经过先前获准的R51路径替换后nlink=1；这不自动接纳旧R47来源。旧7项内容变化、5项缺失及候选旧Driver版本关联也保持。当前批准Driver为d578403369d3e65e8b0dec0748975f14cac9815cb4a80c856097fba269fbb238，旧Supervisor仍固定28e9ccf96f20a634b274f5350e8044da87b33f0c73905448664a68a3c41c67fd。

## 新的预批准路径反例

R53 checked_path检查绝对路径、UNC/ADS与reparse，却未拒绝`..`或先统一根目录语义；read_bytes和validate_policy采用词法is_relative_to。

实际存在的公开合成输入路径可写作：

`D:\毕业设计\research_g2_dsat_implementation\..\auth-lifecycle\tests\fixtures\dsat_commit\FROZEN_INPUTS.json`

它规范化后是：

`D:\毕业设计\auth-lifecycle\tests\fixtures\dsat_commit\FROZEN_INPUTS.json`

目标为14,062字节现有普通文件，全部相关祖先在本轮metadata快照中无symlink/reparse。词法research根判断为true，实际规范根判断为false。它也满足policy的.json后缀及词法parent根判断。R53第216行读取内容，之后第218行才检查policy schema，资源与批准门更晚。

这是针对现有预批准根目录谓词的完整静态见证；使用了实际存在的公开合成文件，无需创建数据。没有调用目标函数或CLI，没有生产秘密读取或实际利用结论。直接规范路径本应在read_bytes允许根集合外，`..`别名使它被当作research内路径。

证据含原字符串、规范路径、完整文件SHA、逐祖先metadata和三个原函数源码，见sources/PATH_SCOPE_COUNTEREXAMPLE.json。该问题独立于R7容量和R51 ERROR保持命题。

下一步优先申请仅修复现有R53文件的checked_path/read_bytes/validate_policy：在任何越界文件探测/读取前拒绝遍历/歧义拼写，并按统一的路径分量语义验证根和固定文件。保留原UNC/ADS/reparse/类型/长度/SHA及14/20预期，不扩展白名单。本轮保持1ddb3a34cc845950ed1dfc481039bad25c439af9a7706ffdd5d8daa60ada3a45原字节。
