# G2-R57：完整来源与读取容量

已核实冻结内容快照。当前完整运行时来源闭包、物理对象身份和G4准入继续待证。SOURCE_CAPACITY_COMPATIBLE当前未取得，具体原样704目录的费用冲突已精确定位。

## 源码、数据pin和实际加载用途

| 对象 | 当前受控20变体路径中的作用 | 尚缺内容 |
|---|---|---|
| 新H | 未来实际启动脚本；惰性stdlib及kernel32绑定 | pre-H/bootstrap、加载对象及其费用 |
| R55验证文件 | 同一文件的L/W角色；Worker构造20个Driver模块 | 两进程加载、间接/错误/退出路径闭包 |
| R51 Driver | 完整raw source编译为非main模块，调用原main，固定适配7个接口 | 实际stdlib、异常与linecache读取 |
| Runner | 仍为强制校验pin；局部load_frozen_target经固定sentinel替代 | 本轮没有执行Runner；其强制pin继续保留 |
| 旧Supervisor | 当前路径按内容pin核对，H/L/W不调用其入口 | 原Driver28e9绑定差异及旧G4未获接纳 |
| Python与stdlib/extensions | bootstrap、直接及延迟导入、异常、shutdown | 文件/frozen/cache/DLL完整传递闭包 |
| 系统DLL/API-set | kernel32入口、系统加载依赖与转发 | 实际物理对象及source-at-use |
| Fixture/Policy/证书 | R52计划/fixture/manifest，R54/R55锁及未来master/派生票据 | 全部实际长度、发行信任与使用时身份 |
| ROOT | H以外的启动/监督/尾部provider | 实际源码、来源、主体、成本和资格 |

定位：H193—201、255—282、317—340、556—590；L/W234—249、264—379、838—862、864—878；Driver1035—1106。直接导入边仅描述语法关系，完整可达闭包还需标准库延迟导入及loader证明。两个验证用途文件的定位没有改变来源名单，也没有逐文件删除704项中的任何对象。

-I/-S/-B提供文档所述的隔离、正常site启动抑制和新pyc写入抑制。已有缓存读取、frozen对象、系统DLL以及后续显式加载仍有独立来源责任。System32搜索标志也未闭合API-set、KnownDLL、依赖和已加载模块等路径。官方依据见W35与P02。

## 原样704目录的明确冲突

R48不可变目录K=704，长度和为70,126,955字节；当前守卫33,554,432字节，超出 **36,572,523字节**。此数由原投影重新求和。H278—281及内层338—342在完整读取前检查目录总长，原样提交即被拒绝。

对规范化、稳定、普通路径，令d为含盘符的路径部件数，一次完整read_pin包装费用为2d+5。704项求和19,976次，超过10,000次上限 **9,976次**；尚未加入控制文件、缓存和其它读取。这是完整遍历的反事实静态费用，运行中会先遇到字节目录门。

该冲突裁决范围为SPECIFIC_VERBATIM_704_CATALOGUE_COMPILATION_REFUTED。全部704项是否都是当前局部20变体的必需来源仍未知，因此实际最小闭包的总费用继续UNKNOWN。新H和R55文件并未自动补入旧目录，旧Driver28e9的来源记录也未被替换。

## 当前H额外费用

成功准入路径完整读取次数为19+K_H。已知的6份源文件共498,811字节；另加R55来源锁一次、R54来源锁两次和原资源矩阵一次，**已知小计567,171字节**。

9个未知读取为：master、approval、H runtime证书、H capacity证书、ROOT ticket、inner template、ROOT provider、inner runtime证书、inner capacity证书。于是成功准入完整读取量为

`567171 + sum(上述9份实际长度) + sum(K_H运行来源长度)`。

每个重复读取分别收费。后续4份内层结果读取、cache checks、隐式loader/formatter/退出读取另加。目录长度刚好落在32MiB内，也不能单独证明累计读取费用相容。

内层L/W各自的历史已知预检为11次完整读取、682,409字节、173次包装调用；加5控制文件、K项运行来源、policy先行路径检查和缓存检查。精确套用仍需实际控制记录及路径。R57_SOURCE_CAPACITY_AUDIT.json保存公式与适用条件。

## 继承的来源冲突

历史25项nlink=2冲突全部保留。R54当时报告其中24项仍为2，旧Driver经授权替换后为1；R57没有重新测量nlink，也没有据此解除旧合同。1份distutils-precedence.pth（151字节、SHA 2638ce9e2500e572a5e0de7faed6661eb569d1b696fcba07b0dd223da5f5d224）类型冲突、旧G4的7项内容变化与5项缺失继续保留。

stat前后相等及SHA匹配核实的是对应快照。check/open、ABA、hardlink别名、模块实际映射对象和使用时身份仍待证明。未调用Native FileId或DLL探测。

## 分级结论与最小补证责任

SNAPSHOT_HASH_VERIFIED=true；REQUIRED_RUNTIME_SOURCE_SET_PROVED=false；SOURCE_CAPACITY_COMPATIBLE未证；PHYSICAL_OBJECT_IDENTITY_PROVED=false；RUNTIME_ORIGIN_ADMITTED=false。

补证须给出逐owner、逐阶段的必需来源及逐文件纳入/排除依据，包含bootstrap/延迟/错误/shutdown/ROOT，随后代入重复读取、控制长度及path/cache调用费用。任何来源域修订仍需独立批准。当前守卫和旧冲突原样保留；唯一活动后续申请仍见06报告，来源补证登记为持续门。
