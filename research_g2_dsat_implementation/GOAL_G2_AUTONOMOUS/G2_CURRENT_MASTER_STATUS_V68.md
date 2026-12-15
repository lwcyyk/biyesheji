# G2 当前主任务状态 V68

Goal active。CC02正式两案156项PASS继续复用。正式Native、原R56 14/20/12、原28/54均执行0次；正式额度消耗0，剩余1。

## P13实际保护发布

P13已按持续授权进行一次CREATE_NEW发布。保护主件99552字节，SHA bf3c8a8e4526ac73984fec5f70c7889f800e8bbddd24adacfc19b7fa4b449958，File ID为ea66413a66410931f5b41b00000002000000000000000000。实际管理员发布，BA所有、DACL受保护；独立普通主令牌完整回读的File ID、SHA及DACL一致，写打开返回Win32 5，写分发0。SDK最终句柄0，发布进程原句柄终态0。外层Process.Dispose返回，其native CloseHandle返回值未暴露。

旧五个保护对象字节摘要继续匹配。当前S21／Root18／Authority6／Loader6仍绑定P12。P13为PUBLISHED_UNBOUND_UNQUALIFIED，原入口运行0；下一步进行后继调用者的精确绑定。

## 失败容量的来源细化

源程序P最多拥有9个Native所有句柄，barrier时7个。17条句柄绑定一致的关闭故障内存路径最大EXIT为14370字节，落在原候选16KiB内。V67的16／32次关闭状态箱保留为格式观察；其费用不作为本P拓扑可达前缀的反例。

停止、子进程观测、关闭、查询及等待故障的128个内存组合最大EXIT为25468。补入两个原reader目标在内存中的真实执行后，完整emergency及raw前缀均保留；reader异常处理正常返回。Windows同次调度仍UNKNOWN。

在明确的时钟返回／BOOL故障域内，最多17个返回槽被保留。这些时钟故障发生在Native事件写入之前，故扣除对应未发出的witness事件；后写入中断扣减0。补齐DWORD、错误子类、计数器和子进程字段宽度后，witness界392495、EXIT界27134、ownership界256019。

## 待应用资源候选V8

| 项目 | 候选份额 | 已核故障域条件界 | 余量 |
| --- | ---: | ---: | ---: |
| witness | 393216 | 392495 | 721 |
| EXIT | 32768 | 27134 | 5634 |
| ownership | 294912 | 256019 | 38893 |

witness较V7减少32768，EXIT增加16384，全部证据份额合计905216，净减少16384。全所有者R6保留既有未证外围份额后的算术总量2078525，距2MiB余18627。P13固定源字节条件总量33392584，距32MiB余161848。这些均未应用到运行输入；通用失败、全部外围费用及正式资源资格继续false。

## 剩余准入门

完成调用者绑定，以及writer／formatter／后写入中断／更早watchdog异常链／constructor／H-L-W失败族的完整容量与来源账；补齐实际锁与CPU、完整G4、外层CLR／PSRP／collector和R3／R5／R8。固定2MiB／32MiB、原完整Hex字段、八类默认null及全部历史证据保持。完整验收INCOMPLETE。
