# G2-R49：Supervisor异常输入域与路由

Producer S位于error_record 128–130行，保存operation、type(error).__name__、str(error)、errno和winerror五项。直接调用点12个。完整调用表在R49_EXCEPTION_PRODUCER_CALL_GRAPH.json；输入域逐族见R49_EXCEPTION_INPUT_DOMAIN.json。

## 入口切分

PolicyValidator.validate、参数解析、WindowsApi/Deadline/Output构造均位于supervise受保护try之前；它们的来源/策略/导入错误进入独立的未捕获stderr路径，未进入S的primary error_record。不得把全部启动异常都计入该Producer。

受保护体及cleanup的主要输入包括：require产生的AdmissionError、Win32失败转换的OSError及builtin子类、输出路径与FileIO异常，以及运行时分配/中断。ValueError、TypeError、UnicodeError等候选须验证实际操作条件；已验证plain JSON和SDK类型排除了很多畸形输入分支，不能仅凭handler宽泛就声称全部可达。

AdmissionError的单字符串控制码有源内有限子域。全模块常量超集最长39个ASCII字符，操作名超集最长28，故五字段投影≤149B；SUPERVISOR_DEADLINE/SUPERVISE投影精确110B。全模块超集也含pretry代码，作为保守子域界使用，未冒充完整错误域。

WinError的完整locale文本、输出路径和运行时格式化行为仍缺预算适配界。error_record没有捕获str或getattr自身失败；若它在primary赋值中再次抛错，finally仍可能执行，原完整异常描述符无法保证生成。

## memory_error与exit0

process_snapshot 1091–1104在try中查询K32内存、构建结果并更新last_good_memory；OSError被转换为memory=UNKNOWN及memory_error。GetProcessIoCounters位于该try之前，其异常直接向外传播。

sample在first/last赋值之后检查UNKNOWN：after_exit=False会抛MEMORY_OBSERVATION_INCOMPLETE，结束后续采样；after_exit=True允许UNKNOWN。主流程只有一次after-exit sample。因此整个受保护执行最多生成2个memory_error描述符，分别来自两个owner，数量不随S线性增长。

若异常发生于after-exit sample，RESOURCE_AFTER_EXIT包含一次，最终process_io_after再含一次；若初始sample失败，RESOURCE_BEFORE未写出，receipt的first/last别名展开两次；中途失败通常仅last一次。每个memory描述符在自有Witness中最多出现2次。

在K32 false-return、stock WinError正常返回、ABI正确且无外部重入的窄子域中，该OSError到捕获点的原traceback恰为process_snapshot调用行与WindowsApi.check抛出行2帧。这个局部事实无法限制全部异常/chain；S当前也没有保存这两帧。

after_exit=True的两个memory_error被捕获后，其他退出码0、EOF、清理和持久化条件仍可能成立，源函数可以返回0。该控制流结论没有登记一次实际运行。

## 总调用和输出

stdio诊断按release1次+最终close_pipes循环≤5次计，共≤6，attribute delete≤1，Child句柄关闭≤2，terminate/wait/Job query/Job close各≤1，收尾前cleanup描述符≤13。加primary1及memory2，最终receipt之前≤16次；receipt和witness关闭失败之后另≤2次，直接error_record总调用上界18。

完整MemoryError输入模型还需纳入调用/帧建立/标记写入前的失败：此时release已记录一次，而最终循环仍可能访问5个句柄。R49采用13个cleanup/18次总调用安全界；此前12/17口径依赖尝试标记先建立，历史报告不改写。Win32关闭调用与32槽预留不受此记录计数修正影响。

Wire层memory对象可被重复，最多4个出现位置；primary+cleanup最多14个，合计18个五字段投影出现位置。它们是安全上界，未证明各最大值可联合达到。后两种收尾错误发生在原receipt快照/序列化之后，无法算作已保存的原receipt内容。

一次stdio release失败可先生成CloseHandle标签记录并重新抛出，再由primary生成SUPERVISE记录，同一抛出事件有两个投影。未捕获父stderr的额外内容及回调重入不在已闭合自有Witness计数内。

## 原L0映射缺口

S没有读取traceback、args、cause/context或notes。两个不同deadline调用位置在相同五字段下可有不同traceback；R49_REACHABLE_COUNTEREXAMPLE.json给出了带准入/调度前提的局部投影见证。它仅比较该五字段映射，没有反驳全部Witness字段的联合可恢复性，也没有证明一次当前合法容量超额。

所以五字段有限投影与完整原L0保真分别裁定。完整类型、消息、元数据输入域和全L0对应仍未证明；S完整无损容量证书保持UNPROVEN。
